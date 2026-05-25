import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';

import '../../core/api/models/pollutant_reading.dart';
import '../../core/api/models/prediction.dart';
import '../../core/api/models/risk_level.dart';
import '../../core/api/models/risk_response.dart';
import '../../core/constants/stations.dart';
import '../../core/notifications/local_notifications.dart';
import '../../core/storage/subscriptions_storage.dart';

/// Evalúa si una regla se cumple con la respuesta de `/api/v2/risk`.
bool subscriptionRuleMatches(AlertRule r, RiskResponse resp) {
  if (r.pollutant == 'worst') {
    if (r.triggerType == 'level_at_least') {
      final cur = RiskLevelX.fromString(resp.worst.level);
      final wanted = RiskLevelX.fromString(r.minLevel);
      return cur.severity >= wanted.severity;
    }
    return resp.worst.value >= (r.minValue ?? double.infinity);
  }
  final reading = resp.pollutants[r.pollutant];
  if (reading == null) return false;
  if (r.triggerType == 'level_at_least') {
    final wanted = RiskLevelX.fromString(r.minLevel);
    return reading.level.severity >= wanted.severity;
  }
  return reading.value >= (r.minValue ?? double.infinity);
}

/// Texto del cuerpo de una alerta real (misma lógica que la pantalla de suscripciones).
String subscriptionAlertBody(AlertRule r, RiskResponse resp) {
  if (r.pollutant == 'worst') {
    return '${resp.station}: ${resp.worst.pollutant.toUpperCase()} '
        '${resp.worst.value.toStringAsFixed(0)} µg/m³ — ${resp.worst.level.toUpperCase()}';
  }
  final reading = resp.pollutants[r.pollutant]!;
  return '${resp.station}: ${reading.prettyName} '
      '${reading.value.toStringAsFixed(0)} µg/m³ — ${reading.level.displayName.toUpperCase()}';
}

/// Simulacro de alertas para pruebas sin depender de mala calidad del aire real.
///
/// **Modo recomendado** — inyecta contaminación alta solo al comprobar reglas
/// (mismo camino que el polling de «Mis alertas»). La UI sigue mostrando datos reales.
///
/// ```bash
/// flutter run --profile \
///   --dart-define=AIRVLC_BASE_URL=http://127.0.0.1:5001 \
///   --dart-define=AIRVLC_ALERT_SIM_STATION=Francia \
///   --android-skip-build-dependency-validation
/// ```
///
/// [injectedStationName] debe coincidir con una estación a la que tengas una regla activa.
///
/// **Modo alternativo** — notificación directa tras N segundos (sin pasar por el polling):
/// `--dart-define=AIRVLC_ALERT_SIM_DELAY_SEC=15`
class SubscriptionAlertSimulation {
  SubscriptionAlertSimulation._();

  static const _stationRaw =
      String.fromEnvironment('AIRVLC_ALERT_SIM_STATION', defaultValue: '');

  static const _delaySecRaw =
      String.fromEnvironment('AIRVLC_ALERT_SIM_DELAY_SEC', defaultValue: '');

  static const _simPayloadPrefix = 'airvlc_sim_rule:';

  /// Estación con datos ficticios altos para disparar reglas (null = desactivado).
  static String? get injectedStationName {
    final raw = _stationRaw.trim();
    if (raw.isEmpty) return null;
    return V2Stations.resolve(raw);
  }

  static bool get isStationInjectEnabled => injectedStationName != null;

  /// ¿Aplicar inyección a esta regla? (misma estación que el define y regla activa).
  static bool shouldInjectForRule(AlertRule rule) {
    if (!isStationInjectEnabled || !rule.enabled) return false;
    return rule.station == injectedStationName;
  }

  static int _simNotificationId(String ruleId) =>
      ruleId.hashCode ^ 0x53494d41;

  static PollutantReading _reading(
    String key,
    RiskLevel level,
    double value,
  ) {
    return PollutantReading(
      pollutant: key,
      value: value,
      unit: 'µg/m³',
      level: level,
      colorHex: '',
      emoji: '',
      description: '',
      recommendation: '',
    );
  }

  /// Respuesta ficticia que cumple la regla [r] (contaminante alto según su umbral).
  static RiskResponse fakeRiskMatchingRule(AlertRule r) {
    final wantedLevel = RiskLevelX.fromString(r.minLevel ?? 'malo');
    final levelAtLeast = r.triggerType == 'level_at_least';
    final minVal = r.minValue;

    RiskLevel levelForTrigger() {
      if (!levelAtLeast) return RiskLevel.bueno;
      return RiskLevel.values.firstWhere(
        (l) => l.severity >= wantedLevel.severity,
        orElse: () => RiskLevel.peligroso,
      );
    }

    double valueForTrigger() {
      if (levelAtLeast) return 999;
      final m = minVal ?? 1;
      return m + 25;
    }

    final triggerLevel = levelForTrigger();
    final triggerValue = valueForTrigger();

    final pollutants = <String, PollutantReading>{
      'pm25': _reading('pm25', RiskLevel.bueno, 8),
      'no2': _reading('no2', RiskLevel.bueno, 15),
      'o3': _reading('o3', RiskLevel.bueno, 25),
    };

    WorstPollutant worst;
    if (r.pollutant == 'worst') {
      if (levelAtLeast) {
        worst = WorstPollutant(
          pollutant: 'pm25',
          value: 120,
          unit: 'µg/m³',
          level: triggerLevel.raw,
          colorHex: '',
          emoji: '',
        );
      } else {
        worst = WorstPollutant(
          pollutant: 'pm25',
          value: triggerValue,
          unit: 'µg/m³',
          level: RiskLevel.peligroso.raw,
          colorHex: '',
          emoji: '',
        );
      }
    } else {
      final key = r.pollutant;
      final lvl = levelAtLeast ? triggerLevel : RiskLevel.peligroso;
      final val = levelAtLeast ? 120.0 : triggerValue;
      pollutants[key] = _reading(key, lvl, val);
      worst = WorstPollutant(
        pollutant: key,
        value: val,
        unit: 'µg/m³',
        level: lvl.raw,
        colorHex: '',
        emoji: '',
      );
    }

    return RiskResponse(
      station: r.station,
      predictions: const Prediction(pm25: 0, no2: 0, o3: 0),
      pollutants: pollutants,
      worst: worst,
      replyText: '',
      timestamp: DateTime.now(),
    );
  }

  /// Notificación por simulacro directo (modo DELAY_SEC).
  static Future<void> showForRule(AlertRule rule) async {
    await LocalNotifications.instance.init();
    final fake = fakeRiskMatchingRule(rule);
    final base = subscriptionAlertBody(rule, fake);
    final body = '$base\n[Simulacro — no son datos reales]';
    await _log(
      'Simulacro directo: notificación para "${rule.station}" (${rule.id}).',
    );
    await LocalNotifications.instance.show(
      id: _simNotificationId(rule.id),
      title: 'AirVLC — Alerta de calidad',
      body: body,
      payload: '$_simPayloadPrefix${rule.id}',
    );
  }

  static Future<AlertRule?> _firstEnabledRuleForStation(String? station) async {
    final storage = SubscriptionsStorage();
    final all = await storage.loadAll();
    for (final r in all) {
      if (!r.enabled) continue;
      if (station == null || r.station == station) return r;
    }
    return null;
  }

  static void scheduleFromEnvironmentIfEnabled() {
    if (_delaySecRaw.trim().isEmpty) return;
    final sec = int.tryParse(_delaySecRaw.trim());
    if (sec == null || sec < 0) {
      _logSync(
        'AIRVLC_ALERT_SIM_DELAY_SEC="$_delaySecRaw" no es un entero >= 0; omitido.',
      );
      return;
    }

    WidgetsBinding.instance.addPostFrameCallback((_) {
      unawaited(_runDelayedNotification(Duration(seconds: sec)));
    });
  }

  static Future<void> _runDelayedNotification(Duration delay) async {
    await Future<void>.delayed(delay);
    final station = injectedStationName;
    final rule = await _firstEnabledRuleForStation(station);
    if (rule == null) {
      await _log(
        station == null
            ? 'Simulacro: no hay reglas habilitadas.'
            : 'Simulacro: no hay regla activa para estación "$station".',
      );
      return;
    }
    try {
      await showForRule(rule);
    } catch (e, st) {
      await _log('Simulacro directo falló: $e\n$st');
    }
  }

  static void logInjectEnabledIfAny() {
    if (!isStationInjectEnabled) return;
    _logSync(
      'AIRVLC_ALERT_SIM_STATION=$injectedStationName: '
      'el polling de alertas usará datos altos ficticios solo para notificar; '
      'las tarjetas siguen con datos reales de la API.',
    );
  }

  static Future<void> _log(String message) async {
    if (kReleaseMode) return;
    debugPrint(message);
  }

  static void _logSync(String message) {
    if (kReleaseMode) return;
    debugPrint(message);
  }
}
