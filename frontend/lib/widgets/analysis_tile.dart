import 'package:flutter/material.dart';

import '../constants/app_colors.dart';
import '../constants/defect_categories.dart';
import '../models/analysis.dart';
import 'bean_icon.dart';

/// One row in "Recent Analyses" and the History list.
class AnalysisTile extends StatelessWidget {
  final Analysis analysis;

  /// When given, a small menu with "Correct result" / "Delete" is shown.
  final VoidCallback? onDelete;
  final VoidCallback? onCorrect;

  const AnalysisTile({
    super.key,
    required this.analysis,
    this.onDelete,
    this.onCorrect,
  });

  @override
  Widget build(BuildContext context) {
    final color = DefectCategories.colorOf(analysis.defectCategory);

    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 10),
      child: Row(
        children: [
          Container(
            width: 42,
            height: 42,
            decoration: BoxDecoration(
              color: color.withAlpha(32),
              borderRadius: BorderRadius.circular(12),
            ),
            alignment: Alignment.center,
            child: BeanIcon(size: 24, color: color, creaseColor: Colors.white),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  analysis.beanType,
                  style: const TextStyle(
                    fontWeight: FontWeight.w700,
                    color: AppColors.ink,
                  ),
                ),
                const SizedBox(height: 2),
                Text(
                  analysis.formattedDate,
                  style: const TextStyle(fontSize: 12, color: AppColors.muted),
                ),
              ],
            ),
          ),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
            decoration: BoxDecoration(
              color: color.withAlpha(32),
              borderRadius: BorderRadius.circular(20),
            ),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(
                  DefectCategories.iconOf(analysis.defectCategory),
                  size: 13,
                  color: color,
                ),
                const SizedBox(width: 4),
                Text(
                  analysis.defectCategory,
                  style: TextStyle(
                    color: color,
                    fontSize: 12,
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(width: 10),
          SizedBox(
            width: 44,
            child: Text(
              '${analysis.confidence.toStringAsFixed(0)}%',
              textAlign: TextAlign.right,
              style: const TextStyle(
                fontWeight: FontWeight.w700,
                color: AppColors.ink,
              ),
            ),
          ),
          if (onDelete != null || onCorrect != null)
            PopupMenuButton<String>(
              tooltip: 'More actions',
              icon: const Icon(Icons.more_vert, size: 20, color: AppColors.muted),
              onSelected: (value) {
                if (value == 'correct') onCorrect?.call();
                if (value == 'delete') onDelete?.call();
              },
              itemBuilder: (context) => [
                if (onCorrect != null)
                  const PopupMenuItem<String>(
                    value: 'correct',
                    child: Text('Correct result'),
                  ),
                if (onDelete != null)
                  const PopupMenuItem<String>(
                    value: 'delete',
                    child: Text('Delete'),
                  ),
              ],
            ),
        ],
      ),
    );
  }
}
