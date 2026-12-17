import 'package:flutter/material.dart';

void main() {
  runApp(const DidPongApp());
}

/// Player colors from SPEC.md: left player = blue, right player = orange.
const leftBlue = Color(0xFF2F80ED);
const rightOrange = Color(0xFFFF8C1A);

class DidPongApp extends StatelessWidget {
  const DidPongApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'DidPong',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: leftBlue,
          brightness: Brightness.dark,
        ),
        scaffoldBackgroundColor: const Color(0xFF0D1117),
      ),
      home: const HomeScreen(),
    );
  }
}

/// Phase 0 placeholder. The real Home screen (list of sessions) comes in Phase 6.
class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final textTheme = Theme.of(context).textTheme;
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(
                'DIDPONG',
                style: textTheme.displayMedium?.copyWith(
                  fontWeight: FontWeight.w900,
                  letterSpacing: 6,
                ),
              ),
              const SizedBox(height: 16),
              const Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  _PlayerTag(label: 'LEFT', color: leftBlue),
                  SizedBox(width: 12),
                  Text('vs'),
                  SizedBox(width: 12),
                  _PlayerTag(label: 'RIGHT', color: rightOrange),
                ],
              ),
              const SizedBox(height: 32),
              Text(
                'Phase 0: the app runs on the phone.',
                style: textTheme.bodyMedium,
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _PlayerTag extends StatelessWidget {
  const _PlayerTag({required this.label, required this.color});

  final String label;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: color,
        borderRadius: BorderRadius.circular(6),
      ),
      child: Text(
        label,
        style: const TextStyle(
          fontWeight: FontWeight.bold,
          color: Colors.white,
        ),
      ),
    );
  }
}
