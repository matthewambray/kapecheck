/// One saved classification (a row in the history / recent list).
class Analysis {
  final int id;
  final String beanType;
  final String defectCategory;
  final double confidence; // defect confidence, 0-100
  final DateTime dateTime; // local time

  const Analysis({
    required this.id,
    required this.beanType,
    required this.defectCategory,
    required this.confidence,
    required this.dateTime,
  });

  factory Analysis.fromJson(Map<String, dynamic> json) {
    final raw = json['date_time'] as String;
    // The server sends UTC without a zone suffix, so add one before parsing.
    final hasZone = raw.endsWith('Z') || raw.contains('+');
    return Analysis(
      id: json['classification_id'] as int,
      beanType: json['bean_type'] as String,
      defectCategory: json['defect_category'] as String,
      confidence: (json['confidence'] as num).toDouble(),
      dateTime: DateTime.parse(hasZone ? raw : '${raw}Z').toLocal(),
    );
  }

  /// "Oct 14, 2026 · 10:30 AM"
  String get formattedDate {
    const months = [
      'Jan',
      'Feb',
      'Mar',
      'Apr',
      'May',
      'Jun',
      'Jul',
      'Aug',
      'Sep',
      'Oct',
      'Nov',
      'Dec',
    ];
    final hour12 = dateTime.hour % 12 == 0 ? 12 : dateTime.hour % 12;
    final minute = dateTime.minute.toString().padLeft(2, '0');
    final suffix = dateTime.hour >= 12 ? 'PM' : 'AM';
    return '${months[dateTime.month - 1]} ${dateTime.day}, ${dateTime.year} '
        '· $hour12:$minute $suffix';
  }
}
