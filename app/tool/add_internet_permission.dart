import 'dart:io';

// Menambahkan izin INTERNET ke AndroidManifest.xml agar APK release bisa memuat data.
void main() {
  final file = File('android/app/src/main/AndroidManifest.xml');
  if (!file.existsSync()) {
    stderr.writeln('AndroidManifest.xml tidak ditemukan. Jalankan setup dulu.');
    exit(1);
  }
  final text = file.readAsStringSync();
  if (text.contains('android.permission.INTERNET')) {
    stdout.writeln('Izin INTERNET sudah ada.');
    return;
  }
  const permission = '<uses-permission android:name="android.permission.INTERNET"/>';
  file.writeAsStringSync(text.replaceFirst('<application', '$permission\n    <application'));
  stdout.writeln('Izin INTERNET ditambahkan.');
}
