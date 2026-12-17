@echo off
cd /d "%~dp0"
echo === Setup aplikasi Smart waste sorter ===
where flutter >nul 2>nul
if errorlevel 1 (
  echo Flutter belum terpasang atau belum ada di PATH. Lihat panduan\PANDUAN.md langkah 1.
  pause
  exit /b 1
)
if not exist .setup_backup mkdir .setup_backup
copy /Y lib\main.dart .setup_backup\main.dart >nul
copy /Y lib\config.dart .setup_backup\config.dart >nul
copy /Y test\widget_test.dart .setup_backup\widget_test.dart >nul
call flutter create --project-name smart_waste_app --platforms=android .
copy /Y .setup_backup\main.dart lib\main.dart >nul
copy /Y .setup_backup\config.dart lib\config.dart >nul
copy /Y .setup_backup\widget_test.dart test\widget_test.dart >nul
rmdir /S /Q .setup_backup
call flutter pub get
call dart run tool\add_internet_permission.dart
echo.
echo Selesai. Isi alamat database di lib\config.dart, lalu tekan F5 di VS Code.
pause
