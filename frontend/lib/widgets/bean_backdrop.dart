import 'dart:math' as math;

import 'package:flutter/material.dart';

/// Decorative coffee beans and leaves drawn along the bottom of the
/// login / sign-up screens (original vector art, no image files needed).
class BeanBackdrop extends StatelessWidget {
  const BeanBackdrop({super.key});

  @override
  Widget build(BuildContext context) {
    return const CustomPaint(painter: _BeanPainter(), size: Size.infinite);
  }
}

class _BeanPainter extends CustomPainter {
  const _BeanPainter();

  static const _browns = [
    Color(0xFF5A3A24),
    Color(0xFF6B4630),
    Color(0xFF4A2E1C),
    Color(0xFF7A5238),
  ];

  @override
  void paint(Canvas canvas, Size size) {
    final rnd = math.Random(7);
    final count = (size.width * size.height / 850).round();

    // Beans: more of them near the bottom edge, thinning out upwards.
    final beans = <List<double>>[];
    for (var i = 0; i < count; i++) {
      final y =
          (size.height - math.pow(rnd.nextDouble(), 2.2) * size.height * 0.95)
              .toDouble();
      beans.add([
        rnd.nextDouble() * size.width,
        y,
        rnd.nextDouble() * math.pi,
        rnd.nextDouble(),
      ]);
    }
    beans.sort((a, b) => a[1].compareTo(b[1]));

    for (final b in beans) {
      canvas.save();
      canvas.translate(b[0], b[1]);
      canvas.rotate(b[2]);
      final base = _browns[(b[3] * _browns.length).floor() % _browns.length];
      canvas.drawOval(
        Rect.fromCenter(center: Offset.zero, width: 28, height: 18),
        Paint()..color = base,
      );
      canvas.drawOval(
        Rect.fromCenter(center: const Offset(-3, -3), width: 12, height: 5),
        Paint()..color = const Color(0x22FFFFFF),
      );
      final crease = Path()
        ..moveTo(-11, 0)
        ..quadraticBezierTo(-4, -4, 0, 0)
        ..quadraticBezierTo(4, 4, 11, 0);
      canvas.drawPath(
        crease,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.8
          ..strokeCap = StrokeCap.round
          ..color = const Color(0xFF2E1B10),
      );
      canvas.restore();
    }

    // A few leaves resting on top of the beans.
    _leaf(
      canvas,
      Offset(size.width * 0.06, size.height * 0.42),
      46,
      -0.5,
      const Color(0xFF4F7B3B),
    );
    _leaf(
      canvas,
      Offset(size.width * 0.10, size.height * 0.46),
      38,
      -1.2,
      const Color(0xFF3E6430),
    );
    _leaf(
      canvas,
      Offset(size.width * 0.94, size.height * 0.40),
      46,
      math.pi + 0.5,
      const Color(0xFF4F7B3B),
    );
    _leaf(
      canvas,
      Offset(size.width * 0.90, size.height * 0.45),
      38,
      math.pi + 1.2,
      const Color(0xFF3E6430),
    );
  }

  void _leaf(Canvas canvas, Offset at, double len, double angle, Color color) {
    canvas.save();
    canvas.translate(at.dx, at.dy);
    canvas.rotate(angle);
    final wid = len * 0.28;
    final path = Path()
      ..moveTo(0, 0)
      ..quadraticBezierTo(len * 0.5, -wid, len, 0)
      ..quadraticBezierTo(len * 0.5, wid, 0, 0);
    canvas.drawPath(path, Paint()..color = color);
    canvas.drawLine(
      Offset.zero,
      Offset(len * 0.92, 0),
      Paint()
        ..color = const Color(0x55FFFFFF)
        ..strokeWidth = 1.4,
    );
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
