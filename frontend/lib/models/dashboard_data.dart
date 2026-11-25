import 'analysis.dart';

/// Everything the dashboard screen shows, from GET /api/dashboard.
class DashboardData {
  final String username;
  final int total;
  final int normal;
  final int defective;
  final int thisMonth;
  final Map<String, int> distribution; // defect name -> count
  final List<Analysis> recent;

  const DashboardData({
    required this.username,
    required this.total,
    required this.normal,
    required this.defective,
    required this.thisMonth,
    required this.distribution,
    required this.recent,
  });

  factory DashboardData.fromJson(Map<String, dynamic> json) {
    final distribution = <String, int>{};
    for (final item in json['distribution'] as List) {
      final map = item as Map<String, dynamic>;
      distribution[map['name'] as String] = map['count'] as int;
    }

    final recent = <Analysis>[];
    for (final item in json['recent'] as List) {
      recent.add(Analysis.fromJson(item as Map<String, dynamic>));
    }

    return DashboardData(
      username: json['username'] as String,
      total: json['total'] as int,
      normal: json['normal'] as int,
      defective: json['defective'] as int,
      thisMonth: json['this_month'] as int,
      distribution: distribution,
      recent: recent,
    );
  }
}
