#!/usr/bin/env bash
# Setup sekali jalan untuk macOS/Linux: bash setup.sh
set -e
cd "$(dirname "$0")"
command -v flutter >/dev/null || { echo "Flutter belum terpasang atau belum ada di PATH. Lihat panduan/PANDUAN.md langkah 1."; exit 1; }
mkdir -p .setup_backup
cp lib/main.dart lib/config.dart test/widget_test.dart .setup_backup/
flutter create --project-name smart_waste_app --platforms=android .
cp .setup_backup/main.dart .setup_backup/config.dart lib/
cp .setup_backup/widget_test.dart test/
rm -rf .setup_backup
flutter pub get
dart run tool/add_internet_permission.dart
echo
echo "Selesai. Isi alamat database di lib/config.dart, lalu tekan F5 di VS Code."
