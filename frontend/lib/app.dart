import 'package:flutter/material.dart';
import 'constants/app_colors.dart';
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
      theme: ThemeData(
        scaffoldBackgroundColor: AppColors.cream,
        colorScheme: ColorScheme.fromSeed(
          seedColor: AppColors.green,
          primary: AppColors.green,
        ),
        useMaterial3: true,
      ),
      home: const LoginScreen(),
      routes: {
        '/report': (_) => const ReportFormScreen(),
      },
    );
  }
}
