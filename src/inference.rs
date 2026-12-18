//! KITT Inference v1 wire and mDNS discovery contracts.

use serde::{Deserialize, Serialize};
use serde_json::Value;

pub const INFERENCE_PROVIDER_ID: &str = "kitt-inference";
pub const INFERENCE_API_VERSION: u16 = 1;
pub const INFERENCE_MDNS_SERVICE_TYPE: &str = "_kitt-inference._tcp.local.";
pub const INFERENCE_SESSION_PROTOCOL_INCREMENTAL: &str = "incremental_v1";
pub const INFERENCE_SESSION_PROTOCOL_FULL_CHAT: &str = "full_chat";

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum InferenceSessionProtocol {
    IncrementalV1,
    FullChat,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum InferenceServerStatus {
    Ready,
    Busy,
    Draining,
    Loading,
    IdleUnloaded,
    Unavailable,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum InferenceErrorCode {
    InFlight,
    ModelChanged,
    SessionExpired,
    RevisionConflict,
    Conflict,
    ContextOverflow,
    Unauthorized,
    Forbidden,
    RateLimited,
    ModelNotFound,
    Unavailable,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize, PartialEq, Eq)]
pub struct InferenceSessionLimits {
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub max_body_bytes: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub max_messages: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub max_output_tokens: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub ttl_seconds: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub max_replay_bytes: Option<u64>,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct InferenceProps {
    pub provider: String,
    pub api_version: u16,
    pub server_id: String,
    pub boot_id: String,
    pub session_protocols: Vec<String>,
    pub capabilities: Value,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub session_limits: Option<InferenceSessionLimits>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub loaded_model: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub model_fingerprint: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub context_window: Option<u64>,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct InferenceModelDescriptor {
    pub id: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub loaded: Option<bool>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub context_window: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub model_fingerprint: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub capabilities: Option<Value>,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct InferenceModelsResponse {
    pub data: Vec<InferenceModelDescriptor>,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct InferenceStatus {
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub status: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub state: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub server_id: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub boot_id: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub active: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub capacity: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub queued: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub estimated_wait_ms: Option<f64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub prefill_tps: Option<f64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub decode_tps: Option<f64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub sample_age_ms: Option<f64>,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct InferenceCreateSessionRequest {
    pub model: String,
    pub request_id: String,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct InferenceCreateSessionResponse {
    pub session_id: String,
    pub revision: u64,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub model_fingerprint: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub context_window: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub ttl_seconds: Option<u64>,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct InferenceGenerateRequest {
    pub base_revision: u64,
    pub request_id: String,
    pub append: Vec<Value>,
    pub generation: Value,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct InferenceGenerateResponse {
    pub session_id: String,
    pub request_id: String,
    pub revision: u64,
    pub committed: bool,
    pub choices: Vec<Value>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub usage: Option<Value>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub timings: Option<Value>,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct InferenceCancelRequest {
    pub request_id: String,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct InferenceCancelResponse {
    pub committed: bool,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub session_id: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub request_id: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub revision: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub status: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct InferenceErrorDetail {
    pub message: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub code: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct InferenceErrorResponse {
    pub error: InferenceErrorDetail,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct InferenceMdnsTxt {
    pub v: String,
    pub id: String,
    pub tls: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub boot_id: Option<String>,
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn inference_contracts_roundtrip() {
        let props = InferenceProps {
            provider: INFERENCE_PROVIDER_ID.into(),
            api_version: INFERENCE_API_VERSION,
            server_id: "11111111-1111-4111-8111-111111111111".into(),
            boot_id: "22222222-2222-4222-8222-222222222222".into(),
            session_protocols: vec![
                INFERENCE_SESSION_PROTOCOL_INCREMENTAL.into(),
                INFERENCE_SESSION_PROTOCOL_FULL_CHAT.into(),
            ],
            capabilities: json!({"tools": true, "thinking": true}),
            session_limits: Some(InferenceSessionLimits {
                max_body_bytes: Some(1_048_576),
                max_messages: Some(256),
                max_output_tokens: Some(8192),
                ttl_seconds: Some(300),
                max_replay_bytes: Some(65536),
            }),
            loaded_model: Some("qwen4".into()),
            model_fingerprint: Some("sha256:abc".into()),
            context_window: Some(65536),
        };
        let encoded = serde_json::to_vec(&props).unwrap();
        let decoded: InferenceProps = serde_json::from_slice(&encoded).unwrap();
        assert_eq!(decoded, props);

        let gen_resp = InferenceGenerateResponse {
            session_id: "sess-1".into(),
            request_id: "gen-1".into(),
            revision: 2,
            committed: true,
            choices: vec![json!({"index": 0, "message": {"role": "assistant", "content": "ok"}})],
            usage: Some(json!({"prompt_tokens": 12, "completion_tokens": 1})),
            timings: None,
        };
        let encoded_resp = serde_json::to_vec(&gen_resp).unwrap();
        let decoded_resp: InferenceGenerateResponse =
            serde_json::from_slice(&encoded_resp).unwrap();
        assert_eq!(decoded_resp, gen_resp);
    }

    #[test]
    fn kitt_inference_server_payloads_deserialize() {
        let props_json = json!({
            "provider": "kitt-inference",
            "api_version": 1,
            "server_id": "11111111-1111-4111-8111-111111111111",
            "boot_id": "22222222-2222-4222-8222-222222222222",
            "loaded_model": "qwen4",
            "model_fingerprint": null,
            "context_window": 32768,
            "session_protocols": [],
            "capabilities": ["sse", "full_chat"],
            "role": "model",
            "total_slots": 1
        });
        let props: InferenceProps = serde_json::from_value(props_json).unwrap();
        assert!(props.session_limits.is_none());
        assert_eq!(props.capabilities, json!(["sse", "full_chat"]));

        let status_json = json!({
            "server_id": "11111111-1111-4111-8111-111111111111",
            "boot_id": "22222222-2222-4222-8222-222222222222",
            "state": "idle_unloaded",
            "active": 0,
            "capacity": 1
        });
        let status: InferenceStatus = serde_json::from_value(status_json).unwrap();
        assert_eq!(status.state.as_deref(), Some("idle_unloaded"));
        assert!(status.status.is_none());
    }
}
