"""
DeepQShield - Model Selection & Missing Checkpoint Tests
Verifies that:
1. Default / 'auto' selection picks a genuinely registered & available model.
2. Missing checkpoints never silently fall back for explicit requests or fake inference.
3. DeepQShield ('deepqshield-tuned-v2') remains selectable and preferred when installed.
4. Zero usable models returns a clear 503 error on both /investigate and /auto-investigate.
"""

import io
import os
import sys
import time
from typing import Any, Dict

import pytest
from fastapi.testclient import TestClient
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.app.main import app
from backend.app.models.base import BaseForensicDetector
from backend.app.models.registry import ModelRegistry, NoUsableModelError, model_registry


class _StubDetector(BaseForensicDetector):
    """Lightweight deterministic detector stub for registry/router isolation tests."""

    def __init__(self, model_id: str, name: str):
        super().__init__(model_id=model_id, name=name, checkpoint_path=f"/tmp/{model_id}.pth")

    def load(self, device: str = "cpu") -> bool:
        self.device = device
        self.is_loaded = True
        return True

    def predict(self, image: Image.Image) -> Dict[str, Any]:
        if not self.is_loaded:
            self.load()
        return {
            "model_id": self.model_id,
            "model_name": self.name,
            "prediction": "Real",
            "confidence": 0.91,
            "probabilities": {"real": 0.91, "ai_generated": 0.09},
            "latency_ms": 1.2,
            "device": self.device,
            "checkpoint_sha384": "stub-sha384",
            "preprocessing": "Stub",
        }


def _build_isolated_registry(available_ids, unavailable_ids=()):
    """Creates a ModelRegistry populated without reading disk checkpoints."""
    reg = ModelRegistry.__new__(ModelRegistry)
    reg.device = "cpu"
    reg._detectors = {}
    reg._metadata = {}

    for mid in available_ids:
        reg._detectors[mid] = _StubDetector(mid, f"Stub {mid}")
        reg._metadata[mid] = {
            "model_id": mid,
            "name": f"Stub {mid}",
            "checkpoint_path": f"/tmp/{mid}.pth",
            "checkpoint_sha384": "stub-sha384",
            "architecture_type": "StubCNN",
            "required_preprocessing": "Standard",
            "label_mapping": {"real": 0, "fake": 1},
            "device_compatibility": "CPU",
            "is_available": True,
            "is_loaded": False,
            "validation_f1": 0.95,
            "validation_accuracy": 0.95,
        }

    for mid in unavailable_ids:
        reg._detectors[mid] = _StubDetector(mid, f"Unavailable {mid}")
        reg._metadata[mid] = {
            "model_id": mid,
            "name": f"Unavailable {mid}",
            "checkpoint_path": f"/tmp/missing_{mid}.pth",
            "checkpoint_sha384": "",
            "architecture_type": "StubCNN",
            "required_preprocessing": "Standard",
            "label_mapping": {"real": 0, "fake": 1},
            "device_compatibility": "CPU",
            "is_available": False,
            "status": "not_installed",
            "is_loaded": False,
            "validation_f1": 0.65,
            "validation_accuracy": 0.63,
        }

    return reg


def _make_png_bytes() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (64, 64), color=(120, 140, 160)).save(buf, format="PNG")
    return buf.getvalue()


def test_default_selection_falls_back_to_available_registered_model_when_deepqshield_missing():
    reg = _build_isolated_registry(
        available_ids=["resnet50-tuned"],
        unavailable_ids=["pennylane-quantum-seed-123"],
    )

    assert reg.resolve_target_model_id(None) == "resnet50-tuned"
    assert reg.resolve_target_model_id("") == "resnet50-tuned"
    assert reg.resolve_target_model_id("auto") == "resnet50-tuned"
    assert reg.resolve_target_model_id("resnet50") == "resnet50-tuned"


def test_explicit_missing_or_unavailable_model_raises_clear_error_without_silent_fallback():
    reg = _build_isolated_registry(
        available_ids=["resnet50-tuned"],
        unavailable_ids=["pennylane-quantum-seed-123"],
    )

    with pytest.raises(ValueError, match="not registered"):
        reg.resolve_target_model_id("deepqshield-tuned-v2")

    with pytest.raises(ValueError, match="unavailable"):
        reg.resolve_target_model_id("pennylane-quantum-seed-123")

    with pytest.raises(ValueError, match="unavailable"):
        reg.get_detector("pennylane-quantum-seed-123")


def test_no_usable_models_raises_no_usable_model_error():
    reg = _build_isolated_registry(
        available_ids=[],
        unavailable_ids=["pennylane-quantum-seed-123", "classical-matched-seed-123"],
    )

    assert reg.get_default_model_id() is None
    with pytest.raises(NoUsableModelError, match="No usable AI detection models"):
        reg.resolve_target_model_id("auto")
    with pytest.raises(NoUsableModelError, match="No usable AI detection models"):
        reg.resolve_target_model_id(None)


def test_deepqshield_preferred_when_installed_and_valid_selection_preserved():
    reg = _build_isolated_registry(
        available_ids=["resnet50-tuned", "deepqshield-tuned-v2"],
    )

    assert reg.resolve_target_model_id("auto") == "deepqshield-tuned-v2"
    assert reg.resolve_target_model_id(None) == "deepqshield-tuned-v2"
    assert reg.resolve_target_model_id("deepqshield") == "deepqshield-tuned-v2"
    assert reg.resolve_target_model_id("resnet50-tuned") == "resnet50-tuned"


def test_api_investigate_with_missing_deepqshield_and_no_models(monkeypatch):
    client = TestClient(app)
    png_bytes = _make_png_bytes()

    # 1. Missing DeepQShield, but resnet50-tuned is installed -> auto/default succeeds with resnet50-tuned
    partial_reg = _build_isolated_registry(
        available_ids=["resnet50-tuned"],
        unavailable_ids=["pennylane-quantum-seed-123"],
    )
    monkeypatch.setattr("backend.app.routers.analysis_router.model_registry", partial_reg)
    monkeypatch.setattr("backend.app.pipeline.pipeline.model_registry", partial_reg)
    monkeypatch.setattr("backend.app.pipeline.multi_model_pipeline.model_registry", partial_reg)

    # Explicit request for missing deepqshield-tuned-v2 must fail with 400 (no silent fallback)
    bad_res = client.post(
        "/api/v1/analysis/investigate",
        files={"file": ("probe.png", png_bytes, "image/png")},
        data={"selected_model_id": "deepqshield-tuned-v2"},
    )
    assert bad_res.status_code == 400
    assert "not registered" in bad_res.json()["detail"]

    # Default / omitted selected_model_id picks available resnet50-tuned and completes
    ok_res = client.post(
        "/api/v1/analysis/investigate",
        files={"file": ("probe.png", png_bytes, "image/png")},
        data={"security_mode": "hybrid", "signature_algorithm": "HYBRID_ECDSA_ML_DSA"},
    )
    assert ok_res.status_code == 200
    inv_id = ok_res.json()["investigation_id"]

    for _ in range(20):
        prog = client.get(f"/api/v1/analysis/{inv_id}/progress").json()
        if prog["stage"] in ("COMPLETED", "FAILED"):
            break
        time.sleep(0.1)

    rec = client.get(f"/api/v1/analysis/{inv_id}").json()
    assert rec["status"] == "completed"
    assert rec["selected_model_id"] == "resnet50-tuned"

    # 2. Zero usable models -> both /investigate and /auto-investigate fail clearly with 503
    empty_reg = _build_isolated_registry(
        available_ids=[],
        unavailable_ids=["pennylane-quantum-seed-123", "classical-matched-seed-123"],
    )
    monkeypatch.setattr("backend.app.routers.analysis_router.model_registry", empty_reg)
    monkeypatch.setattr("backend.app.pipeline.pipeline.model_registry", empty_reg)
    monkeypatch.setattr("backend.app.pipeline.multi_model_pipeline.model_registry", empty_reg)

    no_model_res = client.post(
        "/api/v1/analysis/investigate",
        files={"file": ("probe.png", png_bytes, "image/png")},
        data={"selected_model_id": "auto"},
    )
    assert no_model_res.status_code == 503
    assert "No usable AI detection models" in no_model_res.json()["detail"]

    no_auto_res = client.post(
        "/api/v1/analysis/auto",
        files={"file": ("probe.png", png_bytes, "image/png")},
    )
    assert no_auto_res.status_code == 503
    assert "No usable AI detection models" in no_auto_res.json()["detail"]


def test_real_registry_allows_deepqshield_when_installed():
    if not model_registry.is_model_available("deepqshield-tuned-v2"):
        pytest.skip("deepqshield-tuned-v2 checkpoint not present on disk")
    assert model_registry.resolve_target_model_id("auto") == "deepqshield-tuned-v2"
    assert model_registry.resolve_target_model_id("deepqshield-tuned-v2") == "deepqshield-tuned-v2"
