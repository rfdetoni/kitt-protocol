"""KITT Inference v1 wire and mDNS discovery contracts."""
from __future__ import annotations

import math
import uuid
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

INFERENCE_PROVIDER_ID = "kitt-inference"
INFERENCE_API_VERSION = 1
INFERENCE_MDNS_SERVICE_TYPE = "_kitt-inference._tcp.local."
INFERENCE_SESSION_PROTOCOL_INCREMENTAL = "incremental_v1"
INFERENCE_SESSION_PROTOCOL_FULL_CHAT = "full_chat"


def _require_nonempty_str(value: Any, label: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string")


def _require_uuid(value: Any, label: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a valid UUID")
    try:
        uuid.UUID(value.strip())
    except ValueError as exc:
        raise ValueError(f"{label} must be a valid UUID") from exc


def _require_nonneg_int(value: Any, label: str) -> None:
    if type(value) is not int or value < 0:
        raise ValueError(f"{label} must be a non-negative integer")


def _require_pos_int(value: Any, label: str) -> None:
    if type(value) is not int or value < 1:
        raise ValueError(f"{label} must be a positive integer")


def _require_nonneg_float(value: Any, label: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite non-negative number")
    if not math.isfinite(float(value)) or float(value) < 0.0:
        raise ValueError(f"{label} must be a finite non-negative number")


def _valid_capabilities(value: Any) -> bool:
    if isinstance(value, dict):
        return True
    return isinstance(value, list) and all(isinstance(item, str) and bool(item.strip()) for item in value)


class InferenceSessionProtocol(StrEnum):
    INCREMENTAL_V1 = "incremental_v1"
    FULL_CHAT = "full_chat"


class InferenceServerStatus(StrEnum):
    READY = "ready"
    BUSY = "busy"
    DRAINING = "draining"
    LOADING = "loading"
    IDLE_UNLOADED = "idle_unloaded"
    UNAVAILABLE = "unavailable"


class InferenceErrorCode(StrEnum):
    IN_FLIGHT = "in_flight"
    MODEL_CHANGED = "model_changed"
    SESSION_EXPIRED = "session_expired"
    REVISION_CONFLICT = "revision_conflict"
    CONFLICT = "conflict"
    CONTEXT_OVERFLOW = "context_overflow"
    UNAUTHORIZED = "unauthorized"
    FORBIDDEN = "forbidden"
    RATE_LIMITED = "rate_limited"
    MODEL_NOT_FOUND = "model_not_found"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True)
class InferenceSessionLimits:
    max_body_bytes: int | None = None
    max_messages: int | None = None
    max_output_tokens: int | None = None
    ttl_seconds: int | None = None
    max_replay_bytes: int | None = None


@dataclass(frozen=True)
class InferenceProps:
    provider: str
    api_version: int
    server_id: str
    boot_id: str
    session_protocols: list[str]
    capabilities: dict[str, Any] | list[str]
    session_limits: InferenceSessionLimits | None = None
    loaded_model: str | None = None
    model_fingerprint: str | None = None
    context_window: int | None = None

    def validate(self) -> None:
        if self.provider != INFERENCE_PROVIDER_ID:
            raise ValueError("provider must be 'kitt-inference'")
        if type(self.api_version) is not int or self.api_version != INFERENCE_API_VERSION:
            raise ValueError("api_version must be integer 1")
        _require_uuid(self.server_id, "server_id")
        _require_uuid(self.boot_id, "boot_id")
        if not isinstance(self.session_protocols, list) or not all(
            isinstance(p, str) and p.strip() for p in self.session_protocols
        ):
            raise ValueError("session_protocols must be a list of non-empty strings")
        if not _valid_capabilities(self.capabilities):
            raise ValueError("capabilities must be an object or a list of non-empty strings")
        if self.session_limits is not None and not isinstance(self.session_limits, InferenceSessionLimits):
            raise ValueError("session_limits must be an InferenceSessionLimits")
        if self.context_window is not None:
            _require_pos_int(self.context_window, "context_window")


@dataclass(frozen=True)
class InferenceModelDescriptor:
    id: str
    loaded: bool | None = None
    context_window: int | None = None
    model_fingerprint: str | None = None
    capabilities: dict[str, Any] | list[str] | None = None


@dataclass(frozen=True)
class InferenceModelsResponse:
    data: list[InferenceModelDescriptor]


@dataclass(frozen=True)
class InferenceStatus:
    status: str | None = None
    state: str | None = None
    server_id: str | None = None
    boot_id: str | None = None
    active: int | None = None
    capacity: int | None = None
    queued: int | None = None
    estimated_wait_ms: float | None = None
    prefill_tps: float | None = None
    decode_tps: float | None = None
    sample_age_ms: float | None = None

    def validate(self) -> None:
        raw = self.state if self.state is not None else self.status
        _require_nonempty_str(raw, "state/status")
        if self.server_id is not None:
            _require_uuid(self.server_id, "server_id")
        if self.boot_id is not None:
            _require_uuid(self.boot_id, "boot_id")
        if self.active is not None:
            _require_nonneg_int(self.active, "active")
        if self.capacity is not None:
            _require_pos_int(self.capacity, "capacity")
        if self.queued is not None:
            _require_nonneg_int(self.queued, "queued")
        for label, value in (
            ("estimated_wait_ms", self.estimated_wait_ms),
            ("prefill_tps", self.prefill_tps),
            ("decode_tps", self.decode_tps),
            ("sample_age_ms", self.sample_age_ms),
        ):
            if value is not None:
                _require_nonneg_float(value, label)


@dataclass(frozen=True)
class InferenceCreateSessionRequest:
    model: str
    request_id: str


@dataclass(frozen=True)
class InferenceCreateSessionResponse:
    session_id: str
    revision: int
    model_fingerprint: str | None = None
    context_window: int | None = None
    ttl_seconds: int | None = None


@dataclass(frozen=True)
class InferenceGenerateRequest:
    base_revision: int
    request_id: str
    append: list[dict[str, Any]]
    generation: dict[str, Any]

    def validate(self) -> None:
        _require_nonneg_int(self.base_revision, "base_revision")
        _require_nonempty_str(self.request_id, "request_id")
        if not isinstance(self.append, list) or not all(isinstance(m, dict) for m in self.append):
            raise ValueError("append must be a list of message objects")
        if not isinstance(self.generation, dict):
            raise ValueError("generation must be an object")


@dataclass(frozen=True)
class InferenceGenerateResponse:
    session_id: str
    request_id: str
    revision: int
    committed: bool
    choices: list[dict[str, Any]]
    usage: dict[str, Any] | None = None
    timings: dict[str, Any] | None = None

    def validate(self) -> None:
        _require_nonempty_str(self.session_id, "session_id")
        _require_nonempty_str(self.request_id, "request_id")
        _require_nonneg_int(self.revision, "revision")
        if type(self.committed) is not bool:
            raise ValueError("committed must be a boolean")
        if not isinstance(self.choices, list) or not all(isinstance(c, dict) for c in self.choices):
            raise ValueError("choices must be a list of objects")


@dataclass(frozen=True)
class InferenceCancelRequest:
    request_id: str


@dataclass(frozen=True)
class InferenceCancelResponse:
    committed: bool
    session_id: str | None = None
    request_id: str | None = None
    revision: int | None = None
    status: str | None = None


@dataclass(frozen=True)
class InferenceErrorDetail:
    message: str
    code: str | None = None


@dataclass(frozen=True)
class InferenceErrorResponse:
    error: InferenceErrorDetail


@dataclass(frozen=True)
class InferenceMdnsTxt:
    v: str
    id: str
    tls: str
    boot_id: str | None = None

    def validate(self) -> None:
        if self.v != "1":
            raise ValueError("TXT v must be '1'")
        _require_uuid(self.id, "id")
        if self.tls != "1":
            raise ValueError("TXT tls must be '1'")
        if self.boot_id is not None:
            _require_uuid(self.boot_id, "boot_id")
