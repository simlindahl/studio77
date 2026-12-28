targetScope = 'resourceGroup'

@minLength(71)
@maxLength(71)
param digest string
param location string = resourceGroup().location

resource environment 'Microsoft.App/managedEnvironments@2025-01-01' = {
  name: 'studio77-beta-env'
  location: location
  properties: {
    appLogsConfiguration: {
      destination: 'none'
    }
    workloadProfiles: [
      {
        name: 'Consumption'
        workloadProfileType: 'Consumption'
      }
    ]
  }
}

resource app 'Microsoft.App/containerApps@2025-01-01' = {
  name: 'studio77-beta'
  location: location
  properties: {
    managedEnvironmentId: environment.id
    workloadProfileName: 'Consumption'
    configuration: {
      activeRevisionsMode: 'Single'
      ingress: {
        external: true
        allowInsecure: false
        targetPort: 8080
        transport: 'auto'
      }
    }
    template: {
      containers: [
        {
          name: 'studio77'
          image: 'ghcr.io/simlindahl/studio77@${digest}'
          resources: {
            cpu: json('0.25')
            memory: '0.5Gi'
          }
          probes: [for kind in ['Startup', 'Readiness', 'Liveness']: {
            type: kind
            httpGet: {
              path: '/healthz'
              port: 8080
            }
            periodSeconds: 10
            timeoutSeconds: 5
            failureThreshold: 6
          }]
        }
      ]
      scale: {
        minReplicas: 0
        maxReplicas: 1
      }
    }
  }
}

output url string = 'https://${app.properties.configuration.ingress.fqdn}'
