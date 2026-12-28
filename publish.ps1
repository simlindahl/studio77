#requires -Version 7.3
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Push-Location $PSScriptRoot
try {
    $output = Join-Path $PWD 'artifacts'
    foreach ($name in 'client', 'show') {
        $folder = Join-Path $output $name
        if (Test-Path $folder) { Remove-Item -LiteralPath $folder -Recurse -Force }
    }
    dotnet publish src/Studio77.Server -c Release -o artifacts/show
    dotnet publish src/Studio77.Client -p:CompressionEnabled=false -c Release -o artifacts/client
    New-Item -ItemType Directory -Force artifacts/show/wwwroot | Out-Null
    Copy-Item artifacts/client/wwwroot/* artifacts/show/wwwroot -Recurse -Force
    Copy-Item media/rune.webm, media/bulle.webm, media/klipp.webm, media/tack.webm artifacts/show/wwwroot
    Copy-Item media/jubel.webm, media/lika.webm, media/vandning.webm artifacts/show/wwwroot
    Copy-Item media/pris.mp3, media/final.mp3, media/tick.mp3, media/facit.mp3 artifacts/show/wwwroot
}
finally {
    Pop-Location
}
