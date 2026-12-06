export type VerdictType =
  | "High Risk"
  | "Suspicious"
  | "Needs Verification"
  | "No Known Threat Detected";

export type LanguageCode = "en" | "ta" | "tanglish" | "hi";

export interface UserProfile {
  preferred_language: LanguageCode;
  theme_preference: "dark" | "light";
  allow_external_lookup: boolean;
  store_scan_content: boolean;
  retention_days: number;
  safety_checklist: Record<string, boolean>;
  awareness_score: number;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: "user" | "moderator" | "admin";
  is_active: boolean;
  created_at: string;
  profile?: UserProfile | null;
}

export interface EvidenceItem {
  indicator_code: string;
  title: string;
  severity: "info" | "low" | "medium" | "high" | "critical";
  category: string;
  observed_value?: string | null;
  why_it_matters: string;
  source_engine: string;
  is_verified_signal: boolean;
}

export interface StoryboardStep {
  step: number;
  stage: string;
  description: string;
  evidence_link?: string | null;
}

export interface SourceCheckRecord {
  source: string;
  status: string;
  checked_at: string;
  detail: string;
  is_live_intelligence: boolean;
}

export interface PipelineStepRecord {
  step_number: number;
  name: string;
  status: string;
  summary: string;
}

export interface ScanInvestigation {
  scan_id: string;
  submitted_type: string;
  detected_type: string;
  input_preview: string;
  verdict: VerdictType;
  risk_score: number;
  confidence_level: "Low" | "Medium" | "High";
  scam_category: string;
  summary_explanation: string;
  localized_explanation?: string | null;
  evidence: EvidenceItem[];
  attack_storyboard: StoryboardStep[];
  recommended_actions: string[];
  safety_education: {
    category_slug?: string;
    title?: string;
    key_tip?: string;
    official_resources?: { name: string; url: string }[];
  };
  pipeline_steps: PipelineStepRecord[];
  source_transparency: SourceCheckRecord[];
  extracted_metadata: Record<string, unknown>;
  analysis_mode: string;
  is_saved: boolean;
  is_false_positive_flagged: boolean;
  created_at: string;
}

export interface IndiaScamCategory {
  id: string;
  slug: string;
  title: string;
  title_ta: string;
  severity: string;
  description: string;
  description_ta: string;
  warning_signs: string[];
  example_scenario: string;
  detection_indicators: string[];
  prevention_tips: string[];
  official_resources: { name: string; url: string }[];
}

export interface RelationshipGraphData {
  nodes: {
    id: string;
    label: string;
    node_type: string;
    verification_status: string;
    risk_hint: string;
    is_demo_data: boolean;
  }[];
  edges: {
    source: string;
    target: string;
    relationship: string;
  }[];
  disclaimer: string;
}
