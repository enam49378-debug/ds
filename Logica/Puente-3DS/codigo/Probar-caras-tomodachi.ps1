$ErrorActionPreference='Stop'
$taskRoot=Split-Path -Parent $PSScriptRoot
$taskToolchain='F:\Seagate\3ds\Logica\Laboratorio-capacidad\tools\llvm-mingw-20240619-ucrt-x86_64\bin'
$env:PATH="$taskRoot\herramientas\rust\bin;$taskToolchain;"+$env:PATH
$env:TEMP="$taskRoot\HOME\temporal";$env:TMP=$env:TEMP
$taskDeps="$taskRoot\construccion\home\release\deps"
$taskCore=Get-ChildItem -LiteralPath $taskDeps -Filter 'libzakuro_core-*.rlib' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$taskCpu=Get-ChildItem -LiteralPath $taskDeps -Filter 'libzakuro_cpu-*.rlib' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$taskCommon=Get-ChildItem -LiteralPath $taskDeps -Filter 'libzakuro_common-*.rlib' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$taskExecutable="$taskRoot\HOME\herramientas\revision-caras-tomodachi.exe"
& "$taskRoot\herramientas\rust\bin\rustc.exe" --edition=2021 "$taskRoot\fuentes\zakuro\crates\zakuro-core\examples\revision_caras_tomodachi.rs" -o $taskExecutable -C opt-level=1 -C debuginfo=0 -C "linker=$taskToolchain/clang.exe" -C "link-arg=--ld-path=$taskRoot/herramientas/rust/lib/rustlib/x86_64-pc-windows-gnu/bin/gcc-ld/ld.lld.exe" -L "dependency=$taskDeps" -L "$taskRoot/herramientas/rust/lib/rustlib/x86_64-pc-windows-gnu/lib/self-contained" -L "native=$taskRoot/herramientas/cargo/registry/src/index.crates.io-1949cf8c6b5b557f/windows_x86_64_gnu-0.52.6/lib" --extern "zakuro_core=$($taskCore.FullName)" --extern "zakuro_cpu=$($taskCpu.FullName)" --extern "zakuro_common=$($taskCommon.FullName)"
if($LASTEXITCODE -ne 0){throw 'Falló la construcción de las regresiones'}
& $taskExecutable
if($LASTEXITCODE -ne 0){throw 'Falló una regresión'}


