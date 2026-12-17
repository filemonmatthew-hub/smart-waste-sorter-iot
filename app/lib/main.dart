// Smart waste sorter - dashboard Flutter.
// Alamat database diatur di lib/config.dart.

import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

import 'config.dart';

const double kBinDepthCm = 40;        // jarak sensor ke dasar tong saat kosong (kalibrasi!)
const double kFullPercent = 80;       // di atas ini tong dianggap hampir penuh
const Duration kRefresh = Duration(seconds: 10);

const List<String> kTypes = [
  'hazardous', 'non-recyclable', 'organic', 'recyclable',
];

Color colorFor(String type) {
  switch (type) {
    case 'hazardous':
      return const Color(0xFFE24B4A);
    case 'non-recyclable':
      return const Color(0xFF888780);
    case 'organic':
      return const Color(0xFF639922);
    default:
      return const Color(0xFF1D9E75);
  }
}

void main() => runApp(const WasteApp());

class WasteApp extends StatelessWidget {
  const WasteApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Smart waste sorter',
      theme: ThemeData(colorSchemeSeed: Colors.teal, useMaterial3: true),
      darkTheme: ThemeData(
        colorSchemeSeed: Colors.teal,
        brightness: Brightness.dark,
        useMaterial3: true,
      ),
      home: const DashboardPage(),
    );
  }
}

// ------------------------------------------------------------------- data
class WasteEvent {
  WasteEvent(this.time, this.type, this.confidence);

  final DateTime time;
  final String type;
  final double confidence;

  static WasteEvent? fromJson(dynamic j) {
    if (j is! Map) return null;
    final t = DateTime.tryParse(j['time']?.toString() ?? '');
    final type = j['type'];
    if (t == null || type is! String) return null;
    return WasteEvent(t, type, (j['confidence'] as num?)?.toDouble() ?? 0);
  }
}

class WasteApi {
  Uri _uri(String path, [Map<String, String>? query]) {
    final params = <String, String>{...?query};
    if (kDbAuth.isNotEmpty) params['auth'] = kDbAuth;
    return Uri.parse('$kDbUrl/$path.json')
        .replace(queryParameters: params.isEmpty ? null : params);
  }

  Future<List<WasteEvent>> events() async {
    final res = await http
        .get(_uri('events', {'orderBy': '"\$key"', 'limitToLast': '1000'}))
        .timeout(const Duration(seconds: 10));
    if (res.statusCode != 200) throw Exception('HTTP ${res.statusCode}');
    final data = jsonDecode(res.body);
    if (data is! Map) return [];
    final list = data.values
        .map(WasteEvent.fromJson)
        .whereType<WasteEvent>()
        .toList();
    list.sort((a, b) => b.time.compareTo(a.time));
    return list;
  }

  Future<Map<String, int>> levels() async {
    final res = await http
        .get(_uri('levels'))
        .timeout(const Duration(seconds: 10));
    if (res.statusCode != 200) throw Exception('HTTP ${res.statusCode}');
    final data = jsonDecode(res.body);
    final out = <String, int>{};
    if (data is Map) {
      data.forEach((k, v) {
        if (k is String && v is num && v > 0) out[k] = v.toInt();
      });
    }
    return out;
  }
}

// -------------------------------------------------------------- dashboard
class DashboardPage extends StatefulWidget {
  const DashboardPage({super.key});

  @override
  State<DashboardPage> createState() => _DashboardPageState();
}

class _DashboardPageState extends State<DashboardPage> {
  final _api = WasteApi();
  Timer? _timer;
  List<WasteEvent> _events = [];
  Map<String, int> _levels = {};
  bool _loading = true;
  String? _error;
  int _days = 1;

  @override
  void initState() {
    super.initState();
    _load();
    _timer = Timer.periodic(kRefresh, (_) => _load());
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final events = await _api.events();
      final levels = await _api.levels();
      if (!mounted) return;
      setState(() {
        _events = events;
        _levels = levels;
        _error = null;
        _loading = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _error = 'Tidak bisa memuat data. Periksa koneksi dan alamat database.';
        _loading = false;
      });
    }
  }

  List<WasteEvent> get _inRange {
    final now = DateTime.now();
    final start = DateTime(now.year, now.month, now.day)
        .subtract(Duration(days: _days - 1));
    return _events.where((e) => !e.time.isBefore(start)).toList();
  }

  @override
  Widget build(BuildContext context) {
    final range = _inRange;
    final counts = {
      for (final t in kTypes) t: range.where((e) => e.type == t).length,
    };
    final maxCount = counts.values.fold<int>(1, (a, b) => b > a ? b : a);
    final textTheme = Theme.of(context).textTheme;

    return Scaffold(
      appBar: AppBar(title: const Text('Smart waste sorter')),
      body: RefreshIndicator(
        onRefresh: _load,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            if (_loading) const LinearProgressIndicator(),
            if (_error != null)
              Card(
                color: Theme.of(context).colorScheme.errorContainer,
                child: Padding(
                  padding: const EdgeInsets.all(12),
                  child: Text(_error!),
                ),
              ),
            SegmentedButton<int>(
              segments: const [
                ButtonSegment(value: 1, label: Text('Hari ini')),
                ButtonSegment(value: 7, label: Text('7 hari')),
              ],
              selected: {_days},
              onSelectionChanged: (s) => setState(() => _days = s.first),
            ),
            const SizedBox(height: 16),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      _days == 1
                          ? 'Total sampah hari ini'
                          : 'Total sampah 7 hari terakhir',
                      style: textTheme.bodyMedium,
                    ),
                    const SizedBox(height: 4),
                    Text('${range.length} item', style: textTheme.headlineMedium),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            Text('Rincian per jenis', style: textTheme.titleMedium),
            const SizedBox(height: 4),
            for (final t in kTypes)
              _BarRow(
                label: t,
                trailing: '${counts[t]}',
                fraction: counts[t]! / maxCount,
                color: colorFor(t),
              ),
            const SizedBox(height: 16),
            Text('Status tong', style: textTheme.titleMedium),
            const SizedBox(height: 4),
            if (_levels.isEmpty)
              const Padding(
                padding: EdgeInsets.symmetric(vertical: 8),
                child: Text('Belum ada data dari sensor.'),
              ),
            for (final t in kTypes)
              if (_levels.containsKey(t)) _binRow(t, _levels[t]!),
            const SizedBox(height: 16),
            Text('Aktivitas terakhir', style: textTheme.titleMedium),
            if (range.isEmpty)
              const Padding(
                padding: EdgeInsets.symmetric(vertical: 8),
                child: Text('Belum ada sampah tercatat.'),
              ),
            for (final e in range.take(10))
              ListTile(
                dense: true,
                contentPadding: EdgeInsets.zero,
                leading: CircleAvatar(radius: 6, backgroundColor: colorFor(e.type)),
                title: Text(e.type),
                subtitle: Text(_fmt(e.time)),
                trailing: Text('${(e.confidence * 100).round()}%'),
              ),
          ],
        ),
      ),
    );
  }

  Widget _binRow(String type, int cm) {
    final percent =
        ((kBinDepthCm - cm) / kBinDepthCm * 100).clamp(0.0, 100.0).toDouble();
    final full = percent >= kFullPercent;
    final trailing =
        full ? '${percent.round()}% (hampir penuh)' : '${percent.round()}%';
    return _BarRow(
      label: type,
      trailing: trailing,
      fraction: percent / 100,
      color: full ? const Color(0xFFE24B4A) : colorFor(type),
    );
  }

  static String _two(int n) => n.toString().padLeft(2, '0');

  static String _fmt(DateTime t) =>
      '${_two(t.day)}/${_two(t.month)} ${_two(t.hour)}:${_two(t.minute)}';
}

class _BarRow extends StatelessWidget {
  const _BarRow({
    required this.label,
    required this.trailing,
    required this.fraction,
    required this.color,
  });

  final String label;
  final String trailing;
  final double fraction;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [Text(label), Text(trailing)],
          ),
          const SizedBox(height: 4),
          ClipRRect(
            borderRadius: BorderRadius.circular(3),
            child: LinearProgressIndicator(
              value: fraction.clamp(0.0, 1.0).toDouble(),
              minHeight: 6,
              color: color,
              backgroundColor:
                  Theme.of(context).colorScheme.surfaceContainerHighest,
            ),
          ),
        ],
      ),
    );
  }
}
