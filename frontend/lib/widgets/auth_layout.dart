import 'package:flutter/material.dart';

import '../constants/app_colors.dart';
import '../constants/defect_categories.dart';
import 'bean_backdrop.dart';
import 'bean_icon.dart';

/// Shared frame for the login and sign-up screens.
/// Wide screens: dark brand panel on the left, form on the right.
/// Narrow screens: brand lockup on top, form card below.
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
      body: LayoutBuilder(
        builder: (context, c) {
          final wide = c.maxWidth >= 900;
          if (wide) {
            return Row(
              children: [
                const Expanded(flex: 5, child: _BrandPanel()),
                Expanded(flex: 4, child: _formSide(compact: false)),
              ],
            );
          }
          return _formSide(compact: true);
        },
      ),
    );
  }

  Widget _formSide({required bool compact}) {
    return Stack(
      children: [
        if (compact)
          const Positioned(
            left: 0,
            right: 0,
            bottom: 0,
            height: 150,
            child: IgnorePointer(child: BeanBackdrop()),
          ),
        SafeArea(
          child: Center(
            child: SingleChildScrollView(
              padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 24),
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 420),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    if (compact) ...[
                      const Center(child: _LogoMark(dark: false)),
                      const SizedBox(height: 24),
                    ],
                    Text(
                      heading,
                      style: const TextStyle(
                        fontSize: 28,
                        fontWeight: FontWeight.w800,
                        color: AppColors.ink,
                        letterSpacing: -0.3,
                      ),
                    ),
                    const SizedBox(height: 6),
                    Text(
                      subheading,
                      style: const TextStyle(
                        color: AppColors.muted,
                        height: 1.4,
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
    );
  }
}

class _LogoMark extends StatelessWidget {
  final bool dark; // true = on a dark background
  const _LogoMark({required this.dark});

  @override
  Widget build(BuildContext context) {
    final fg = dark ? Colors.white : AppColors.ink;
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Container(
          width: 44,
          height: 44,
          decoration: BoxDecoration(
            color: dark ? const Color(0x22FFFFFF) : AppColors.roast,
            borderRadius: BorderRadius.circular(13),
          ),
          alignment: Alignment.center,
          child: const BeanIcon(size: 26, color: Color(0xFFD9C3A5)),
        ),
        const SizedBox(width: 12),
        Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'KapeCheck',
              style: TextStyle(
                fontSize: 22,
                fontWeight: FontWeight.w800,
                color: fg,
                letterSpacing: -0.3,
              ),
            ),
            Text(
              'Bean quality inspection',
              style: TextStyle(
                fontSize: 12,
                color: dark ? Colors.white60 : AppColors.muted,
              ),
            ),
          ],
        ),
      ],
    );
  }
}

class _BrandPanel extends StatelessWidget {
  const _BrandPanel();

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: const BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [AppColors.roast, AppColors.espresso],
        ),
      ),
      child: Stack(
        children: [
          const Positioned(
            left: 0,
            right: 0,
            bottom: 0,
            height: 230,
            child: IgnorePointer(child: BeanBackdrop()),
          ),
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.fromLTRB(56, 48, 56, 40),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const _LogoMark(dark: true),
                  const Spacer(),
                  const Text(
                    'Inspect every bean\nwith a single photo.',
                    style: TextStyle(
                      color: Colors.white,
                      fontSize: 38,
                      height: 1.15,
                      fontWeight: FontWeight.w800,
                      letterSpacing: -0.8,
                    ),
                  ),
                  const SizedBox(height: 14),
                  const Text(
                    'Image processing and deep learning identify the bean '
                    'type and grade its defects in seconds.',
                    style: TextStyle(
                      color: Colors.white70,
                      height: 1.5,
                      fontSize: 15,
                    ),
                  ),
                  const SizedBox(height: 24),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      for (final name in DefectCategories.order)
                        _DefectChip(name: name),
                    ],
                  ),
                  const SizedBox(
                    height: 150,
                  ), // keeps clear of the bean backdrop
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _DefectChip extends StatelessWidget {
  final String name;
  const _DefectChip({required this.name});

  @override
  Widget build(BuildContext context) {
    final c = DefectCategories.colorOf(name);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
      decoration: BoxDecoration(
        color: const Color(0x1AFFFFFF),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: const Color(0x33FFFFFF)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            width: 8,
            height: 8,
            decoration: BoxDecoration(color: c, shape: BoxShape.circle),
          ),
          const SizedBox(width: 8),
          Text(
            name,
            style: const TextStyle(
              color: Colors.white,
              fontSize: 12.5,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }
}
