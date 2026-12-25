// Six premium motion details for Flutter. No packages needed.
// Card expand: AnimatedSize(duration: 350ms, curve: Curves.easeOutCubic).
import 'dart:ui' show PathMetric;

import 'package:flutter/material.dart';

bool _calm(BuildContext context) => MediaQuery.disableAnimationsOf(context);

/// Sinks to 95% on touch down, springs back on release.
class PressScale extends StatefulWidget {
  const PressScale({required this.child, super.key});

  /// A real button. This widget only adds the motion, so semantics stay intact.
  final Widget child;

  @override
  State<PressScale> createState() => _PressScaleState();
}

class _PressScaleState extends State<PressScale> {
  bool _down = false;

  void _set(bool down) => setState(() => _down = down);

  @override
  Widget build(BuildContext context) => Listener(
        onPointerDown: (_) => _set(true),
        onPointerUp: (_) => _set(false),
        onPointerCancel: (_) => _set(false),
        child: AnimatedScale(
          scale: _down && !_calm(context) ? 0.95 : 1,
          duration: Duration(milliseconds: _down ? 60 : 220),
          curve: _down ? Curves.easeOut : Curves.easeOutBack,
          child: widget.child,
        ),
      );
}

/// Digits roll into place 100 ms apart when [value] changes.
class RollingNumber extends StatelessWidget {
  const RollingNumber(this.value, {this.style, super.key});

  final String value;
  final TextStyle? style;

  @override
  Widget build(BuildContext context) {
    final text = (style ?? DefaultTextStyle.of(context).style)
        .copyWith(fontFeatures: const [FontFeature.tabularFigures()]);
    return Semantics(
      label: value,
      excludeSemantics: true,
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          for (final (i, ch) in value.characters.indexed)
            ClipRect(
              // Key from the right, so units stay units when a digit is added.
              key: ValueKey(value.length - i),
              child: AnimatedSwitcher(
                duration: _calm(context)
                    ? Duration.zero
                    : Duration(milliseconds: 320 + i * 100),
                switchInCurve: Interval(i * 100 / (320 + i * 100), 1, curve: Curves.easeOutCubic),
                switchOutCurve: const Interval(0.4, 1),
                transitionBuilder: (child, animation) => SlideTransition(
                  position: Tween(
                    begin: Offset(0, child.key == ValueKey(ch) ? 1 : -1),
                    end: Offset.zero,
                  ).animate(animation),
                  child: child,
                ),
                child: Text(ch, key: ValueKey(ch), style: text),
              ),
            ),
        ],
      ),
    );
  }
}

/// Lifts the dragged row 5%. Use as ReorderableListView.proxyDecorator.
Widget liftOnDrag(Widget child, int index, Animation<double> animation) => AnimatedBuilder(
      animation: animation,
      builder: (context, child) {
        final t = Curves.easeOut.transform(animation.value);
        return Transform.scale(
          scale: _calm(context) ? 1 : 1 + 0.05 * t,
          child: Material(elevation: 12 * t, borderRadius: BorderRadius.circular(16), child: child),
        );
      },
      child: child,
    );

/// Overscroll where the list follows the finger at 35%.
class HeavyPullPhysics extends BouncingScrollPhysics {
  const HeavyPullPhysics({super.parent});

  @override
  HeavyPullPhysics applyTo(ScrollPhysics? ancestor) => HeavyPullPhysics(parent: buildParent(ancestor));

  @override
  double frictionFactor(double overscrollFraction) => 0.35;
}

/// The circle draws first, then the tick. 470 ms in total.
class SuccessTick extends StatelessWidget {
  const SuccessTick({this.size = 48, this.color, this.label = 'Done', super.key});

  final double size;
  final Color? color;
  final String label;

  @override
  Widget build(BuildContext context) => Semantics(
        label: label,
        liveRegion: true,
        child: TweenAnimationBuilder<double>(
          tween: Tween(begin: _calm(context) ? 1 : 0, end: 1),
          duration: const Duration(milliseconds: 470),
          builder: (context, t, _) => CustomPaint(
            size: Size.square(size),
            painter: _TickPainter(t, color ?? Theme.of(context).colorScheme.primary),
          ),
        ),
      );
}

class _TickPainter extends CustomPainter {
  const _TickPainter(this.t, this.color);

  final double t;
  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    final s = size.width / 48;
    final paint = Paint()
      ..color = color
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3 * s
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round;
    final circle = Path()..addArc(Rect.fromCircle(center: size.center(Offset.zero), radius: 21 * s), -1.57, 6.28);
    final tick = Path()
      ..moveTo(15 * s, 25 * s)
      ..lineTo(21 * s, 31 * s)
      ..lineTo(33 * s, 18 * s);
    void draw(Path path, double part) {
      final PathMetric m = path.computeMetrics().first;
      if (part > 0) canvas.drawPath(m.extractPath(0, m.length * Curves.easeOut.transform(part.clamp(0, 1))), paint);
    }

    draw(circle, t / 0.62);
    draw(tick, (t - 0.62) / 0.38);
  }

  @override
  bool shouldRepaint(_TickPainter old) => old.t != t || old.color != color;
}
