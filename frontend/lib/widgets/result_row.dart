import 'package:flutter/material.dart';

import '../constants/app_colors.dart';

/// A label, a predicted value and a confidence bar (used on the result card).
class ResultRow extends StatelessWidget {
  final String label;
  final String value;
  final double confidence; // 0-100
  final Color color;
  final IconData? icon;

  const ResultRow({
    super.key,
    required this.label,
    required this.value,
    required this.confidence,
    this.color = AppColors.green,
    this.icon,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label.toUpperCase(),
          style: const TextStyle(
            fontSize: 11,
            fontWeight: FontWeight.w700,
            letterSpacing: 1.1,
            color: AppColors.muted,
          ),
        ),
        const SizedBox(height: 6),
        Row(
          children: [
            if (icon != null) ...[
              Icon(icon, color: color, size: 22),
              const SizedBox(width: 8),
            ],
            Expanded(
              child: Text(
                value,
                style: const TextStyle(
                  fontSize: 22,
                  fontWeight: FontWeight.w800,
                  color: AppColors.ink,
                ),
              ),
            ),
            Text(
              '${confidence.toStringAsFixed(1)}%',
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.w800,
                color: color,
              ),
            ),
          ],
        ),
        const SizedBox(height: 8),
        ClipRRect(
          borderRadius: BorderRadius.circular(6),
          child: LinearProgressIndicator(
            value: (confidence / 100).clamp(0.0, 1.0),
            minHeight: 10,
            color: color,
            backgroundColor: color.withAlpha(35),
          ),
        ),
      ],
    );
  }
}
