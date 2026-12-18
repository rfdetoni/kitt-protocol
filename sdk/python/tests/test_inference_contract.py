from __future__ import annotations

import json
import unittest
from pathlib import Path

from kitt_protocol import (
    INFERENCE_API_VERSION,
    INFERENCE_MDNS_SERVICE_TYPE,
    INFERENCE_PROVIDER_ID,
    InferenceErrorCode,
    InferenceErrorDetail,
    InferenceGenerateRequest,
    InferenceGenerateResponse,
    InferenceMdnsTxt,
    InferenceProps,
    InferenceServerStatus,
    InferenceSessionLimits,
    InferenceStatus,
)

ROOT = Path(__file__).resolve().parents[3]
UUID_A = "11111111-1111-4111-8111-111111111111"
UUID_B = "22222222-2222-4222-8222-222222222222"


class InferenceContractTests(unittest.TestCase):
    def test_valid_contracts_and_constants(self) -> None:
        self.assertEqual(INFERENCE_PROVIDER_ID, "kitt-inference")
        self.assertEqual(INFERENCE_API_VERSION, 1)
        self.assertEqual(INFERENCE_MDNS_SERVICE_TYPE, "_kitt-inference._tcp.local.")

        props = InferenceProps(
            provider=INFERENCE_PROVIDER_ID,
            api_version=INFERENCE_API_VERSION,
            server_id=UUID_A,
            boot_id=UUID_B,
            session_protocols=["incremental_v1", "full_chat"],
            capabilities={"tools": True},
            session_limits=InferenceSessionLimits(max_body_bytes=1_048_576, ttl_seconds=300),
            loaded_model="qwen4",
            context_window=65536,
        )
        props.validate()

        req = InferenceGenerateRequest(
            base_revision=0,
            request_id="gen-1",
            append=[{"role": "user", "content": "hi"}],
            generation={"max_tokens": 128},
        )
        req.validate()

        resp = InferenceGenerateResponse(
            session_id="sess-1",
            request_id="gen-1",
            revision=1,
            committed=True,
            choices=[{"index": 0, "message": {"role": "assistant", "content": "hello"}}],
        )
        resp.validate()

        status = InferenceStatus(
            status="ready",
            server_id=UUID_A,
            boot_id=UUID_B,
            active=0,
            capacity=4,
            queued=0,
            estimated_wait_ms=0.0,
            prefill_tps=1200.5,
            decode_tps=85.2,
            sample_age_ms=15.0,
        )
        status.validate()

        txt = InferenceMdnsTxt(v="1", id=UUID_A, tls="1", boot_id=UUID_B)
        txt.validate()

    def test_invalid_contracts_rejected(self) -> None:
        base_props = dict(
            provider=INFERENCE_PROVIDER_ID,
            api_version=1,
            server_id=UUID_A,
            boot_id=UUID_B,
            session_protocols=["incremental_v1"],
            capabilities={},
            session_limits=InferenceSessionLimits(),
        )
        for overrides in (
            {"provider": "ollama"},
            {"api_version": 2},
            {"api_version": True},
            {"server_id": "not-a-uuid"},
            {"boot_id": "not-a-uuid"},
            {"session_protocols": [""]},
            {"capabilities": 123},
            {"capabilities": [123]},
        ):
            with self.subTest(overrides=overrides):
                with self.assertRaises(ValueError):
                    InferenceProps(**{**base_props, **overrides}).validate()

        with self.assertRaises(ValueError):
            InferenceGenerateRequest(
                base_revision=-1, request_id="gen-1", append=[], generation={}
            ).validate()

        with self.assertRaises(ValueError):
            InferenceGenerateResponse(
                session_id="sess-1",
                request_id="gen-1",
                revision=1,
                committed="yes",  # type: ignore[arg-type]
                choices=[],
            ).validate()

        for bad_txt in (
            InferenceMdnsTxt(v="2", id=UUID_A, tls="1"),
            InferenceMdnsTxt(v="1", id=UUID_A, tls="0"),
            InferenceMdnsTxt(v="1", id="bad", tls="1"),
            InferenceMdnsTxt(v="1", id=UUID_A, tls="1", boot_id="bad"),
        ):
            with self.subTest(bad_txt=bad_txt):
                with self.assertRaises(ValueError):
                    bad_txt.validate()

        for bad_val in (float("nan"), float("inf"), -0.1, True):
            with self.subTest(bad_val=bad_val):
                with self.assertRaises(ValueError):
                    InferenceStatus(status="ready", prefill_tps=bad_val).validate()  # type: ignore[arg-type]

        with self.assertRaises(ValueError):
            InferenceStatus().validate()

    def test_kitt_inference_server_compatibility(self) -> None:
        self.assertEqual(InferenceServerStatus.IDLE_UNLOADED, "idle_unloaded")
        self.assertEqual(InferenceErrorCode.MODEL_NOT_FOUND, "model_not_found")

        props = InferenceProps(
            provider=INFERENCE_PROVIDER_ID,
            api_version=INFERENCE_API_VERSION,
            server_id=UUID_A,
            boot_id=UUID_B,
            session_protocols=[],
            capabilities=["sse", "full_chat"],
            session_limits=None,
        )
        props.validate()

        status = InferenceStatus(state="idle_unloaded")
        status.validate()

        err = InferenceErrorDetail(message="bad key", code=None)
        self.assertEqual(err.message, "bad key")
        self.assertIsNone(err.code)

    def test_schema_defines_all_14_records(self) -> None:
        schema = json.loads((ROOT / "schemas" / "inference.schema.json").read_text(encoding="utf-8"))
        expected = {
            "InferenceSessionLimits",
            "InferenceProps",
            "InferenceModelDescriptor",
            "InferenceModelsResponse",
            "InferenceStatus",
            "InferenceCreateSessionRequest",
            "InferenceCreateSessionResponse",
            "InferenceGenerateRequest",
            "InferenceGenerateResponse",
            "InferenceCancelRequest",
            "InferenceCancelResponse",
            "InferenceErrorDetail",
            "InferenceErrorResponse",
            "InferenceMdnsTxt",
        }
        self.assertTrue(expected.issubset(schema["$defs"].keys()))


if __name__ == "__main__":
    unittest.main()
