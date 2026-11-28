import 'dart:math' as math;

import 'package:flutter/material.dart';

import 'login_screen.dart';
import 'register_screen.dart';

// Palette: same cream/green the app theme in main.dart already uses,
// plus the brown from the KapeCheck logo.
const _kBg = Color(0xFFF7F3EA);
const _kGreen = Color(0xFF2F4A34);
const _kBrown = Color(0xFF8A4B14);
const _kText = Color(0xFF3A2A1C);
const _kMuted = Color(0xFF6B5A4A);
const _kBorder = Color(0xFFE4D9C8);
const _kPhoto = Color(0xFFEFE6D8);
const _kOutline = Color(0xFF8F7355);

/// Front page shown first when KapeCheck launches (web and mobile).
///
/// Responsive: one column on narrow screens, two-column hero on wide ones.
/// The sample result card is a static preview, not real classifier output.
class LandingScreen extends StatefulWidget {
  const LandingScreen({super.key});

  @override
  State<LandingScreen> createState() => _LandingScreenState();
}

class _LandingScreenState extends State<LandingScreen> {
  final _howKey = GlobalKey();
  final _privacyKey = GlobalKey();
   final _scrollController = ScrollController(); // NEW


  // NEW
  void _scrollToTop() {
    if (!_scrollController.hasClients) return;
    _scrollController.animateTo(
      0,
      duration: const Duration(milliseconds: 400),
      curve: Curves.easeInOut,
    );
  }

  // NEW (if you already have a dispose(), just add the one line inside it)
  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  void _scrollTo(GlobalKey key) {
    final ctx = key.currentContext;
    if (ctx == null) return;
    Scrollable.ensureVisible(
      ctx,
      duration: const Duration(milliseconds: 400),
      curve: Curves.easeInOut,
    );
  }

  void _openLogin() {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (_) => const LoginScreen()),
    );
  }

  void _openRegister() {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (_) => const RegisterScreen()),
    );
  }

    @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: _kBg,
      body: SafeArea(
        child: LayoutBuilder(
          builder: (context, constraints) {
            final wide = constraints.maxWidth >= 860;

            // Approximate height of the pinned header bar.
            final headerH = wide ? 72.0 : 66.0;
            // Height of the scrolling area (window minus pinned header).
            final viewH = math.max(0.0, constraints.maxHeight - headerH);
            // One full screen per section, minus its bottom padding.
            final fullHeight = math.max(0.0, viewH - (wide ? 72 : 48));

            return Stack(
              children: [
                Positioned.fill(
                  child: _FloatingBackground(width: constraints.maxWidth),
                ),
                Column(
                  children: [
                    // PINNED header: stays on top while the page scrolls.
                      Container(
                      width: double.infinity,
                      color: const Color(0xEBF7F3EA), // cream, ~92% opaque
                      padding: EdgeInsets.fromLTRB(
                        wide ? 24 : 16, // left: distance of logo from the edge
                        0,
                        wide ? 24 : 16, // right: distance of buttons from the edge
                        12,
                      ),
                      child: _Header(
                        wide: wide,
                        onHome: _scrollToTop,   // NEW
                        onHow: () => _scrollTo(_howKey),
                        onPrivacy: () => _scrollTo(_privacyKey),
                        onSignIn: _openLogin,
                      ),
                    ),
                    // Everything below the header scrolls.
                    Expanded(
                      child: SingleChildScrollView(
                            controller: _scrollController,
                        child: Column(
                          children: [
                            _Section(
                              wide: wide,
                              child: ConstrainedBox(
                                constraints: BoxConstraints(
                                  minHeight:
                                      wide ? math.max(0.0, viewH - 44) : 0.0,
                                ),
                                child: _Hero(
                                  wide: wide,
                                  onCreate: _openRegister,
                                  onSignIn: _openLogin,
                                ),
                              ),
                            ),
                            _Section(
                              key: _howKey,
                              wide: wide,
                              child: ConstrainedBox(
                                constraints:
                                    BoxConstraints(minHeight: fullHeight),
                                child: Align(
                                  alignment: Alignment.center,
                                  child: _Steps(wide: wide),
                                ),
                              ),
                            ),
                            _Section(
                              key: _privacyKey,
                              wide: wide,
                              child: ConstrainedBox(
                                constraints:
                                    BoxConstraints(minHeight: fullHeight),
                                child: Align(
                                  alignment: Alignment.center,
                                  child: _ConditionsAndPrivacy(wide: wide),
                                ),
                              ),
                            ),
                            _WaveFooter(wide: wide),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
              ],
            );
          },
        ),
      ),
    );
  }
}

ButtonStyle _primaryStyle() => ElevatedButton.styleFrom(
  backgroundColor: _kGreen,
  foregroundColor: Colors.white,
  minimumSize: const Size(0, 48),
  padding: const EdgeInsets.symmetric(horizontal: 24),
  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
  textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
);

ButtonStyle _outlineStyle() => OutlinedButton.styleFrom(
  foregroundColor: _kText,
  minimumSize: const Size(0, 48),
  padding: const EdgeInsets.symmetric(horizontal: 24),
  side: const BorderSide(color: _kOutline),
  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
    textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
).copyWith(
  foregroundColor: WidgetStateProperty.resolveWith<Color?>(
    (states) => states.contains(WidgetState.hovered) ? _kGreen : _kText,
  ),
  side: WidgetStateProperty.resolveWith<BorderSide?>(
    (states) => BorderSide(
      color: states.contains(WidgetState.hovered) ? _kGreen : _kOutline,
    ),
  ),
);

/// Header buttons: filled forest green with white text on hover/focus.
ButtonStyle _navStyle() => TextButton.styleFrom(
  foregroundColor: _kMuted,
  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
).copyWith(
  backgroundColor: WidgetStateProperty.resolveWith<Color?>(
    (states) => states.contains(WidgetState.hovered) ||
            states.contains(WidgetState.focused)
        ? _kGreen
        : Colors.transparent,
  ),
  foregroundColor: WidgetStateProperty.resolveWith<Color?>(
    (states) => states.contains(WidgetState.hovered) ||
            states.contains(WidgetState.focused)
        ? Colors.white
        : _kMuted,
  ),
  overlayColor: WidgetStateProperty.all(Colors.transparent),
);

/// Centers content at a readable max width with responsive side padding.
class _Section extends StatelessWidget {
  const _Section({
    super.key,
    required this.wide,
    required this.child,
    this.bottom,
  });

  final bool wide;
  final double? bottom;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final side = wide ? 40.0 : 20.0;
    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 1120),
        child: Padding(
          padding: EdgeInsets.fromLTRB(
            side,
            0,
            side,
            bottom ?? (wide ? 72 : 48),
          ),
          child: child,
        ),
      ),
    );
  }
}

class _Header extends StatelessWidget {
  const _Header({
    required this.wide,
    required this.onHome,
    required this.onHow,
    required this.onPrivacy,
    required this.onSignIn,
  });

  final bool wide;
  final VoidCallback onHow;
  final VoidCallback onHome;
  final VoidCallback onPrivacy;
  final VoidCallback onSignIn;

  @override
  Widget build(BuildContext context) {
    // Tweak this if the text still looks too high or low next to the logo.
    // Positive = text moves down, negative = text moves up.
    const double textNudge = 6;

    return Padding(
      padding: const EdgeInsets.only(top: 16),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.center,
        children: [
          Image.asset(
            'assets/images/logo.png',
            height: wide ? 50 : 40,
            excludeFromSemantics: true,
          ),
          const SizedBox(width: 10),
          Transform.translate(
            offset: const Offset(0, textNudge),
            child: Text.rich(
              const TextSpan(
                children: [
                  TextSpan(
                    text: 'Kape',
                    style: TextStyle(color: _kText),
                  ),
                  TextSpan(
                    text: 'Check',
                    style: TextStyle(color: _kGreen),
                  ),
                ],
              ),
              style: const TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.w700,
                height: 1.10,
              ),
            ),
          ),
          const Spacer(),
          if (wide) ...[
            TextButton(
              onPressed: onHome,
              style: _navStyle(),
              child: const Text('Home'),
            ),
            TextButton(
              onPressed: onHow,
              style: _navStyle(),
              child: const Text('How it works'),
            ),
            TextButton(
              onPressed: onPrivacy,
              style: _navStyle(),
              child: const Text('Privacy'),
            ),
            const SizedBox(width: 12),
          ] else
            PopupMenuButton<String>(
              icon: const Icon(Icons.menu, color: _kText),
              tooltip: 'Menu',
              color: _kBg,
              onSelected: (value) {
                if (value == 'home') onHome();
                if (value == 'how') onHow();
                if (value == 'privacy') onPrivacy();
              },
              itemBuilder: (context) => const [
                PopupMenuItem(value: 'home', child: Text('Home')),
                PopupMenuItem(value: 'how', child: Text('How it works')),
                PopupMenuItem(value: 'privacy', child: Text('Privacy')),
              ],
            ),
        ],
      ),
    );
  }
}

class _Hero extends StatelessWidget {
  const _Hero({
    required this.wide,
    required this.onCreate,
    required this.onSignIn,
  });

  final bool wide;
  final VoidCallback onCreate;
  final VoidCallback onSignIn;

  @override
  Widget build(BuildContext context) {
    final createButton = ElevatedButton(
      onPressed: onCreate,
      style: _primaryStyle(),
      child: const Text('Create account'),
    );
    final signInButton = OutlinedButton(
      onPressed: onSignIn,
      style: _outlineStyle(),
      child: const Text('Log in'),
    );

    final text = Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const _Chip(label: 'Coffee bean analysis', color: _kBrown),
        const SizedBox(height: 20),
        Text.rich(
          TextSpan(
            style: TextStyle(
              fontSize: wide ? 56 : 36,
              height: 1.08,
              fontWeight: FontWeight.w700,
              color: _kText,
            ),
            children: const [
              TextSpan(text: 'Know your '),
              TextSpan(
                text: 'beans',
                style: TextStyle(color: _kGreen),
              ),
              TextSpan(text: ' before you roast.'),
            ],
          ),
        ),
        const SizedBox(height: 10),
        const _HeadlineUnderline(),
        const SizedBox(height: 20),
        Text(
          'Upload one photo of a coffee bean. KapeCheck tells you the bean '
          'type, its defect condition, and how confident the analysis is.',
          style: TextStyle(
            fontSize: wide ? 19 : 16,
            height: 1.5,
            color: _kMuted,
          ),
        ),
        const SizedBox(height: 28),
        if (wide)
          Wrap(
            spacing: 12,
            runSpacing: 12,
            children: [createButton, signInButton],
          )
        else
          Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [createButton, const SizedBox(height: 12), signInButton],
          ),
        const SizedBox(height: 20),
        const Text(
          'A preliminary aid, not a substitute for certified grading or '
          'human inspection.',
          style: TextStyle(fontSize: 13, color: _kMuted),
        ),
      ],
    );

    if (!wide) {
      return Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [text, const SizedBox(height: 32), const _SampleCard()],
      );
    }
    return Row(
      crossAxisAlignment: CrossAxisAlignment.center,
      children: [
        Expanded(flex: 11, child: text),
        const SizedBox(width: 56),
        const Expanded(flex: 10, child: _SampleCard()),
      ],
    );
  }
}

/// Static preview of what a result looks like. Not real model output.
class _SampleCard extends StatelessWidget {
  const _SampleCard();

  @override
  Widget build(BuildContext context) {
    const mutedSmall = TextStyle(fontSize: 13, color: _kMuted);
    return _Card(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text('Sample result', style: mutedSmall),
            ],
          ),
          const SizedBox(height: 16),
                    ClipRRect(
            borderRadius: BorderRadius.circular(14),
            child: SizedBox(
              height: 150,
              width: double.infinity,
              child: Image.asset(
                'assets/images/sample_bean.png',
                fit: BoxFit.cover,
                semanticLabel: 'Sample coffee bean photo',
                // If the file is missing, show the old placeholder instead.
                errorBuilder: (context, error, stackTrace) => Container(
                  color: _kPhoto,
                  alignment: Alignment.center
                ),
              ),
            ),
          ),
          const SizedBox(height: 20),
          const Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text('Bean type', style: TextStyle(color: _kMuted)),
              Text(
                'Arabica (sample)',
                style: TextStyle(
                  fontSize: 17,
                  fontWeight: FontWeight.w700,
                  color: _kText,
                ),
              ),
            ],
          ),
          const SizedBox(height: 14),
          const Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            crossAxisAlignment: CrossAxisAlignment.center,
            children: [
              Text('Condition', style: TextStyle(color: _kMuted)),
              _Chip(label: 'Discolored Bean', color: _kBrown),
            ],
          ),
          const SizedBox(height: 14),
          const Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text('Confidence', style: TextStyle(color: _kMuted)),
              Text(
                '90%',
                style: TextStyle(
                  fontSize: 17,
                  fontWeight: FontWeight.w700,
                  color: _kText,
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: const LinearProgressIndicator(
              value: 0.9,
              minHeight: 8,
              backgroundColor: _kBorder,
              color: _kGreen,
            ),
          ),
        ],
      ),
    );
  }
}

class _Steps extends StatelessWidget {
  const _Steps({required this.wide});

  final bool wide;

  static const List<(String, String, String)> _items = [
    ('STEP 1', 'Upload', 'Choose one JPEG or PNG photo of a bean.'),
    (
      'STEP 2',
      'Analyze',
      'The image is cleaned up, then two models check bean type and defect '
          'condition.',
    ),
    (
      'STEP 3',
      'Review',
      'See the type, condition, percentage, and time. Each result is saved '
          'to your history.',
    ),
  ];

  static const List<IconData> _icons = [
    Icons.cloud_upload_outlined,
    Icons.search_rounded,
    Icons.check_circle_outline_rounded,
  ];

  Widget _stepCard(int i) {
    final (label, title, body) = _items[i];
    return _Card(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              _NumberBadge(i + 1),
              const SizedBox(width: 10),
              Text(
                label,
                style: const TextStyle(
                  fontSize: 13,
                  fontWeight: FontWeight.w700,
                  color: _kGreen,
                ),
              ),
              const Spacer(),
              _IconBadge(_icons[i]),
            ],
          ),
          const SizedBox(height: 12),
          Text(
            title,
            style: const TextStyle(
              fontSize: 22,
              fontWeight: FontWeight.w700,
              color: _kText,
            ),
          ),
          const SizedBox(height: 8),
          Text(body, style: const TextStyle(height: 1.5, color: _kMuted)),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final cards = [for (var i = 0; i < _items.length; i++) _stepCard(i)];

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'How it works',
          style: TextStyle(
            fontSize: wide ? 32 : 26,
            fontWeight: FontWeight.w700,
            color: _kText,
          ),
        ),
        SizedBox(height: wide ? 28 : 16),
        if (wide)
          IntrinsicHeight(
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                for (var i = 0; i < cards.length; i++) ...[
                  if (i > 0) const _StepArrow(),
                  Expanded(child: cards[i]),
                ],
              ],
            ),
          )
        else
          Column(
            children: [
              for (var i = 0; i < cards.length; i++) ...[
                if (i > 0) const _StepArrow(down: true),
                SizedBox(width: double.infinity, child: cards[i]),
              ],
            ],
          ),
      ],
    );
  }
}

class _ConditionsAndPrivacy extends StatelessWidget {
  const _ConditionsAndPrivacy({required this.wide});

  final bool wide;

  @override
  Widget build(BuildContext context) {
    const titleStyle = TextStyle(
      fontSize: 22,
      fontWeight: FontWeight.w700,
      color: _kText,
    );

    final conditions = _Card(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: const [
          Text('Four conditions checked', style: titleStyle),
          SizedBox(height: 16),
          Wrap(
            spacing: 10,
            runSpacing: 10,
            children: [
              _Chip(label: 'Normal Bean'),
              _Chip(label: 'Broken Bean'),
              _Chip(label: 'Discolored Bean'),
              _Chip(label: 'Insect Damaged Bean'),
            ],
          ),
        ],
      ),
    );

    final privacy = _Card(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: const [
          Text('Your history stays yours', style: titleStyle),
          SizedBox(height: 8),
          Text(
            'Only you can open your own analyses. Failed analyses are never '
            'saved as results.',
            style: TextStyle(height: 1.5, color: _kMuted),
          ),
        ],
      ),
    );

    if (!wide) {
      return Column(
        children: [
          SizedBox(width: double.infinity, child: conditions),
          const SizedBox(height: 12),
          SizedBox(width: double.infinity, child: privacy),
        ],
      );
    }
    return IntrinsicHeight(
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Expanded(child: conditions),
          const SizedBox(width: 24),
          Expanded(child: privacy),
        ],
      ),
    );
  }
}

class _Card extends StatelessWidget {
  const _Card({required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(24),
      decoration: BoxDecoration(
        color: const Color.fromRGBO(255, 255, 255, 0.94),
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: _kBorder),
        boxShadow: const [
          BoxShadow(
            color: Color(0x142F4A34),
            blurRadius: 24,
            offset: Offset(0, 8),
          ),
        ],
      ),
      child: child,
    );
  }
}

class _Chip extends StatelessWidget {
  const _Chip({required this.label, this.color});

  final String label;
  final Color? color;

  @override
  Widget build(BuildContext context) {
    final c = color ?? _kText;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: color ?? _kOutline),
      ),
      child: Text(label, style: TextStyle(fontSize: 14, color: c)),
    );
  }
}

// ===========================================================================
// Visual enhancements (decorations, animation, waves, step-card extras).
// None of these change content, navigation or behavior.
// ===========================================================================

/// One floating coffee bean or swaying leaf.
class _Deco {
  const _Deco(
    this.leaf,
    this.ax,
    this.ay,
    this.size,
    this.rot,
    this.phase,
    this.amp,
  );

  final bool leaf; // true = leaf, false = coffee bean
  final double ax, ay; // position, -1..1 across the screen (outer edges)
  final double size; // width in px
  final double rot; // resting rotation (radians)
  final double phase; // 0..1, so items don't move in sync
  final double amp; // float distance in px

  Widget build(double t, double scale) {
    final sn = math.sin(2 * math.pi * (t + phase));
    final cs = math.cos(2 * math.pi * (t + phase));
    final dim = size * scale;
    final Widget art = leaf
        ? SizedBox(
            width: dim,
            height: dim * 1.5,
            child: const CustomPaint(painter: _LeafPainter()),
          )
        : SizedBox(
            width: dim,
            height: dim * 1.4,
            child: const CustomPaint(painter: _BeanPainter()),
          );
    final Widget moving = leaf
        // leaves sway gently around their stem
        ? Transform.rotate(
            angle: rot + sn * 0.10,
            alignment: Alignment.bottomCenter,
            child: art,
          )
        // beans float slowly up/down and drift a little
        : Transform.translate(
            offset: Offset(cs * amp * 0.4, sn * amp),
            child: Transform.rotate(angle: rot + cs * 0.05, child: art),
          );
    return Align(alignment: Alignment(ax, ay), child: moving);
  }
}

const List<_Deco> _kDecoWide = [
  _Deco(true, -1.02, -0.70, 96, -0.45, 0.00, 6),
  _Deco(false, -0.97, -0.38, 46, 0.70, 0.20, 10),
  _Deco(true, -0.98, 0.05, 40, 0.80, 0.45, 5),
  _Deco(false, -0.95, 0.55, 30, 0.20, 0.10, 8),
  _Deco(true, -1.02, 0.85, 80, -0.20, 0.55, 5),
  _Deco(true, 1.00, -0.92, 70, 0.60, 0.30, 6),
  _Deco(false, 0.98, -0.45, 44, -0.50, 0.65, 10),
  _Deco(true, 1.04, 0.35, 110, 0.35, 0.80, 6),
];

const List<_Deco> _kDecoNarrow = [
  _Deco(true, 1.08, -0.92, 56, 0.60, 0.00, 4),
  _Deco(false, -1.08, -0.35, 40, 0.70, 0.30, 8),
  _Deco(true, 1.10, 0.25, 64, 0.40, 0.60, 4),
  _Deco(true, -1.10, 0.75, 60, -0.30, 0.80, 4),
];

/// Soft curves + slowly floating beans and leaves, placed on the outer
/// edges and drawn behind the page content. Not tappable, hidden from
/// screen readers, and it stops moving when the device's "reduce motion"
/// setting is on.
class _FloatingBackground extends StatefulWidget {
  const _FloatingBackground({required this.width});

  final double width;

  @override
  State<_FloatingBackground> createState() => _FloatingBackgroundState();
}

class _FloatingBackgroundState extends State<_FloatingBackground>
    with SingleTickerProviderStateMixin {
  late final AnimationController _c = AnimationController(
    vsync: this,
    duration: const Duration(seconds: 16),
  );

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (MediaQuery.of(context).disableAnimations) {
      _c.stop();
    } else if (!_c.isAnimating) {
      _c.repeat();
    }
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final w = widget.width;
    final narrow = w < 600;
    final items = narrow ? _kDecoNarrow : _kDecoWide;
    final scale = narrow ? 1.0 : (w >= 1100 ? 1.0 : 0.8);
    final opacity = narrow ? 0.40 : 0.85;

    return IgnorePointer(
      child: ExcludeSemantics(
        child: RepaintBoundary(
          child: Stack(
            fit: StackFit.expand,
            children: [
              const CustomPaint(painter: _OrganicPainter()),
              AnimatedBuilder(
                animation: _c,
                builder: (context, _) => Opacity(
                  opacity: opacity,
                  child: Stack(
                    fit: StackFit.expand,
                    children: [for (final d in items) d.build(_c.value, scale)],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _BeanPainter extends CustomPainter {
  const _BeanPainter();

  @override
  void paint(Canvas canvas, Size size) {
    final rect = Offset.zero & size;
    canvas.drawOval(
      rect,
      Paint()
        ..shader = const RadialGradient(
          center: Alignment(-0.3, -0.4),
          radius: 1.0,
          colors: [Color(0xFF9A5A2E), Color(0xFF5A301A)],
        ).createShader(rect),
    );
    final w = size.width, h = size.height;
    canvas.drawPath(
      Path()
        ..moveTo(w * 0.5, h * 0.08)
        ..cubicTo(w * 0.15, h * 0.35, w * 0.85, h * 0.65, w * 0.5, h * 0.92),
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = w * 0.07
        ..strokeCap = StrokeCap.round
        ..color = const Color(0xFF3A1F10),
    );
    canvas.drawOval(
      Rect.fromLTWH(w * 0.18, h * 0.10, w * 0.24, h * 0.16),
      Paint()..color = const Color(0x2EFFFFFF),
    );
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

class _LeafPainter extends CustomPainter {
  const _LeafPainter();

  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width, h = size.height;
    final rect = Offset.zero & size;
    final leaf = Path()
      ..moveTo(w * 0.5, h)
      ..cubicTo(-w * 0.15, h * 0.72, 0, h * 0.15, w * 0.5, 0)
      ..cubicTo(w, h * 0.15, w * 1.15, h * 0.72, w * 0.5, h)
      ..close();
    canvas.drawPath(
      leaf,
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [Color(0xFF8FB07A), Color(0xFF3E6A34)],
        ).createShader(rect),
    );
    canvas.drawPath(
      Path()
        ..moveTo(w * 0.5, h * 0.96)
        ..quadraticBezierTo(w * 0.48, h * 0.5, w * 0.5, h * 0.08),
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.4
        ..strokeCap = StrokeCap.round
        ..color = const Color(0x55FFFFFF),
    );
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

/// Big, very soft curved shapes and thin curved lines in the background.
class _OrganicPainter extends CustomPainter {
  const _OrganicPainter();

  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width, h = size.height;
    canvas.drawPath(
      Path()
        ..moveTo(0, 0)
        ..lineTo(w * 0.62, 0)
        ..cubicTo(w * 0.46, h * 0.08, w * 0.22, h * 0.14, 0, h * 0.34)
        ..close(),
      Paint()..color = const Color(0x1F9DAE78),
    );
    canvas.drawPath(
      Path()
        ..moveTo(w, h * 0.08)
        ..cubicTo(w * 0.88, h * 0.20, w * 0.84, h * 0.42, w, h * 0.62)
        ..close(),
      Paint()..color = const Color(0x1AD9C7A6),
    );
    final line = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.4
      ..color = const Color(0x339DAE78);
    canvas.drawPath(
      Path()
        ..moveTo(0, h * 0.52)
        ..cubicTo(w * 0.10, h * 0.50, w * 0.16, h * 0.62, w * 0.26, h * 0.70),
      line,
    );
    canvas.drawPath(
      Path()
        ..moveTo(w, h * 0.20)
        ..cubicTo(w * 0.94, h * 0.14, w * 0.90, h * 0.22, w * 0.88, h * 0.30),
      line,
    );
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

/// Layered waves (light sage -> deep forest) that melt into the cream page.
class _WaveFooter extends StatelessWidget {
  const _WaveFooter({required this.wide});

  final bool wide;

  @override
  Widget build(BuildContext context) {
    return ExcludeSemantics(
      child: SizedBox(
        width: double.infinity,
        height: wide ? 190 : 110,
        child: const CustomPaint(painter: _WavePainter()),
      ),
    );
  }
}

class _WavePainter extends CustomPainter {
  const _WavePainter();

  void _layer(
    Canvas canvas,
    Size size,
    Color color,
    double base,
    double a,
    double b,
    double c,
  ) {
    final w = size.width, h = size.height;
    final p = Path()
      ..moveTo(0, h * base)
      ..cubicTo(
        w * 0.22,
        h * (base - a),
        w * 0.42,
        h * (base + b),
        w * 0.62,
        h * (base + c),
      )
      ..cubicTo(
        w * 0.80,
        h * (base + c * 1.4),
        w * 0.90,
        h * (base - a * 0.6),
        w,
        h * (base - a * 0.2),
      )
      ..lineTo(w, h)
      ..lineTo(0, h)
      ..close();
    canvas.drawPath(p, Paint()..color = color);
  }

  @override
  void paint(Canvas canvas, Size size) {
    _layer(canvas, size, const Color(0xFFDCE3C2), 0.28, 0.22, 0.18, 0.05);
    _layer(canvas, size, const Color(0xFFB7C497), 0.44, 0.18, 0.20, 0.00);
    _layer(canvas, size, const Color(0xFF7F9565), 0.60, 0.20, 0.16, 0.06);
    _layer(canvas, size, const Color(0xFF4F6E48), 0.74, 0.14, 0.16, 0.04);
    _layer(canvas, size, const Color(0xFF2F4A34), 0.86, 0.12, 0.10, 0.02);
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

/// Small curved green underline beneath the hero headline.
class _HeadlineUnderline extends StatelessWidget {
  const _HeadlineUnderline();

  @override
  Widget build(BuildContext context) {
    return const ExcludeSemantics(
      child: SizedBox(
        width: 96,
        height: 12,
        child: CustomPaint(painter: _UnderlinePainter()),
      ),
    );
  }
}

class _UnderlinePainter extends CustomPainter {
  const _UnderlinePainter();

  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawPath(
      Path()
        ..moveTo(2, size.height * 0.7)
        ..quadraticBezierTo(
          size.width * 0.5,
          0,
          size.width - 2,
          size.height * 0.55,
        ),
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 4
        ..strokeCap = StrokeCap.round
        ..color = _kGreen,
    );
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

/// Circular 1 / 2 / 3 indicator on the "How it works" cards.
class _NumberBadge extends StatelessWidget {
  const _NumberBadge(this.number);

  final int number;

  @override
  Widget build(BuildContext context) {
    return ExcludeSemantics(
      child: Container(
        width: 28,
        height: 28,
        alignment: Alignment.center,
        decoration: const BoxDecoration(color: _kGreen, shape: BoxShape.circle),
        child: Text(
          '$number',
          style: const TextStyle(
            color: Colors.white,
            fontSize: 14,
            fontWeight: FontWeight.w700,
          ),
        ),
      ),
    );
  }
}

/// Simple green icon in a soft circle on the "How it works" cards.
class _IconBadge extends StatelessWidget {
  const _IconBadge(this.icon);

  final IconData icon;

  @override
  Widget build(BuildContext context) {
    return ExcludeSemantics(
      child: Container(
        width: 44,
        height: 44,
        decoration: const BoxDecoration(
          color: Color(0xFFE6ECD6),
          shape: BoxShape.circle,
        ),
        child: Icon(icon, color: _kGreen, size: 24),
      ),
    );
  }
}

/// Arrow between the step cards: right on wide screens, down on narrow.
class _StepArrow extends StatelessWidget {
  const _StepArrow({this.down = false});

  final bool down;

  @override
  Widget build(BuildContext context) {
    return ExcludeSemantics(
      child: SizedBox(
        width: down ? null : 48.0,
        height: down ? 32.0 : null,
        child: Center(
          child: Icon(
            down ? Icons.arrow_downward_rounded : Icons.arrow_forward_rounded,
            size: 22,
            color: const Color(0xFF9DAE78),
          ),
        ),
      ),
    );
  }
}
