import 'package:flutter_test/flutter_test.dart';

import 'package:didpong/main.dart';

void main() {
  testWidgets('Home shows the app name and both players', (tester) async {
    await tester.pumpWidget(const DidPongApp());

    expect(find.text('DIDPONG'), findsOneWidget);
    expect(find.text('LEFT'), findsOneWidget);
    expect(find.text('RIGHT'), findsOneWidget);
  });
}
