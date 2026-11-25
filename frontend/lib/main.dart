import 'package:flutter/material.dart';

import 'screens/landing_screen.dart';

void main() {
  runApp(const KapeCheckApp());
}

class KapeCheckApp extends StatelessWidget {
  const KapeCheckApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'KapeCheck',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        scaffoldBackgroundColor: const Color(0xFFF7F3EA),
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF2F4A34),
          primary: const Color(0xFF2F4A34),
        ),
        useMaterial3: true,
      ),
      home: const LandingScreen(),
    );
  }
}