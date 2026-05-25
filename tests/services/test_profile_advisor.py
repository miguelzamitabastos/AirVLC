"""Tests del asesor de perfil: el ICA mostrado no debe subir de escalón."""

from src.ml.risk_classifier_v2 import RiskClassifierV2
from src.services.profile_advisor import build_recommendation


def _risk_payload_bueno():
    return RiskClassifierV2().classify_multi(
        pm25=11.0, no2=21.0, o3=52.0, station="Francia"
    )


def test_sensitive_profile_keeps_ica_bueno():
    rec = build_recommendation(
        _risk_payload_bueno(),
        profile={"age": "adulto", "condition": "asma", "sensitivity": "alta"},
        activity="pasear",
    )
    assert rec["level_ica"] == "bueno"
    assert rec["level_adjusted"] == "bueno"
    assert rec["is_sensitive_profile"] is True
    assert "ICA es bueno" in rec["recommendation_text"]
    assert "está en moderado" not in rec["recommendation_text"]


def test_standard_profile_bueno():
    rec = build_recommendation(_risk_payload_bueno(), profile={"condition": "sano"})
    assert rec["level_ica"] == "bueno"
    assert "buena en los 3 contaminantes" in rec["recommendation_text"]
