import 'package:flutter/material.dart';
import '../constants/defect_categories.dart';
import '../models/analysis.dart';

/// One row in "Recent Analyses" and the History list.
class AnalysisTile extends StatelessWidget {
  final Analysis analysis;

  const AnalysisTile({super.key, required this.analysis});

  @override
  Widget build(BuildContext context) {
    final color = DefectCategories.colorOf(analysis.defectCategory);

    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Row(
        children: [
          CircleAvatar(
            radius: 20,
            backgroundColor: color.withAlpha(45),
            child: Icon(Icons.coffee, color: color, size: 20),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(analysis.beanType,
                    style: const TextStyle(fontWeight: FontWeight.w600)),
                const SizedBox(height: 2),
                Text(
                  analysis.formattedDate,
                  style: const TextStyle(fontSize: 12, color: Colors.black54),
                ),
              ],
            ),
          ),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
            decoration: BoxDecoration(
              color: color.withAlpha(45),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Text(
              analysis.defectCategory,
              style: TextStyle(
                color: color,
                fontSize: 12,
                fontWeight: FontWeight.w700,
              ),
            ),
          ),
          const SizedBox(width: 12),
          SizedBox(
            width: 52,
            child: Text(
              '${analysis.confidence.toStringAsFixed(0)}%',
              textAlign: TextAlign.right,
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
          ),
        ],
      ),
    );
  }
}
