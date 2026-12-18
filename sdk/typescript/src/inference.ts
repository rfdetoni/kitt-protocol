/** KITT Inference v1 wire and mDNS discovery contracts. */

export const INFERENCE_PROVIDER_ID = "kitt-inference" as const;
export const INFERENCE_API_VERSION = 1 as const;
export const INFERENCE_MDNS_SERVICE_TYPE = "_kitt-inference._tcp.local." as const;
export const INFERENCE_SESSION_PROTOCOL_INCREMENTAL = "incremental_v1" as const;
export const INFERENCE_SESSION_PROTOCOL_FULL_CHAT = "full_chat" as const;

export type InferenceSessionProtocol = "incremental_v1" | "full_chat";
export type InferenceServerStatus =
  | "ready"
  | "busy"
  | "draining"
  | "loading"
  | "idle_unloaded"
  | "unavailable";
export type InferenceErrorCode =
  | "in_flight"
  | "model_changed"
  | "session_expired"
  | "revision_conflict"
  | "conflict"
  | "context_overflow"
  | "unauthorized"
  | "forbidden"
  | "rate_limited"
  | "model_not_found"
  | "unavailable";

export interface InferenceSessionLimits {
  max_body_bytes?: number | null;
  max_messages?: number | null;
  max_output_tokens?: number | null;
  ttl_seconds?: number | null;
  max_replay_bytes?: number | null;
}

export interface InferenceProps {
  provider: string;
  api_version: number;
  server_id: string;
  boot_id: string;
  session_protocols: string[];
  capabilities: Record<string, unknown> | string[];
  session_limits?: InferenceSessionLimits | null;
  loaded_model?: string | null;
  model_fingerprint?: string | null;
  context_window?: number | null;
}

export interface InferenceModelDescriptor {
  id: string;
  loaded?: boolean | null;
  context_window?: number | null;
  model_fingerprint?: string | null;
  capabilities?: Record<string, unknown> | string[] | null;
}

export interface InferenceModelsResponse {
  data: InferenceModelDescriptor[];
}

export interface InferenceStatus {
  status?: string | null;
  state?: string | null;
  server_id?: string | null;
  boot_id?: string | null;
  active?: number | null;
  capacity?: number | null;
  queued?: number | null;
  estimated_wait_ms?: number | null;
  prefill_tps?: number | null;
  decode_tps?: number | null;
  sample_age_ms?: number | null;
}

export interface InferenceCreateSessionRequest {
  model: string;
  request_id: string;
}

export interface InferenceCreateSessionResponse {
  session_id: string;
  revision: number;
  model_fingerprint?: string | null;
  context_window?: number | null;
  ttl_seconds?: number | null;
}

export interface InferenceGenerateRequest {
  base_revision: number;
  request_id: string;
  append: Record<string, unknown>[];
  generation: Record<string, unknown>;
}

export interface InferenceGenerateResponse {
  session_id: string;
  request_id: string;
  revision: number;
  committed: boolean;
  choices: Record<string, unknown>[];
  usage?: Record<string, unknown> | null;
  timings?: Record<string, unknown> | null;
}

export interface InferenceCancelRequest {
  request_id: string;
}

export interface InferenceCancelResponse {
  committed: boolean;
  session_id?: string | null;
  request_id?: string | null;
  revision?: number | null;
  status?: string | null;
}

export interface InferenceErrorDetail {
  code?: string | null;
  message: string;
}

export interface InferenceErrorResponse {
  error: InferenceErrorDetail;
}

export interface InferenceMdnsTxt {
  v: string;
  id: string;
  tls: string;
  boot_id?: string | null;
}
