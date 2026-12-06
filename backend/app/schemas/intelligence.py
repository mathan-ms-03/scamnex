from datetime import date, datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ThreatReportCreateRequest(BaseModel):
    threat_category: str = Field(min_length=3, max_length=120)
    indicator_type: str = Field(default="url", pattern="^(url|domain|phone_masked|email_domain|upi_handle|message_pattern)$")
    submitted_identifier: str = Field(min_length=3, max_length=1000)
    description: str = Field(min_length=10, max_length=4000)
    supporting_evidence: Optional[str] = Field(default=None, max_length=2000)
    observed_date: date


class ThreatReportResponse(BaseModel):
    id: str
    threat_category: str
    indicator_type: str
    masked_identifier: str
    description: str
    observed_date: date
    duplicate_count: int
    verification_status: str
    moderator_notes: Optional[str] = None
    created_at: datetime


class GraphNode(BaseModel):
    id: str
    label: str
    node_type: str
    verification_status: str
    risk_hint: str
    is_demo_data: bool = False


class GraphEdge(BaseModel):
    source: str
    target: str
    relationship: str


class RelationshipGraphResponse(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
    disclaimer: str


class IndiaScamCategory(BaseModel):
    id: str
    slug: str
    title: str
    title_ta: str
    severity: str
    description: str
    description_ta: str
    warning_signs: List[str]
    example_scenario: str
    detection_indicators: List[str]
    prevention_tips: List[str]
    official_resources: List[Dict[str, str]]
