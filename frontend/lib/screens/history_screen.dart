import 'package:flutter/material.dart';

import '../constants/app_colors.dart';
import '../models/analysis.dart';
import '../services/api_service.dart';
import '../widgets/analysis_tile.dart';
import '../widgets/panel.dart';

const List<String> _beanTypes = ['Arabica', 'Robusta'];
const List<String> _defects = [
  'Normal',
  'Broken',
  'Discolored',
  'Insect-Damaged',
];

class HistoryScreen extends StatefulWidget {
  final String token;
  final VoidCallback onSessionExpired;

  const HistoryScreen({
    super.key,
    required this.token,
    required this.onSessionExpired,
  });

  @override
  State<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends State<HistoryScreen> {
  bool _isLoading = true;
  String? _error;
  List<Analysis> _items = [];

  // Filters (null = "All").
  String? _beanFilter;
  String? _defectFilter;

  bool get _filtersActive => _beanFilter != null || _defectFilter != null;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final items = await ApiService.history(
        widget.token,
        beanType: _beanFilter,
        defect: _defectFilter,
      );
      if (!mounted) return;
      setState(() => _items = items);
    } on SessionExpiredException {
      if (mounted) widget.onSessionExpired();
    } catch (e) {
      if (mounted) {
        setState(
          () => _error = 'Could not load your history. Is the backend running?',
        );
      }
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  void _snack(String message, {bool error = false}) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: error ? Colors.red.shade700 : null,
      ),
    );
  }

  String _clean(Object e) => e.toString().replaceFirst('Exception: ', '');

  // ---------------- delete ----------------

  Future<void> _delete(Analysis item) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Delete this record?'),
        content: Text(
          '${item.beanType} · ${item.defectCategory} (${item.formattedDate}) '
          'will be permanently removed, including its photo.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Cancel'),
          ),
          ElevatedButton(
            style: ElevatedButton.styleFrom(
              backgroundColor: Colors.red.shade700,
            ),
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Delete', style: TextStyle(color: Colors.white)),
          ),
        ],
      ),
    );
    if (confirmed != true) return;

    try {
      await ApiService.deleteAnalysis(widget.token, item.id);
      if (!mounted) return;
      setState(() => _items.removeWhere((x) => x.id == item.id));
      _snack('Record deleted.');
    } on SessionExpiredException {
      if (mounted) widget.onSessionExpired();
    } catch (e) {
      _snack(_clean(e), error: true);
    }
  }

  // ---------------- update (correct the result) ----------------

  Future<void> _correct(Analysis item) async {
    String selected = item.defectCategory;
    final chosen = await showDialog<String>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setLocal) => AlertDialog(
          title: const Text('Correct the result'),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'The model said "${item.defectCategory}". '
                'Which defect category is correct?',
              ),
              const SizedBox(height: 14),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  for (final d in _defects)
                    ChoiceChip(
                      label: Text(d),
                      selected: selected == d,
                      onSelected: (_) => setLocal(() => selected = d),
                    ),
                ],
              ),
            ],
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(ctx),
              child: const Text('Cancel'),
            ),
            ElevatedButton(
              style: ElevatedButton.styleFrom(backgroundColor: AppColors.roast),
              onPressed: () => Navigator.pop(ctx, selected),
              child: const Text('Save', style: TextStyle(color: Colors.white)),
            ),
          ],
        ),
      ),
    );
    if (chosen == null || chosen == item.defectCategory) return;

    try {
      await ApiService.correctAnalysis(widget.token, item.id, chosen);
      _snack('Result updated.');
      await _load(); // reload so the list respects the active filters
    } on SessionExpiredException {
      if (mounted) widget.onSessionExpired();
    } catch (e) {
      _snack(_clean(e), error: true);
    }
  }

  // ---------------- filters ----------------

  Widget _filterDropdown({
    required String label,
    required String? value,
    required List<String> options,
    required ValueChanged<String?> onChanged,
  }) {
    return SizedBox(
      width: 200,
      child: InputDecorator(
        decoration: InputDecoration(
          labelText: label,
          isDense: true,
          border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
        ),
        child: DropdownButtonHideUnderline(
          child: DropdownButton<String?>(
            value: value,
            isExpanded: true,
            isDense: true,
            items: [
              const DropdownMenuItem<String?>(value: null, child: Text('All')),
              for (final o in options)
                DropdownMenuItem<String?>(value: o, child: Text(o)),
            ],
            onChanged: onChanged,
          ),
        ),
      ),
    );
  }

  Widget _buildFilters() {
    return Wrap(
      spacing: 12,
      runSpacing: 12,
      crossAxisAlignment: WrapCrossAlignment.center,
      children: [
        _filterDropdown(
          label: 'Bean type',
          value: _beanFilter,
          options: _beanTypes,
          onChanged: (v) {
            setState(() => _beanFilter = v);
            _load();
          },
        ),
        _filterDropdown(
          label: 'Defect',
          value: _defectFilter,
          options: _defects,
          onChanged: (v) {
            setState(() => _defectFilter = v);
            _load();
          },
        ),
        if (_filtersActive)
          TextButton.icon(
            onPressed: () {
              setState(() {
                _beanFilter = null;
                _defectFilter = null;
              });
              _load();
            },
            icon: const Icon(Icons.filter_alt_off_outlined, size: 18),
            label: const Text('Clear filters'),
          ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 800),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'History',
                style: TextStyle(
                  fontSize: 26,
                  fontWeight: FontWeight.w800,
                  color: AppColors.ink,
                  letterSpacing: -0.3,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                'Your past classifications, newest first. '
                'Use the ⋮ menu to correct or delete a record.',
                style: TextStyle(color: AppColors.muted),
              ),
              const SizedBox(height: 16),
              _buildFilters(),
              const SizedBox(height: 20),
              if (_isLoading)
                const Center(
                  child: Padding(
                    padding: EdgeInsets.all(32),
                    child: CircularProgressIndicator(),
                  ),
                )
              else if (_error != null)
                Column(
                  children: [
                    Text(_error!, style: const TextStyle(color: Colors.red)),
                    const SizedBox(height: 12),
                    OutlinedButton(
                      onPressed: _load,
                      child: const Text('Retry'),
                    ),
                  ],
                )
              else if (_items.isEmpty)
                Panel(
                  child: Center(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Text(
                        _filtersActive
                            ? 'No classifications match these filters.'
                            : 'No classifications yet.',
                        style: TextStyle(color: AppColors.muted),
                      ),
                    ),
                  ),
                )
              else
                Panel(
                  child: Column(
                    children: [
                      for (var i = 0; i < _items.length; i++) ...[
                        AnalysisTile(
                          analysis: _items[i],
                          onDelete: () => _delete(_items[i]),
                          onCorrect: () => _correct(_items[i]),
                        ),
                        if (i != _items.length - 1) const Divider(height: 1),
                      ],
                    ],
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }
}
