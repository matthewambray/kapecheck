import 'package:flutter/material.dart';
import '../constants/app_colors.dart';

/// A label, a predicted value and a confidence bar (used on the result card).
class ResultRow extends StatelessWidget {
  final String label;
  final String value;
  final double confidence; // 0-100

  const ResultRow({
    super.key,
    required this.label,
    required this.value,
    required this.confidence,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(label, style: const TextStyle(fontSize: 12, color: Colors.black54)),
        const SizedBox(height: 2),
        Row(
          children: [
            Expanded(
              child: Text(
                value,
                style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w600),
              ),
            ),
            Text(
              '${confidence.toStringAsFixed(1)}%',
              style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
            ),
          ],
        ),
        const SizedBox(height: 6),
        ClipRRect(
          borderRadius: BorderRadius.circular(4),
          child: LinearProgressIndicator(
            value: (confidence / 100).clamp(0.0, 1.0),
            minHeight: 8,
            color: AppColors.green,
            backgroundColor: Colors.black12,
          ),
        ),
      ],
    );
  }
}
