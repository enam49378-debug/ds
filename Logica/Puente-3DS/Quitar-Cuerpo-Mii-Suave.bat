@echo off
rem Quita el cuerpo Mii suavizado: el juego vuelve a usar sus modelos originales.
rmdir /s /q "%~dp0datos\mods\000400000008C400\romfs\model"
rmdir /s /q "%~dp0HOME\datos\mods\000400000008C400\romfs\model"
echo Listo: Tomodachi Life usa de nuevo sus modelos originales.
pause
