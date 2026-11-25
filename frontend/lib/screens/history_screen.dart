import 'package:flutter/material.dart';

import '../constants/app_colors.dart';
import '../models/analysis.dart';
import '../services/api_service.dart';
import '../widgets/analysis_tile.dart';
import '../widgets/panel.dart';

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
      final items = await ApiService.history(widget.token);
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
                'Your past classifications, newest first.',
                style: TextStyle(color: AppColors.muted),
              ),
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
                        'No classifications yet.',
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
                        AnalysisTile(analysis: _items[i]),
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
