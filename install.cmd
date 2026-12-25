@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
if not exist "build.py" (
  echo Рядом с install.cmd должен лежать build.py.
  goto fail
)
set "runner="
py -3 -c "import sys; sys.exit(sys.version_info < (3,9))" >nul 2>&1 && set "runner=py -3"
if not defined runner python -c "import sys; sys.exit(sys.version_info < (3,9))" >nul 2>&1 && set "runner=python"
if not defined runner (
  echo Установите Python 3.9 или новее с python.org и добавьте его в PATH.
  goto fail
)
echo FTB Evolution 2 RU
echo 1. Игрок — квесты и ресурспак
echo 2. Сервер — только квесты
choice /C 12 /N /M "Выберите 1 или 2 "
if errorlevel 3 goto fail
set "mode="
if errorlevel 2 set "mode=--server"
set "folder=."
if not exist "config\ftbquests\quests\lang\en_us" (
  echo Перетащите сюда папку сборки или сервера, где лежат mods и config.
  set /p "folder=Путь к папке > "
)
set "folder=%folder:"=%"
%runner% -X utf8 build.py "%folder%\." %mode%
if errorlevel 1 goto fail
popd
pause
exit /b 0
:fail
echo Сборка не завершена. Не копируйте неполный результат.
popd
pause
exit /b 1
