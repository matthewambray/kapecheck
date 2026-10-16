import 'package:flutter/material.dart';
import '../constants/app_colors.dart';
import '../constants/defect_categories.dart';
import '../models/dashboard_data.dart';
import '../services/api_service.dart';
import '../widgets/analysis_tile.dart';
import '../widgets/defect_donut.dart';
import '../widgets/panel.dart';

class DashboardScreen extends StatefulWidget {
  final String token;
  final VoidCallback onClassifyNew;
  final VoidCallback onViewHistory;
  final VoidCallback onSessionExpired;

  const DashboardScreen({
    super.key,
    required this.token,
    required this.onClassifyNew,
    required this.onViewHistory,
    required this.onSessionExpired,
  });

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  bool _isLoading = true;
  String? _error;
  DashboardData? _data;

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
      final data = await ApiService.dashboard(widget.token);
      if (!mounted) return;
      setState(() => _data = data);
    } on SessionExpiredException {
      if (mounted) widget.onSessionExpired();
    } catch (e) {
      if (mounted) {
        setState(() => _error = "Could not load the dashboard. Is the backend running?");
      }
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_isLoading && _data == null) {
      return const Center(child: CircularProgressIndicator());
    }
    if (_error != null || _data == null) {
      return Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(_error ?? 'Something went wrong.',
                style: const TextStyle(color: Colors.red)),
            const SizedBox(height: 12),
            OutlinedButton(onPressed: _load, child: const Text('Retry')),
          ],
        ),
      );
    }

    final data = _data!;

    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 1000),
          child: LayoutBuilder(builder: (context, constraints) {
            final wide = constraints.maxWidth >= 700;
            const gap = 16.0;
            final statWidth = wide
                ? (constraints.maxWidth - gap * 3) / 4
                : (constraints.maxWidth - gap) / 2;

            String pct(int part) => data.total == 0
                ? ''
                : '${(part * 100 / data.total).toStringAsFixed(1)}%';

            final recentPanel = Panel(child: _buildRecent(data));
            final distributionPanel = Panel(child: _buildDistribution(data));

            return Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Wrap(
                  alignment: WrapAlignment.spaceBetween,
                  crossAxisAlignment: WrapCrossAlignment.center,
                  runSpacing: 12,
                  spacing: 12,
                  children: [
                    Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Hello, ${data.username}!',
                          style: const TextStyle(
                              fontSize: 26, fontWeight: FontWeight.bold),
                        ),
                        const SizedBox(height: 4),
                        const Text(
                          "Here's an overview of your coffee bean analysis.",
                          style: TextStyle(color: Colors.black54),
                        ),
                      ],
                    ),
                    FilledButton.icon(
                      style: FilledButton.styleFrom(
                        backgroundColor: AppColors.green,
                        padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 14),
                      ),
                      onPressed: widget.onClassifyNew,
                      icon: const Icon(Icons.add),
                      label: const Text('Classify New Bean'),
                    ),
                  ],
                ),
                const SizedBox(height: 24),
                Wrap(
                  spacing: gap,
                  runSpacing: gap,
                  children: [
                    _statCard(statWidth, 'Total Analyses', '${data.total}',
                        Icons.analytics_outlined, AppColors.green, ''),
                    _statCard(statWidth, 'Normal Beans', '${data.normal}',
                        Icons.check_circle_outline,
                        DefectCategories.colorOf('Normal'), pct(data.normal)),
                    _statCard(statWidth, 'Defective Beans', '${data.defective}',
                        Icons.warning_amber_rounded,
                        DefectCategories.colorOf('Broken'), pct(data.defective)),
                    _statCard(statWidth, 'This Month', '${data.thisMonth}',
                        Icons.calendar_month_outlined, AppColors.green, ''),
                  ],
                ),
                const SizedBox(height: 24),
                if (wide)
                  Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Expanded(flex: 3, child: recentPanel),
                      const SizedBox(width: 16),
                      Expanded(flex: 2, child: distributionPanel),
                    ],
                  )
                else ...[
                  recentPanel,
                  const SizedBox(height: 16),
                  distributionPanel,
                ],
                const SizedBox(height: 16),
                if (wide)
                  Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Expanded(child: _tipPanel()),
                      const SizedBox(width: 16),
                      Expanded(child: _uploadPanel()),
                    ],
                  )
                else ...[
                  _tipPanel(),
                  const SizedBox(height: 16),
                  _uploadPanel(),
                ],
              ],
            );
          }),
        ),
      ),
    );
  }

  Widget _tipPanel() {
    return const Panel(
      child: Row(
        children: [
          Icon(Icons.lightbulb_outline, color: AppColors.green, size: 28),
          SizedBox(width: 12),
          Expanded(
            child: Text(
              'Tip: use good lighting and a clear photo of a single green '
              '(unroasted) bean for the best results.',
              style: TextStyle(color: Colors.black87),
            ),
          ),
        ],
      ),
    );
  }

  Widget _uploadPanel() {
    return Panel(
      child: Row(
        children: [
          const Icon(Icons.cloud_upload_outlined, color: AppColors.green, size: 32),
          const SizedBox(width: 12),
          const Expanded(
            child: Text(
              'Upload a coffee bean image to start an analysis.',
              style: TextStyle(color: Colors.black87),
            ),
          ),
          const SizedBox(width: 12),
          FilledButton(
            style: FilledButton.styleFrom(backgroundColor: AppColors.green),
            onPressed: widget.onClassifyNew,
            child: const Text('Upload Image'),
          ),
        ],
      ),
    );
  }

  Widget _statCard(double width, String label, String value, IconData icon,
      Color color, String sub) {
    return SizedBox(
      width: width,
      child: Panel(
        child: Row(
          children: [
            CircleAvatar(
              radius: 22,
              backgroundColor: color.withAlpha(45),
              child: Icon(icon, color: color),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(label,
                      style: const TextStyle(fontSize: 12, color: Colors.black54)),
                  Text(value,
                      style: const TextStyle(fontSize: 26, fontWeight: FontWeight.bold)),
                  if (sub.isNotEmpty)
                    Text(sub,
                        style: const TextStyle(fontSize: 11, color: Colors.black45)),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildRecent(DashboardData data) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            const Expanded(
              child: Text('Recent Analyses',
                  style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            ),
            TextButton(onPressed: widget.onViewHistory, child: const Text('View All')),
          ],
        ),
        if (data.recent.isEmpty)
          const Padding(
            padding: EdgeInsets.symmetric(vertical: 24),
            child: Center(
              child: Text(
                'No analyses yet. Classify your first bean to see it here.',
                textAlign: TextAlign.center,
                style: TextStyle(color: Colors.black54),
              ),
            ),
          )
        else
          for (final item in data.recent) AnalysisTile(analysis: item),
      ],
    );
  }

  Widget _buildDistribution(DashboardData data) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('Defect Distribution',
            style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
        const SizedBox(height: 16),
        Center(child: DefectDonut(counts: data.distribution, total: data.total)),
        const SizedBox(height: 16),
        for (final name in DefectCategories.order)
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 3),
            child: Row(
              children: [
                Container(
                  width: 10,
                  height: 10,
                  decoration: BoxDecoration(
                    color: DefectCategories.colorOf(name),
                    shape: BoxShape.circle,
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(child: Text(name, style: const TextStyle(fontSize: 13))),
                Text('${data.distribution[name] ?? 0}',
                    style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
              ],
            ),
          ),
      ],
    );
  }
}
