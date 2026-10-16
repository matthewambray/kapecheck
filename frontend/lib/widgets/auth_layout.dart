import 'package:flutter/material.dart';
import '../constants/app_colors.dart';
import 'bean_backdrop.dart';

/// Shared frame for the login and sign-up screens: backdrop, logo, titles,
/// then whatever form [children] the screen provides.
class AuthLayout extends StatelessWidget {
  final String heading;
  final String subheading;
  final List<Widget> children;

  const AuthLayout({
    super.key,
    required this.heading,
    required this.subheading,
    required this.children,
  });

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Stack(
        children: [
          const Positioned(
            left: 0,
            right: 0,
            bottom: 0,
            height: 170,
            child: IgnorePointer(child: BeanBackdrop()),
          ),
          SafeArea(
            child: Center(
              child: SingleChildScrollView(
                padding: const EdgeInsets.symmetric(horizontal: 32, vertical: 24),
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 400),
                  child: Column(
                    children: [
                      const Icon(Icons.coffee, size: 64, color: AppColors.sidebarGreen),
                      const SizedBox(height: 12),
                      const Text(
                        'Coffee Bean\nDefect Classification',
                        textAlign: TextAlign.center,
                        style: TextStyle(
                          fontSize: 24,
                          fontWeight: FontWeight.bold,
                          color: AppColors.ink,
                        ),
                      ),
                      const SizedBox(height: 4),
                      const Text(
                        'Using Image Processing',
                        style: TextStyle(color: Colors.black54),
                      ),
                      const SizedBox(height: 32),
                      Align(
                        alignment: Alignment.centerLeft,
                        child: Text(
                          heading,
                          style: const TextStyle(
                              fontSize: 20, fontWeight: FontWeight.bold),
                        ),
                      ),
                      const SizedBox(height: 4),
                      Align(
                        alignment: Alignment.centerLeft,
                        child: Text(
                          subheading,
                          style: const TextStyle(color: Colors.black54),
                        ),
                      ),
                      const SizedBox(height: 24),
                      ...children,
                    ],
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
