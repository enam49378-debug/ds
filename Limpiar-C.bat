@echo off
chcp 65001 >nul
title Limpiar disco C (solo temporales y caches)
echo Limpiando temporales y caches de C: (cierra Chrome para limpiar su cache)...
echo No toca documentos, juegos, ni partidas.
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
 "$f=(Get-PSDrive C).Free; $u=$env:USERPROFILE; $l=\"$u\AppData\Local\"; " ^
 "$t=@($env:TEMP,'C:\Windows\Temp',\"$l\CrashDumps\",\"$l\D3DSCache\",\"$l\NVIDIA\DXCache\",\"$l\NVIDIA\GLCache\",\"$l\Microsoft\Windows\INetCache\",\"$l\Google\Chrome\User Data\Default\Cache\",\"$l\Google\Chrome\User Data\Default\Code Cache\",\"$l\Microsoft\Edge\User Data\Default\Cache\",\"$l\pip\cache\",\"$l\npm-cache\"); " ^
 "foreach($d in $t){ if(Test-Path $d){ Get-ChildItem $d -Force -ErrorAction SilentlyContinue | Where-Object { $_.Name -ne 'claude' } | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue } }; " ^
 "try{ Clear-RecycleBin -Force -ErrorAction SilentlyContinue }catch{}; " ^
 "$n=(Get-PSDrive C).Free; 'Liberado: {0:N0} MB. Libre ahora: {1:N1} GB' -f (($n-$f)/1MB),($n/1GB)"
echo.
pause