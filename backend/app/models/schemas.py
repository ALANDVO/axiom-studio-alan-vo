"""Pydantic request and response schemas for all Axiom Studio endpoints."""
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# Authentication schemas
class DemoLoginRequest(BaseModel):
    role: str = Field(default="analyst", description="Role to assume: viewer, analyst, admin")
    username: str = Field(default="demo-analyst")


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600


class UserProfile(BaseModel):
    user_id: str
    username: str
    role: str
    is_demo: bool = False


# Spatial & Telemetry schemas
class CameraPose(BaseModel):
    latitude: float = Field(..., ge=-90.0, le=90.0, description="Latitude in degrees")
    longitude: float = Field(..., ge=-180.0, le=180.0, description="Longitude in degrees")
    altitude: float = Field(0.0, ge=0.0, description="Altitude in meters")
    heading: float = Field(0.0, ge=0.0, le=360.0, description="Heading in degrees")
    pitch: float = Field(-45.0, ge=-90.0, le=90.0, description="Pitch in degrees")
    roll: float = Field(0.0, ge=-180.0, le=180.0, description="Roll in degrees")


class BookmarkCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Bookmark name")
    latitude: float = Field(..., ge=-90.0, le=90.0, description="Latitude in degrees")
    longitude: float = Field(..., ge=-180.0, le=180.0, description="Longitude in degrees")
    altitude: float = Field(0.0, ge=0.0, description="Altitude in meters")
    heading: float = Field(0.0, ge=0.0, le=360.0, description="Heading in degrees")
    pitch: float = Field(-45.0, ge=-90.0, le=90.0, description="Pitch in degrees")
    active_layers: List[str] = Field(default_factory=list, description="Active map layers")


class BookmarkResponse(BaseModel):
    id: str = Field(..., description="Bookmark UUID")
    name: str = Field(..., description="Bookmark name")
    latitude: float = Field(..., ge=-90.0, le=90.0, description="Latitude in degrees")
    longitude: float = Field(..., ge=-180.0, le=180.0, description="Longitude in degrees")
    altitude: float = Field(0.0, ge=0.0, description="Altitude in meters")
    heading: float = Field(0.0, ge=0.0, le=360.0, description="Heading in degrees")
    pitch: float = Field(-45.0, ge=-90.0, le=90.0, description="Pitch in degrees")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")


class ViewportQuery(BaseModel):
    min_lat: float = Field(-90.0, ge=-90.0, le=90.0, description="Minimum latitude")
    max_lat: float = Field(90.0, ge=-90.0, le=90.0, description="Maximum latitude")
    min_lon: float = Field(-180.0, ge=-180.0, le=180.0, description="Minimum longitude")
    max_lon: float = Field(180.0, ge=-180.0, le=180.0, description="Maximum longitude")
    min_alt: float = Field(0.0, ge=0.0, description="Minimum altitude in meters")
    max_alt: float = Field(1000000.0, ge=0.0, description="Maximum altitude in meters")
    limit: int = Field(default=100, ge=1, le=1000, description="Result limit")


class SpatialEntity(BaseModel):
    id: str = Field(..., description="Entity UUID")
    type: str = Field(..., description="Entity type: satellite, aircraft, rf_station, camera, unknown")
    latitude: float = Field(..., ge=-90.0, le=90.0, description="Latitude in degrees")
    longitude: float = Field(..., ge=-180.0, le=180.0, description="Longitude in degrees")
    altitude: float = Field(0.0, ge=0.0, description="Altitude in meters")
    velocity: Optional[float] = Field(None, ge=0.0, description="Velocity in m/s")
    last_seen: datetime = Field(default_factory=datetime.utcnow, description="Last seen timestamp")


class CameraFeed(BaseModel):
    id: str = Field(..., description="Camera feed UUID")
    name: str = Field(..., description="Camera name")
    latitude: float = Field(..., ge=-90.0, le=90.0, description="Latitude in degrees")
    longitude: float = Field(..., ge=-180.0, le=180.0, description="Longitude in degrees")
    altitude: float = Field(0.0, ge=0.0, description="Altitude in meters")
    fov_degrees: float = Field(60.0, gt=0, description="Field of view in degrees")
    stream_url: str = Field(..., description="Video stream URL")


# Machine Learning & Anomaly schemas
class TrajectoryPoint(BaseModel):
    latitude: float = Field(..., ge=-90.0, le=90.0, description="Latitude in degrees")
    longitude: float = Field(..., ge=-180.0, le=180.0, description="Longitude in degrees")
    altitude: float = Field(0.0, ge=0.0, description="Altitude in meters")
    velocity: float = Field(0.0, ge=0.0, description="Velocity in m/s")
    heading: float = Field(0.0, ge=0.0, le=360.0, description="Heading in degrees")
    climb_rate: float = Field(0.0, description="Climb rate in m/s")
    course_deviation: float = Field(0.0, ge=0.0, description="Course deviation in degrees")


class AnomalyScore(BaseModel):
    entity_id: str = Field(..., description="Entity UUID")
    entity_type: str = Field(..., description="Entity type classification")
    anomaly_score: float = Field(..., ge=0.0, le=1.0, description="Anomaly score 0-1")
    patterns: List[str] = Field(default_factory=list, description="Detected anomaly patterns")
    explanation: str = Field(default="", description="Human-readable explanation")


class AnomalyScanRequest(BaseModel):
    entity_ids: Optional[List[str]] = None
    threshold: float = Field(default=0.65, ge=0.0, le=1.0, description="Anomaly detection threshold")


class BenchmarkMetric(BaseModel):
    precision: float = Field(..., ge=0.0, le=1.0, description="Precision metric")
    recall: float = Field(..., ge=0.0, le=1.0, description="Recall metric")
    f1_score: float = Field(..., ge=0.0, le=1.0, description="F1 score")
    accuracy: float = Field(..., ge=0.0, le=1.0, description="Accuracy")
    false_positive_rate: float = Field(..., ge=0.0, le=1.0, description="False positive rate")
    roc_auc: float = Field(..., ge=0.0, le=1.0, description="ROC AUC score")
    evaluation_samples: int = Field(..., ge=1, description="Number of evaluation samples")
    mean_inference_latency_ms: float = Field(..., ge=0.0, description="Mean latency in ms")


class MLBenchmarkResponse(BaseModel):
    model_config = {"protected_namespaces": ()}
    dataset_name: str = Field(default="Axiom Geospatial Trajectory & Sensor Anomaly Dataset v1.0", description="Benchmark dataset name")
    dataset_size: int = Field(..., ge=1, description="Dataset size")
    evaluated_at: datetime = Field(default_factory=datetime.utcnow, description="Evaluation timestamp")
    baseline_algorithm: str = Field(default="Static Kinematic Limit Rule-based Heuristic", description="Baseline algorithm name")
    model_algorithm: str = Field(default="Multi-Feature Calibrated Kinematic Z-Score Distance Classifier", description="Model algorithm name")
    metrics: BenchmarkMetric = Field(..., description="Computed metrics")
    confusion_matrix: Dict[str, int] = Field(..., description="Confusion matrix counts")
    failure_cases: List[Dict[str, Any]] = Field(default_factory=list, description="Failure case details")


# Workflow Macros schemas (Issue #824)
class ActionItem(BaseModel):
    name: str
    args: Dict[str, Any] = Field(default_factory=dict, description="Action arguments")


class ActionReceiptCreate(BaseModel):
    session_id: str = Field(..., description="Session identifier")
    action_name: str = Field(..., description="Name of the action")
    args: Dict[str, Any] = Field(default_factory=dict, description="Action arguments")
    duration_ms: float = Field(default=0.0, ge=0.0, description="Duration in milliseconds")


class ActionReceiptResponse(BaseModel):
    id: str = Field(..., description="Receipt UUID")
    session_id: str = Field(..., description="Session identifier")
    action_name: str = Field(..., description="Name of the action")
    status: str = Field(default="recorded", description="Receipt status")
    executed_at: datetime = Field(default_factory=datetime.utcnow, description="Execution timestamp")
    duration_ms: float = Field(default=0.0, ge=0.0, description="Duration in milliseconds")


class MacroCandidate(BaseModel):
    context_fingerprint: str = Field(..., description="Unique context identifier")
    suggested_name: str = Field(..., description="Suggested macro name")
    frequency: int = Field(default=1, ge=1, description="Occurrence frequency")
    success_rate: float = Field(default=1.0, ge=0.0, le=1.0, description="Success rate")


class MacroConfirmRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Macro name to confirm")
    actions: List[ActionItem] = Field(default_factory=list, description="Action items to compile")


class WorkflowMacroResponse(BaseModel):
    id: str = Field(..., description="Macro UUID")
    name: str = Field(..., description="Macro name")
    description: str = Field(default="", description="Macro description")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    last_executed: Optional[datetime] = Field(None, description="Last execution timestamp")
    execution_count: int = Field(default=0, ge=0, description="Total execution count")
    demotion_count: int = Field(default=0, ge=0, description="Demotion count")


class MacroExecuteResponse(BaseModel):
    macro_id: str = Field(..., description="Macro UUID to execute")
    drift_verified: bool = Field(default=True, description="Drift verification result")
    demotion_reason: Optional[str] = Field(None, description="Reason for demotion if any")
    executed_successfully: bool = Field(default=True, description="Execution success flag")


class MacroDemoteRequest(BaseModel):
    macro_id: str = Field(..., description="Macro UUID to demote")
    drift_evidence: str = Field(..., description="Evidence of schema/environment drift")


# Advisory Assistant schemas
class AdvisoryRequest(BaseModel):
    query: str = Field(..., min_length=1, description="User query for advisory analysis")
    target_entity_id: Optional[str] = Field(None, description="Optional entity ID to scope context")
    include_sensor_context: bool = Field(default=True, description="Whether to include sensor context")


class AdvisoryResponse(BaseModel):
    query: str = Field(..., description="Original user query")
    summary: str = Field(..., description="Grounded advisory summary")
    disclaimer: str = Field(default="Advisory AI output is non-binding and grounded in real-time verified records.", description="Disclaimer text")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="Response confidence")


# Voice Multimodal schemas (Issue voice-multimodal-hud)
class VoiceCommand(BaseModel):
    model_config = {"protected_namespaces": ()}
    """A transcribed voice command from the multimodal assistant."""
    text: str = Field(..., min_length=1, description="The full transcribed command text")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="Recognition confidence score")
    source: Optional[str] = Field(default=None, description="ASR source: whisper, gemini_live, etc.")


class VoiceResponse(BaseModel):
    model_config = {"protected_namespaces": ()}
    """Response from a voice operation."""
    success: bool = Field(default=True, description="Whether the operation succeeded")
    transcribed_text: str = Field(default="", description="The transcribed text from audio")
    model_used: str = Field(default="", description="ASR or command model identifier")
    latency_ms: float = Field(default=0.0, ge=0.0, description="Processing latency in milliseconds")
    response_text: Optional[str] = Field(
        default=None, description="Human-readable response or action taken"
    )
    fallback: bool = Field(
        default=False, description="Whether this used fallback/local mode"
    )
    error: Optional[str] = Field(
        default=None, description="Error message if operation failed"
    )
