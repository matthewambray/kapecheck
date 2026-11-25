import 'package:flutter/material.dart';

import '../screens/home_screen.dart';
import '../screens/login_screen.dart';
import '../screens/register_screen.dart';

/// Central place for moving between the top-level screens.
class AppRoutes {
  AppRoutes._();

  /// Replace the current screen with the login screen.
  static void toLogin(BuildContext context) {
    Navigator.pushReplacement(
      context,
      MaterialPageRoute(builder: (_) => const LoginScreen()),
    );
  }

  /// Open the sign-up screen on top of the current one.
  static void toRegister(BuildContext context) {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (_) => const RegisterScreen()),
    );
  }

  /// Replace the current screen with the logged-in app.
  static void toHome(BuildContext context, String token) {
    Navigator.pushReplacement(
      context,
      MaterialPageRoute(builder: (_) => HomeScreen(token: token)),
    );
  }
}
