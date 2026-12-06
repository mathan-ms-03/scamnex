-- ============================================================================
-- SCAMNEX PostgreSQL / Supabase Migration 001: Core Relational Schema
-- Covers all 17 core tables with PKs, FKs, indexes, timestamps & constraints.
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 1. users
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(320) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name VARCHAR(160) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'moderator', 'admin')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    last_login_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_users_email ON users (email);
CREATE INDEX IF NOT EXISTS idx_users_role ON users (role);

-- 2. user_profiles
CREATE TABLE IF NOT EXISTS user_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    preferred_language VARCHAR(24) NOT NULL DEFAULT 'en' CHECK (preferred_language IN ('en', 'ta', 'tanglish', 'hi')),
    theme_preference VARCHAR(16) NOT NULL DEFAULT 'dark' CHECK (theme_preference IN ('dark', 'light')),
    allow_external_lookup BOOLEAN NOT NULL DEFAULT FALSE,
    store_scan_content BOOLEAN NOT NULL DEFAULT TRUE,
    retention_days INTEGER NOT NULL DEFAULT 30 CHECK (retention_days BETWEEN 1 AND 365),
    safety_checklist JSONB NOT NULL DEFAULT '{}'::jsonb,
    awareness_score INTEGER NOT NULL DEFAULT 0 CHECK (awareness_score BETWEEN 0 AND 100),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. scan_requests
CREATE TABLE IF NOT EXISTS scan_requests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    submitted_type VARCHAR(32) NOT NULL CHECK (submitted_type IN (
        'universal', 'url', 'message', 'email', 'image', 'qr', 'social_message', 'job_offer', 'payment_request'
    )),
    detected_type VARCHAR(32) NOT NULL,
    input_preview VARCHAR(500),
    input_hash VARCHAR(64) NOT NULL,
    raw_content_encrypted TEXT,
    language_requested VARCHAR(24) NOT NULL DEFAULT 'en',
    external_lookup_consented BOOLEAN NOT NULL DEFAULT FALSE,
    store_evidence_consented BOOLEAN NOT NULL DEFAULT TRUE,
    status VARCHAR(24) NOT NULL DEFAULT 'completed' CHECK (status IN ('queued', 'processing', 'completed', 'failed')),
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_scan_requests_user_created ON scan_requests (user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_scan_requests_hash ON scan_requests (input_hash);
CREATE INDEX IF NOT EXISTS idx_scan_requests_expires ON scan_requests (expires_at);

-- 4. scan_results
CREATE TABLE IF NOT EXISTS scan_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    scan_request_id UUID NOT NULL UNIQUE REFERENCES scan_requests(id) ON DELETE CASCADE,
    verdict VARCHAR(48) NOT NULL CHECK (verdict IN (
        'High Risk', 'Suspicious', 'Needs Verification', 'No Known Threat Detected'
    )),
    risk_score INTEGER NOT NULL CHECK (risk_score BETWEEN 0 AND 100),
    confidence_level VARCHAR(16) NOT NULL CHECK (confidence_level IN ('Low', 'Medium', 'High')),
    scam_category VARCHAR(120) NOT NULL,
    summary_explanation TEXT NOT NULL,
    localized_explanation TEXT,
    attack_storyboard JSONB NOT NULL DEFAULT '[]'::jsonb,
    recommended_actions JSONB NOT NULL DEFAULT '[]'::jsonb,
    safety_education JSONB NOT NULL DEFAULT '{}'::jsonb,
    pipeline_steps JSONB NOT NULL DEFAULT '[]'::jsonb,
    source_transparency JSONB NOT NULL DEFAULT '[]'::jsonb,
    extracted_metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    analysis_mode VARCHAR(32) NOT NULL DEFAULT 'hybrid_rule_ai',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_scan_results_verdict ON scan_results (verdict);
CREATE INDEX IF NOT EXISTS idx_scan_results_category ON scan_results (scam_category);

-- 5. scan_evidence
CREATE TABLE IF NOT EXISTS scan_evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    scan_result_id UUID NOT NULL REFERENCES scan_results(id) ON DELETE CASCADE,
    indicator_code VARCHAR(64) NOT NULL,
    title VARCHAR(200) NOT NULL,
    severity VARCHAR(16) NOT NULL CHECK (severity IN ('info', 'low', 'medium', 'high', 'critical')),
    category VARCHAR(64) NOT NULL,
    observed_value TEXT,
    why_it_matters TEXT NOT NULL,
    source_engine VARCHAR(64) NOT NULL,
    is_verified_signal BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_scan_evidence_result ON scan_evidence (scan_result_id);

-- 6. threat_sources
CREATE TABLE IF NOT EXISTS threat_sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(160) NOT NULL,
    source_type VARCHAR(32) NOT NULL CHECK (source_type IN (
        'authoritative', 'external_api', 'rule_engine', 'community_verified', 'demonstration'
    )),
    base_url TEXT,
    description TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 7. scam_campaigns
CREATE TABLE IF NOT EXISTS scam_campaigns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug VARCHAR(120) NOT NULL UNIQUE,
    title VARCHAR(200) NOT NULL,
    scam_category VARCHAR(120) NOT NULL,
    impersonated_brand VARCHAR(120),
    region_focus VARCHAR(64) NOT NULL DEFAULT 'India',
    description TEXT NOT NULL,
    message_pattern TEXT,
    verification_status VARCHAR(40) NOT NULL DEFAULT 'independently_verified' CHECK (
        verification_status IN ('user_reported', 'under_review', 'independently_verified', 'confirmed_authoritative', 'demonstration')
    ),
    severity VARCHAR(16) NOT NULL DEFAULT 'high' CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    is_demo_data BOOLEAN NOT NULL DEFAULT FALSE,
    first_observed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_observed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_scam_campaigns_category ON scam_campaigns (scam_category);

-- 8. threat_indicators
CREATE TABLE IF NOT EXISTS threat_indicators (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    indicator_type VARCHAR(32) NOT NULL CHECK (indicator_type IN (
        'domain', 'url', 'phone_masked', 'email_domain', 'upi_handle', 'keyword_pattern', 'brand_impersonation'
    )),
    normalized_value VARCHAR(512) NOT NULL,
    display_value VARCHAR(512) NOT NULL,
    scam_category VARCHAR(120) NOT NULL,
    campaign_id UUID REFERENCES scam_campaigns(id) ON DELETE SET NULL,
    source_id UUID REFERENCES threat_sources(id) ON DELETE SET NULL,
    verification_status VARCHAR(40) NOT NULL DEFAULT 'under_review' CHECK (
        verification_status IN ('user_reported', 'under_review', 'independently_verified', 'confirmed_authoritative', 'false_positive', 'demonstration')
    ),
    confidence VARCHAR(16) NOT NULL DEFAULT 'Medium' CHECK (confidence IN ('Low', 'Medium', 'High')),
    notes TEXT,
    is_demo_data BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_threat_indicator_type_val UNIQUE (indicator_type, normalized_value)
);
CREATE INDEX IF NOT EXISTS idx_threat_indicators_val ON threat_indicators (normalized_value);

-- 9. threat_reports (community submissions; never exposes reporter identity publicly)
CREATE TABLE IF NOT EXISTS threat_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    reporter_user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    threat_category VARCHAR(120) NOT NULL,
    indicator_type VARCHAR(32) NOT NULL DEFAULT 'url',
    submitted_identifier TEXT NOT NULL,
    masked_identifier TEXT NOT NULL,
    identifier_hash VARCHAR(64) NOT NULL,
    description TEXT NOT NULL,
    supporting_evidence TEXT,
    screenshot_path TEXT,
    observed_date DATE NOT NULL,
    duplicate_of_report_id UUID REFERENCES threat_reports(id) ON DELETE SET NULL,
    duplicate_count INTEGER NOT NULL DEFAULT 1,
    verification_status VARCHAR(40) NOT NULL DEFAULT 'user_reported' CHECK (
        verification_status IN ('user_reported', 'under_review', 'independently_verified', 'confirmed_authoritative', 'rejected', 'false_positive')
    ),
    moderator_id UUID REFERENCES users(id) ON DELETE SET NULL,
    moderator_notes TEXT,
    reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_threat_reports_hash ON threat_reports (identifier_hash);
CREATE INDEX IF NOT EXISTS idx_threat_reports_status ON threat_reports (verification_status);

-- 10. saved_investigations
CREATE TABLE IF NOT EXISTS saved_investigations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    scan_request_id UUID NOT NULL REFERENCES scan_requests(id) ON DELETE CASCADE,
    custom_title VARCHAR(200),
    analyst_notes TEXT,
    tags JSONB NOT NULL DEFAULT '[]'::jsonb,
    is_false_positive_flagged BOOLEAN NOT NULL DEFAULT FALSE,
    false_positive_reason TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_saved_user_scan UNIQUE (user_id, scan_request_id)
);

-- 11. notifications
CREATE TABLE IF NOT EXISTS notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    notification_type VARCHAR(32) NOT NULL DEFAULT 'security' CHECK (
        notification_type IN ('security', 'scan', 'report', 'education', 'system')
    ),
    link_url VARCHAR(255),
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_notifications_user_read ON notifications (user_id, is_read, created_at DESC);

-- 12. education_modules
CREATE TABLE IF NOT EXISTS education_modules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug VARCHAR(120) NOT NULL UNIQUE,
    category VARCHAR(80) NOT NULL,
    difficulty VARCHAR(24) NOT NULL CHECK (difficulty IN ('beginner', 'intermediate', 'advanced')),
    title_en VARCHAR(200) NOT NULL,
    title_ta VARCHAR(200) NOT NULL,
    summary_en TEXT NOT NULL,
    summary_ta TEXT NOT NULL,
    content_en JSONB NOT NULL,
    content_ta JSONB NOT NULL,
    estimated_minutes INTEGER NOT NULL DEFAULT 5,
    order_index INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 13. quiz_questions
CREATE TABLE IF NOT EXISTS quiz_questions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    module_id UUID NOT NULL REFERENCES education_modules(id) ON DELETE CASCADE,
    question_en TEXT NOT NULL,
    question_ta TEXT NOT NULL,
    options_en JSONB NOT NULL,
    options_ta JSONB NOT NULL,
    correct_option_index INTEGER NOT NULL,
    explanation_en TEXT NOT NULL,
    explanation_ta TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 14. quiz_attempts
CREATE TABLE IF NOT EXISTS quiz_attempts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    module_id UUID NOT NULL REFERENCES education_modules(id) ON DELETE CASCADE,
    score_percent INTEGER NOT NULL CHECK (score_percent BETWEEN 0 AND 100),
    answers JSONB NOT NULL,
    passed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_quiz_attempts_user ON quiz_attempts (user_id, module_id);

-- 15. user_learning_progress
CREATE TABLE IF NOT EXISTS user_learning_progress (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    module_id UUID NOT NULL REFERENCES education_modules(id) ON DELETE CASCADE,
    status VARCHAR(24) NOT NULL DEFAULT 'not_started' CHECK (status IN ('not_started', 'in_progress', 'completed')),
    progress_percent INTEGER NOT NULL DEFAULT 0 CHECK (progress_percent BETWEEN 0 AND 100),
    completed_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_user_module_progress UNIQUE (user_id, module_id)
);

-- 16. admin_audit_logs
CREATE TABLE IF NOT EXISTS admin_audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    actor_role VARCHAR(32) NOT NULL,
    action VARCHAR(120) NOT NULL,
    target_type VARCHAR(64) NOT NULL,
    target_id VARCHAR(120),
    details JSONB NOT NULL DEFAULT '{}'::jsonb,
    ip_address VARCHAR(64),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created ON admin_audit_logs (created_at DESC);

-- 17. api_integration_logs
CREATE TABLE IF NOT EXISTS api_integration_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider_name VARCHAR(64) NOT NULL,
    endpoint_action VARCHAR(120) NOT NULL,
    status VARCHAR(32) NOT NULL CHECK (status IN ('success', 'unavailable', 'error', 'skipped_no_consent', 'demo_fallback')),
    latency_ms INTEGER,
    http_status INTEGER,
    error_summary VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_api_logs_provider_created ON api_integration_logs (provider_name, created_at DESC);
