import 'package:flutter/material.dart';

/// App-wide palette: green-bean sage + roasted espresso on warm parchment.
/// Old names (sidebarGreen, green, ink, cream, border) are kept so every
/// existing screen keeps compiling.
class AppColors {
  AppColors._();

  // Brand
  static const Color espresso = Color(0xFF241810); // deepest brown
  static const Color roast = Color(0xFF3B271A); // sidebar / dark panels
  static const Color bean = Color(0xFF6B4630); // mid brown
  static const Color green = Color(0xFF4F7B3B); // primary action
  static const Color greenDark = Color(0xFF3A5C2B);
  static const Color greenSoft = Color(0xFFE4EDD9); // tinted backgrounds
  static const Color gold = Color(0xFFC9A24B); // crema accent

  // Surfaces and text
  static const Color cream = Color(0xFFF6F2E9); // page background
  static const Color surface = Colors.white;
  static const Color ink = Color(0xFF2A2018); // titles
  static const Color muted = Color(0xFF7A6E63); // secondary text
  static const Color border = Color(0xFFE6DFD2);
  static const Color danger = Color(0xFFC0392B);

  // Legacy alias: the navigation sidebar is now roasted brown.
  static const Color sidebarGreen = roast;
}
