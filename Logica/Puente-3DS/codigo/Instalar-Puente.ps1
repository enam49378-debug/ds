$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path -Parent $PSScriptRoot
$target = 'F:\Seagate\3ds\Puente.exe'
$source = Join-Path $taskRoot 'motor\Puente-nuevo.exe'
$report = Get-Content -LiteralPath (Join-Path $taskRoot 'registros\validacion-mario-600.json') -Raw | ConvertFrom-Json
if (!$report.prueba_correcta -or !$report.aot_confirmado -or !$report.vulkan_confirmado -or $report.fotogramas_completados -lt 300) {
    throw 'La instalación requiere una prueba AOT y Vulkan correcta de al menos 300 fotogramas.'
}
$expectedOld = 'DAF3A28E4C34A1570A7B0578FB697CB900157884D49F8BFA89F5397BC0BC4682'
$previousHash = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash
if ($previousHash -ne $expectedOld) { throw 'Puente.exe cambió durante el trabajo. Se conserva y no se instala encima.' }
$newHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
$backup = Join-Path $taskRoot ('respaldos\Puente-proyector-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $backup -Force | Out-Null
Copy-Item -LiteralPath $target -Destination (Join-Path $backup 'Puente.exe')
if ((Get-FileHash -LiteralPath (Join-Path $backup 'Puente.exe') -Algorithm SHA256).Hash -ne $previousHash) { throw 'La copia de respaldo no coincide.' }
@{ fecha=(Get-Date).ToString('o'); anterior_sha256=$previousHash; nuevo_sha256=$newHash; prueba=$report; destino=$target } | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $backup 'instalacion.json') -Encoding utf8
if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $previousHash) { throw 'Puente.exe fue modificado; se cancela la instalación.' }
Copy-Item -LiteralPath $source -Destination $target -Force
if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $newHash) {
    Copy-Item -LiteralPath (Join-Path $backup 'Puente.exe') -Destination $target -Force
    throw 'La instalación no coincide. Se restauró el lanzador anterior.'
}
@{ instalado=(Get-Date).ToString('o'); ruta=$target; sha256=$newHash; respaldo=$backup; prueba=$report } | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $taskRoot 'registros\instalacion.json') -Encoding utf8
Write-Output ('Instalado: ' + $target)
Write-Output ('Respaldo: ' + $backup)

