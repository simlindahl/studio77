[CmdletBinding()]
param(
    [string] $Address,
    [ValidateRange(1, 65535)]
    [int] $Port = 5188,
    [switch] $CheckOnly
)

$ErrorActionPreference = 'Stop'
# ASCII source also works in Windows PowerShell 5.1 with legacy code pages.
$adapters = @()
if ($Address -ne '127.0.0.1') {
    try {
        $adapters = [System.Net.NetworkInformation.NetworkInterface]::GetAllNetworkInterfaces()
    }
    catch {
        Write-Warning 'Automatisk adresskontroll misslyckades.'
    }
}

$addresses = @(
    foreach ($adapter in $adapters) {
        if ($adapter.OperationalStatus -ne 'Up') { continue }
        foreach ($entry in $adapter.GetIPProperties().UnicastAddresses) {
            $ip = $entry.Address
            if ($ip.AddressFamily -ne 'InterNetwork') { continue }
            if ($ip.IPAddressToString -match '^(10\.|172\.(1[6-9]|2[0-9]|3[01])\.|192\.168\.)') {
                $ip.IPAddressToString
            }
        }
    }
)
$addresses = @($addresses | Sort-Object -Unique)

if (-not $PSBoundParameters.ContainsKey('Address') -and $addresses.Count -eq 1) {
    $Address = $addresses[0]
}

if ($Address -eq '127.0.0.1') {
    Write-Warning 'Lokalt test. Bara denna dator kan ansluta. Mobilspel fungerar inte.'
}
elseif ($addresses -notcontains $Address) {
    if ($addresses.Count -eq 0) {
        Write-Host 'Ingen privat IPv4-adress hittades. Anslut datorn och mobilerna till samma privata Wi-Fi.'
    }
    else {
        Write-Host 'Ange datorns adress i samma privata Wi-Fi som mobilerna:'
        foreach ($candidate in $addresses) {
            Write-Host "  .\start.ps1 -Address $candidate -Port $Port"
        }
    }
    Write-Host "Lokalt test: .\start.ps1 -Address 127.0.0.1 -Port $Port"
    exit 1
}

$server = Join-Path $PSScriptRoot 'Studio77.Server.dll'
if (-not (Test-Path -LiteralPath $server -PathType Leaf)) {
    throw 'Studio77.Server.dll saknas. Packa upp hela pilotpaketet i samma mapp som start.ps1.'
}
if (-not (Get-Command dotnet -CommandType Application -ErrorAction SilentlyContinue)) {
    throw 'Kommandot dotnet saknas. Installera ASP.NET Core Runtime 10.'
}
$runtimes = @(dotnet --list-runtimes)
if ($LASTEXITCODE -ne 0 -or -not ($runtimes -match '^Microsoft\.AspNetCore\.App 10\.0\.')) {
    throw 'Installera ASP.NET Core Runtime 10 innan du startar spelet.'
}

$url = "http://${Address}:$Port"
Write-Host "STUDIO 77 | TV-adress: $url"
if ($CheckOnly) {
    Write-Host 'Kontrollen klar. Servern startades inte.'
    return
}

Write-Host 'Startar servern. Stoppa den med Ctrl+C.'
Push-Location -LiteralPath $PSScriptRoot
try {
    dotnet $server --urls $url
    if ($LASTEXITCODE -ne 0) {
        throw "Servern avslutades med felkod $LASTEXITCODE. Kontrollera att port $Port inte redan har tagits i bruk."
    }
}
finally {
    Pop-Location
}
