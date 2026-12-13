$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path -Parent $PSScriptRoot
$toolchain = 'F:\Seagate\3ds\Logica\Laboratorio-capacidad\tools\llvm-mingw-20240619-ucrt-x86_64\bin'
$env:PATH = "$taskRoot\herramientas\rust\bin;$toolchain;" + $env:PATH
$env:TEMP = Join-Path $taskRoot 'temporal'
$env:TMP = $env:TEMP
$env:CC = Join-Path $toolchain 'clang.exe'
New-Item -ItemType Directory -Force -Path $env:TEMP,(Join-Path $taskRoot 'motor\compilador') | Out-Null
$deps = Join-Path $taskRoot 'motor\compilador'
rustc --crate-name recomp_abi --crate-type rlib --edition 2021 -C opt-level=2 "$taskRoot\fuentes\3dsrecomp\abi\src\lib.rs" --out-dir $deps
if ($LASTEXITCODE -ne 0) { throw 'Falló recomp_abi' }
rustc --crate-name recomp3ds --crate-type rlib --edition 2021 -C opt-level=2 "$taskRoot\fuentes\3dsrecomp\src\lib.rs" --extern "recomp_abi=$deps\librecomp_abi.rlib" -L "dependency=$deps" --out-dir $deps
if ($LASTEXITCODE -ne 0) { throw 'Falló recomp3ds' }
rustc --crate-name puente_recomp --edition 2021 -C opt-level=2 -C "link-arg=-L$taskRoot\herramientas\rust\lib\rustlib\x86_64-pc-windows-gnu\lib\self-contained" "$taskRoot\fuentes\3dsrecomp\src\main.rs" --extern "recomp3ds=$deps\librecomp3ds.rlib" -L "dependency=$deps" -o "$taskRoot\motor\3dsrecomp.exe"
if ($LASTEXITCODE -ne 0) { throw 'Falló el enlace del recompilador' }
& 'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe' /nologo /target:winexe /platform:x64 /optimize+ /reference:System.Windows.Forms.dll /reference:System.Drawing.dll /reference:System.Core.dll /reference:System.Web.Extensions.dll "/out:$taskRoot\motor\Puente-nuevo.exe" "$taskRoot\codigo\Puente.cs"
if ($LASTEXITCODE -ne 0) { throw 'Falló el lanzador' }
Write-Output 'Construcción completa. La instalación requiere una prueba AOT/Vulkan válida y un respaldo.'
