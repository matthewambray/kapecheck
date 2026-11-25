import 'package:flutter/material.dart';

import '../constants/app_colors.dart';
import '../constants/defect_categories.dart';
import '../models/analysis.dart';
import 'bean_icon.dart';

/// One row in "Recent Analyses" and the History list.
class AnalysisTile extends StatelessWidget {
  final Analysis analysis;

  const AnalysisTile({super.key, required this.analysis});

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
        ],
      ),
    );
  }
}
