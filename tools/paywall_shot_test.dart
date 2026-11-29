// Renders the Gold / Clear offer over the file screen, for the in-app
// purchase review screenshot in App Store Connect.
// Run: OUT_DIR=<out> SCREEN_W=1032 SCREEN_H=1376 DPR=2 flutter test tools/paywall_shot_test.dart
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:in_app_purchase/in_app_purchase.dart';
import 'package:pdf_flip_reader/desktop.dart';
import 'package:pdf_flip_reader/flip_sounds.dart';
import 'package:pdf_flip_reader/l10n.dart';
import 'package:pdf_flip_reader/library_screen.dart';
import 'package:pdf_flip_reader/purchases.dart';
import 'package:pdf_flip_reader/settings.dart';
import 'package:shared_preferences/shared_preferences.dart';

final outDir = Platform.environment['OUT_DIR']!;
final dpr = double.parse(Platform.environment['DPR'] ?? '2');
final size = Size(
  double.parse(Platform.environment['SCREEN_W'] ?? '1032'),
  double.parse(Platform.environment['SCREEN_H'] ?? '1376'),
);

Future<void> loadFont(String family, List<String> files) async {
  final loader = FontLoader(family);
  for (final f in files) {
    final bytes = File(f).readAsBytesSync();
    loader.addFont(Future.value(ByteData.view(bytes.buffer)));
  }
  await loader.load();
}

void main() {
  testWidgets('paywall', (tester) async {
    await tester.runAsync(() async {
      final flutterRoot = Platform.environment['FLUTTER_ROOT'] ?? '/usr/local/flutter';
      await loadFont('AppFont', ['assets/fonts/Sarabun-Regular.ttf', 'assets/fonts/Sarabun-SemiBold.ttf']);
      await loadFont('MaterialIcons', ['$flutterRoot/bin/cache/artifacts/material_fonts/MaterialIcons-Regular.otf']);
    });
    Desktop.canQuit = false;
    // ignore: invalid_use_of_visible_for_testing_member
    SharedPreferences.setMockInitialValues({
      'recents':
          '[{"name":"Grandma\'s Library.pdf","folder":"Download/Stories","path":"/x/a.pdf","page":4},'
          '{"name":"Projector user guide.pdf","folder":"Documents","path":"/x/b.pdf","page":11}]',
    });
    final p = await Purchases.load(selling: true);
    p.storeReady = true;
    p.products[goldId] = ProductDetails(
      id: goldId,
      title: 'Pagelume Gold',
      description: 'Every tool, no ads',
      price: '฿199.00',
      rawPrice: 199,
      currencyCode: 'THB',
    );
    p.products[clearId] = ProductDetails(
      id: clearId,
      title: 'Pagelume Clear',
      description: 'No ads',
      price: '฿99.00',
      rawPrice: 99,
      currencyCode: 'THB',
    );
    final settings = await Settings.load();
    final sounds = FlipSounds(settings);

    tester.view.physicalSize = size * dpr;
    tester.view.devicePixelRatio = dpr;
    final key = GlobalKey();
    await tester.pumpWidget(
      RepaintBoundary(
        key: key,
        child: MaterialApp(
          debugShowCheckedModeBanner: false,
          theme: ThemeData(
            colorSchemeSeed: const Color(0xFF8D6E63),
            brightness: Brightness.dark,
            useMaterial3: true,
            fontFamily: 'AppFont',
          ),
          locale: const Locale('en'),
          supportedLocales: S.supportedLocales,
          localizationsDelegates: const [
            SDelegate(),
            GlobalMaterialLocalizations.delegate,
            GlobalWidgetsLocalizations.delegate,
            GlobalCupertinoLocalizations.delegate,
          ],
          home: LibraryScreen(settings: settings, sounds: sounds),
        ),
      ),
    );
    await tester.pumpAndSettle();
    await tester.tap(find.byIcon(Icons.workspace_premium));
    await tester.pumpAndSettle();
    await tester.runAsync(() async {
      final ro = key.currentContext!.findRenderObject()! as RenderRepaintBoundary;
      final img = await ro.toImage(pixelRatio: dpr);
      final data = await img.toByteData(format: ui.ImageByteFormat.png);
      File('$outDir/iap_review.png').writeAsBytesSync(data!.buffer.asUint8List());
    });
  });
}
