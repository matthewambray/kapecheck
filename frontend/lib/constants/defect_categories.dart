import 'package:flutter/material.dart';

/// The four defect classes the system predicts, with colours and short notes.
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
        return const Color(0xFFE08A2E);
      case 'Discolored':
        return const Color(0xFFC9A227);
      case 'Insect-Damaged':
        return const Color(0xFFD14B35);
      default:
        return Colors.grey;
    }
  }

  static IconData iconOf(String name) {
    switch (name) {
      case 'Normal':
        return Icons.verified_outlined;
      case 'Broken':
        return Icons.broken_image_outlined;
      case 'Discolored':
        return Icons.invert_colors_on_outlined;
      case 'Insect-Damaged':
        return Icons.bug_report_outlined;
      default:
        return Icons.help_outline;
    }
  }

  /// One-line meaning shown on the result card.
  static String noteOf(String name) {
    switch (name) {
      case 'Normal':
        return 'No visible defect. The bean looks sound.';
      case 'Broken':
        return 'The bean is cracked, chipped or split.';
      case 'Discolored':
        return 'Colour is uneven or off, e.g. dark or stained patches.';
      case 'Insect-Damaged':
        return 'Bore holes or feeding marks are visible.';
      default:
        return '';
    }
  }
}
