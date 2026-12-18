# KITT Inference v1 Wire & Discovery Contract

Canonical schema: [schemas/inference.schema.json](../schemas/inference.schema.json).

> **Status note**: This specification captures the v1 client wire contract implemented in `kitt-agent-cli` and aligned with `rfdetoni/kitt-inference` (`v0.1.0`) while incremental session endpoints are under active development.

## Endpoints

| Method & Path | Auth | Request / Response |
|---|---|---|
| `GET /health` | Optional | `200` liveness probe |
| `GET /props` | Bearer | `InferenceProps` (`provider="kitt-inference"`, `api_version=1`, `server_id`, `boot_id`, `session_protocols`, `capabilities`, optional `session_limits`) |
| `GET /v1/models` | Bearer | `InferenceModelsResponse` (`{data: [InferenceModelDescriptor]}`) |
| `GET /v1/status` | Bearer | `InferenceStatus` (`state` or `status`, queue/capacity/throughput telemetry) |
| `POST /v1/sessions` | Bearer | `InferenceCreateSessionRequest` -> `201` `InferenceCreateSessionResponse` (`revision=0`) |
| `POST /v1/sessions/{id}/generate` | Bearer | `InferenceGenerateRequest` -> SSE stream or JSON `InferenceGenerateResponse` |
| `POST /v1/sessions/{id}/cancel` | Bearer | `InferenceCancelRequest` -> `202` pending or `200` `InferenceCancelResponse` |
| `DELETE /v1/sessions/{id}` | Bearer | `200`/`204` owner close (`403` non-owner, `410` expired) |
| `POST /v1/chat/completions` | Bearer | Fallback when server advertises `full_chat` (in `session_protocols` or `capabilities`) without `incremental_v1` |

## Wire Compatibility Notes (`kitt-inference` v0.1.0)

- `capabilities` in `/props` and `/v1/models` may be either a boolean-valued capability object (`{"tools": true, ...}`) or an array of enabled flag strings (e.g. `["sse", "full_chat"]`).
- `session_limits` in `/props` is optional; omitted means client defaults apply.
- `session_protocols` may be empty (`[]`) when only `/v1/chat/completions` is exposed; clients fall back to `full_chat` if `"full_chat"` is advertised in `capabilities`. `kitt-session/1` is accepted as an alias for `incremental_v1` pending server session wiring.
- `/v1/status` accepts `state` (emitted by `kitt-inference`) or `status`, including `"idle_unloaded"` when no model is resident.
- Additive llama-server / OpenAI fields (`role`, `model_alias`, `total_slots`, `default_generation_settings`, `n_ctx_train`, `build_info`, `object`, `created`, `owned_by`, `meta`, `error.type`, `error.param`) are permitted on `/props`, `/v1/models`, `/v1/status`, and error payloads.

## Auth & TLS Boundary

- LAN origins require HTTPS (`https://<host>:<port>`); plain HTTP is permitted only on explicit loopback IPs (`127.0.0.1` / `[::1]`).
- Redirects, userinfo, query strings, fragments, and non-root/non-`/v1` base paths are rejected.
- Bearer tokens are scoped to canonical origin and never sent to unverified/wrong-CA/wrong-SAN endpoints.
- Session ownership is bound to the creating principal; `DELETE /v1/sessions/{id}` by another principal fails closed with `403`.

## HTTP Status Codes & Error Codes

Errors return `InferenceErrorResponse` (`{"error": {"message": ..., "code"?: ..., "type"?: ...}}`):

- `401` / `403`: `unauthorized` / `forbidden` (or OpenAI `invalid_api_key`; fail-closed, no credential fallback).
- `404`: `model_not_found`.
- `409`: `in_flight` (concurrent generation on same session/request), `revision_conflict` (`base_revision` mismatch), `model_changed` (`boot_id` or loaded model changed), or `conflict`.
- `410`: `session_expired` (invalidate client cursor and re-create session).
- `413` (or `400`/`422` context overflow): `context_overflow`.
- `429` / `503`: `rate_limited` / `unavailable` (honors `Retry-After` header).

## SSE Framing, Idempotency & Cancel Commit-Win

- Streaming `POST /v1/sessions/{id}/generate` emits OpenAI-style `data: {...}` delta chunks followed by a terminal JSON frame carrying `committed: true` and updated `revision`, terminated by `data: [DONE]`.
- Clients buffer incremental deltas and commit the local session cursor only after observing both `committed: true` and `data: [DONE]`.
- On transport drop before terminal commit, the client performs at most one idempotent replay reusing the same `request_id` and `base_revision`.
- `POST /v1/sessions/{id}/cancel` returns `202` if cancellation preempted commit, or `200` with `committed: true` and `revision` if generation had already committed (commit-win).

## mDNS DNS-SD Advertisement

- Service type: `_kitt-inference._tcp.local.`
- Required TXT keys (`InferenceMdnsTxt`): `v=1`, `id=<uuid>`, `tls=1`. Optional: `boot_id=<uuid>`.
- Discovery clients reject `tls!=1`, unsupported `v`, invalid `id`, IPv4 link-local `169.254.0.0/16`, cloud metadata IPs (`169.254.169.254`, `fd00:ec2::254`, `100.100.100.200`), and loopback addresses unless explicitly allowed.
