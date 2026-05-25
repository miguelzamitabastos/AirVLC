import 'package:flutter/material.dart';

import 'app.dart';
import 'core/api/airvlc_api_client.dart';
import 'core/constants/api_constants.dart';
import 'core/notifications/local_notifications.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  // Init perezoso de notificaciones — no bloquea el arranque si falla.
  unawaited(LocalNotifications.instance.init());
  if (ApiConstants.refreshDatasetOnStartup) {
    // Actualiza CSV en el host donde corre Flask (no en el móvil).
    unawaited(AirVLCApiClient().refreshDatasetFromMongo(fireAndForget: true));
  }
  runApp(const AirVLCApp());
}

void unawaited(Future<void> future) {
  // Helper local para evitar `unawaited_futures`. No usamos `dart:async` aquí.
  future.catchError((_) {});
}
