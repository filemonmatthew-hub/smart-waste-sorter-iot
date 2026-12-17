import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_waste_app/main.dart';

void main() {
  test('warna per jenis sampah', () {
    expect(colorFor('medical'), const Color(0xFFE24B4A));
    expect(colorFor('e-waste'), const Color(0xFFBA7517));
    expect(colorFor('plastic'), const Color(0xFF1D9E75));
  });
}
