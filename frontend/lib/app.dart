import 'package:flutter/material.dart';
import 'constants/app_theme.dart';
import 'screens/login_screen.dart';
import 'screens/report_form_screen.dart';

/// Root widget: app-wide theme and the first screen.
class KapeCheckApp extends StatelessWidget {
  const KapeCheckApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'KapeCheck',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.light,
      home: const LoginScreen(),
      routes: {
        '/report': (_) => const ReportFormScreen(),
      },
    );
  }
}
