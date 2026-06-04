@echo off
cd /d "%~dp0"

if not exist generate.dll (
    g++ -shared -static-libgcc -static-libstdc++ -o generate.dll generate.cpp
)

if not exist csv_external_sort.dll (
    g++ -shared -static-libgcc -static-libstdc++ -o csv_external_sort.dll csv_external_sort.cpp
)

if not exist libwinpthread-1.dll (
    copy "C:\Users\nikmo\AppData\Local\Microsoft\WinGet\Packages\BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_8wekyb3d8bbwe\mingw64\bin\libwinpthread-1.dll" .
)

python GUI.py
