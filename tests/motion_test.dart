// Copy with assets/motion.dart into any Flutter package and fix the import to run.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:motion_check/motion.dart';

void main() {
  Widget app(Widget w, {bool calm = false}) => MaterialApp(
        home: Builder(
          builder: (c) => MediaQuery(
            data: MediaQuery.of(c).copyWith(disableAnimations: calm),
            child: Scaffold(body: Center(child: w)),
          ),
        ),
      );

  testWidgets('press sinks to 95%', (t) async {
    await t.pumpWidget(app(PressScale(child: FilledButton(onPressed: () {}, child: const Text('Go')))));
    final g = await t.startGesture(t.getCenter(find.text('Go')));
    await t.pump();
    await t.pump(const Duration(milliseconds: 100));
    expect(t.widget<AnimatedScale>(find.byType(AnimatedScale)).scale, .95);
    await g.up();
    await t.pumpAndSettle();
  });

  testWidgets('number rolls and stays readable', (t) async {
    await t.pumpWidget(app(const RollingNumber('1,204')));
    await t.pumpWidget(app(const RollingNumber('11,391')));
    await t.pump(const Duration(milliseconds: 150));
    await t.pumpAndSettle();
    expect(find.bySemanticsLabel('11,391'), findsOneWidget);
    expect(find.byType(Text), findsNWidgets(6));
  });

  testWidgets('reduced motion shows the finished tick', (t) async {
    await t.pumpWidget(app(const SuccessTick(), calm: true));
    expect(t.hasRunningAnimations, isFalse);
  });

  testWidgets('tick, lift and heavy pull run without errors', (t) async {
    await t.pumpWidget(app(const SuccessTick()));
    await t.pump(const Duration(milliseconds: 200));
    await t.pumpAndSettle();
    await t.pumpWidget(app(ReorderableListView(
      physics: const HeavyPullPhysics(),
      proxyDecorator: liftOnDrag,
      onReorder: (a, b) {},
      children: [for (var i = 0; i < 3; i++) ListTile(key: ValueKey(i), title: Text('$i'))],
    )));
    final g = await t.startGesture(t.getCenter(find.text('0')));
    await t.pump(const Duration(seconds: 1));
    await g.moveBy(const Offset(0, 80));
    await t.pump(const Duration(milliseconds: 300));
    await g.up();
    await t.pumpAndSettle();
    expect(t.takeException(), isNull);
  });
}
