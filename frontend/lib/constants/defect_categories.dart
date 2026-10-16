import 'package:flutter/material.dart';

/// The four defect classes the system predicts, and their colours.
class DefectCategories {
  DefectCategories._();

  static const List<String> order = [
    'Normal',
    'Broken',
    'Discolored',
    'Insect-Damaged',
  ];

  static Color colorOf(String name) {
    switch (name) {
      case 'Normal':
        return const Color(0xFF4F8A3C);
      case 'Broken':
        return const Color(0xFFF2994A);
      case 'Discolored':
        return const Color(0xFFE6B93C);
      case 'Insect-Damaged':
        return const Color(0xFFE0523B);
      default:
        return Colors.grey;
    }
  }
}
