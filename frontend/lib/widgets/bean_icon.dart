import 'package:flutter/material.dart';

/// A small coffee-bean glyph (oval with the centre crease), drawn in code so
/// it can be tinted and sized like an icon. Used for the logo and list rows.
class BeanIcon extends StatelessWidget {
  final double size;
  final Color color;
  final Color creaseColor;

  const BeanIcon({
    super.key,
    this.size = 24,
    this.color = Colors.white,
    this.creaseColor = const Color(0xFF3B271A),
  });

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: size,
      height: size,
      child: CustomPaint(painter: _BeanIconPainter(color, creaseColor)),
    );
  }
}

class _BeanIconPainter extends CustomPainter {
  final Color color;
  final Color crease;
  _BeanIconPainter(this.color, this.crease);

  @override
  void paint(Canvas canvas, Size size) {
    final s = size.width;
    canvas.save();
    canvas.translate(s / 2, s / 2);
    canvas.rotate(-0.6);
    canvas.drawOval(
      Rect.fromCenter(center: Offset.zero, width: s * 0.62, height: s * 0.94),
      Paint()..color = color,
    );
    final p = Path()
      ..moveTo(0, -s * 0.42)
      ..quadraticBezierTo(s * 0.14, -s * 0.14, 0, 0)
      ..quadraticBezierTo(-s * 0.14, s * 0.14, 0, s * 0.42);
    canvas.drawPath(
      p,
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = s * 0.075
        ..strokeCap = StrokeCap.round
        ..color = crease,
    );
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant _BeanIconPainter old) =>
      old.color != color || old.crease != crease;
}
