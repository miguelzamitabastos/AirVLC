/// Constantes de la API.
///
/// Cambia [baseUrl] según el entorno desde el que pruebas:
/// - **iOS Simulator** y desktop: `http://localhost:5001` o `http://127.0.0.1:5001`
/// - **Android Emulator (Flask en el mismo PC)**:
///   - Opción A: `http://10.0.2.2:5001` (alias al host; en WSL2+emulador en Windows a veces falla).
///   - Opción B (muy habitual en WSL): `http://127.0.0.1:5001` **y** antes
///     `adb reverse tcp:5001 tcp:5001` (reenvía el puerto del emulador al host).
/// - **Móvil físico** (misma WiFi): `http://<IP_LOCAL>:5001` (ej: `192.168.1.42:5001`).
class ApiConstants {
  static const String baseUrl = String.fromEnvironment(
    'AIRVLC_BASE_URL',
    defaultValue: 'http://localhost:5001',
  );

  static const String apiV2 = '$baseUrl/api/v2';

  // Endpoints v2
  static const String predict = '$apiV2/predict';
  static const String risk = '$apiV2/risk';
  static const String chat = '$apiV2/chat';
  static const String profileRecommend = '$apiV2/profile/recommend';
  static const String route = '$apiV2/route';
  static const String health = '$apiV2/health';

  // Sprint 7 — Visualisation endpoints
  static const String map = '$apiV2/map';
  static const String timeseries = '$apiV2/timeseries';
  static const String ranking = '$apiV2/ranking';

  /// Refresco del CSV maestro en el servidor Flask (append desde Mongo + reload).
  /// Solo tiene efecto si la API corre en tu máquina/servidor con acceso a
  /// `data/processed/master_dataset_colab_v2.csv` y MONGO_URI.
  static const String internalAppendReload = '$apiV2/_internal/append_and_reload';

  /// Token compartido con `AIRVLC_INTERNAL_RELOAD_TOKEN` del backend (.env).
  static const String internalReloadToken = String.fromEnvironment(
    'AIRVLC_INTERNAL_RELOAD_TOKEN',
    defaultValue: 'airvlc-reload-secret',
  );

  /// Si true, al abrir la app se pide append+reload al backend (no bloquea la UI).
  static const bool refreshDatasetOnStartup = bool.fromEnvironment(
    'AIRVLC_REFRESH_ON_STARTUP',
    defaultValue: true,
  );

  static const Duration defaultTimeout = Duration(seconds: 12);

  /// `/profile/recommend` y `/risk` cargan el modelo LSTM (1ª petición puede tardar).
  static const Duration recommendTimeout = Duration(seconds: 30);

  /// `/api/v2/map` ejecuta inferencia para las 7 estaciones (suele tardar 15–40 s).
  static const Duration mapTimeout = Duration(seconds: 45);

  static const Duration datasetRefreshTimeout = Duration(seconds: 90);
}
