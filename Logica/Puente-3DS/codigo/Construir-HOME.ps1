$ErrorActionPreference='Stop'
$taskRoot=Split-Path -Parent $PSScriptRoot
$toolchain='F:\Seagate\3ds\Logica\Laboratorio-capacidad\tools\llvm-mingw-20240619-ucrt-x86_64\bin'
$env:PATH="$taskRoot\herramientas\rust\bin;F:\Git\cmd;$toolchain;"+$env:PATH
$env:CARGO_HOME="$taskRoot\herramientas\cargo"
$env:CARGO_TARGET_DIR="$taskRoot\construccion\home"
$env:CARGO_BUILD_JOBS='3'
$env:TEMP="$taskRoot\HOME\temporal";$env:TMP=$env:TEMP
$env:CC=Join-Path $toolchain 'clang.exe'
$env:RUSTFLAGS='-L F:/Seagate/3ds/Logica/Puente-3DS/herramientas/rust/lib/rustlib/x86_64-pc-windows-gnu/lib/self-contained'
& "$taskRoot\herramientas\rust\bin\cargo.exe" rustc --release --offline --locked -p zakuro --bin zakuro --manifest-path "$taskRoot\fuentes\zakuro\Cargo.toml" -- -C opt-level=1 -C debuginfo=0 -C lto=off -C "link-arg=--ld-path=$taskRoot/herramientas/rust/lib/rustlib/x86_64-pc-windows-gnu/bin/gcc-ld/ld.lld.exe"
if($LASTEXITCODE -ne 0){throw 'No se pudo construir el motor HOME'}
Write-Output 'Motor construido. Ejecuta verificar_home.py antes de instalar.'
