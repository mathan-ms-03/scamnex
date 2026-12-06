-- ============================================================================
-- SCAMNEX PostgreSQL / Supabase Migration 002: Row Level Security & Retention
-- ============================================================================

-- Enable RLS on user-owned and sensitive tables
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE scan_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE scan_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE scan_evidence ENABLE ROW LEVEL SECURITY;
ALTER TABLE saved_investigations ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE quiz_attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_learning_progress ENABLE ROW LEVEL SECURITY;
ALTER TABLE threat_reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE admin_audit_logs ENABLE ROW LEVEL SECURITY;

-- Helper function to inspect current role claim (works with Supabase auth.uid() or app JWT claims)
CREATE OR REPLACE FUNCTION current_app_user_id() RETURNS UUID AS $$
    SELECT COALESCE(
        NULLIF(current_setting('request.jwt.claim.sub', true), '')::uuid,
        NULLIF(current_setting('app.current_user_id', true), '')::uuid
    );
$$ LANGUAGE SQL STABLE;

CREATE OR REPLACE FUNCTION current_app_user_role() RETURNS TEXT AS $$
    SELECT COALESCE(
        NULLIF(current_setting('request.jwt.claim.role', true), ''),
        NULLIF(current_setting('app.current_user_role', true), ''),
        'user'
    );
$$ LANGUAGE SQL STABLE;

-- Users can read/update only their own user row; admins can manage all
CREATE POLICY users_self_select ON users
    FOR SELECT USING (id = current_app_user_id() OR current_app_user_role() IN ('admin', 'moderator'));
CREATE POLICY users_self_update ON users
    FOR UPDATE USING (id = current_app_user_id() OR current_app_user_role() = 'admin');

-- Profiles
CREATE POLICY profiles_self_all ON user_profiles
    FOR ALL USING (user_id = current_app_user_id() OR current_app_user_role() = 'admin');

-- Scan Requests: strictly isolated to the owning user (or admin/moderator for oversight)
CREATE POLICY scans_self_all ON scan_requests
    FOR ALL USING (user_id = current_app_user_id() OR current_app_user_role() = 'admin');

CREATE POLICY scan_results_self_select ON scan_results
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM scan_requests sr
            WHERE sr.id = scan_results.scan_request_id
            AND (sr.user_id = current_app_user_id() OR current_app_user_role() = 'admin')
        )
    );

CREATE POLICY scan_evidence_self_select ON scan_evidence
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM scan_results res
            JOIN scan_requests sr ON sr.id = res.scan_request_id
            WHERE res.id = scan_evidence.scan_result_id
            AND (sr.user_id = current_app_user_id() OR current_app_user_role() = 'admin')
        )
    );

-- Saved Investigations, Notifications, Learning Progress, Quiz Attempts
CREATE POLICY saved_investigations_self ON saved_investigations
    FOR ALL USING (user_id = current_app_user_id());

CREATE POLICY notifications_self ON notifications
    FOR ALL USING (user_id = current_app_user_id());

CREATE POLICY quiz_attempts_self ON quiz_attempts
    FOR ALL USING (user_id = current_app_user_id());

CREATE POLICY learning_progress_self ON user_learning_progress
    FOR ALL USING (user_id = current_app_user_id());

-- Threat Reports: reporter sees own reports; moderators/admins see all for review
-- Public intelligence only exposes anonymized/verified indicators, never reporter_user_id
CREATE POLICY threat_reports_owner_or_mod ON threat_reports
    FOR SELECT USING (
        reporter_user_id = current_app_user_id()
        OR current_app_user_role() IN ('moderator', 'admin')
    );

CREATE POLICY threat_reports_insert ON threat_reports
    FOR INSERT WITH CHECK (reporter_user_id = current_app_user_id());

CREATE POLICY threat_reports_mod_update ON threat_reports
    FOR UPDATE USING (current_app_user_role() IN ('moderator', 'admin'));

-- Audit logs: admin only
CREATE POLICY audit_logs_admin_only ON admin_audit_logs
    FOR SELECT USING (current_app_user_role() = 'admin');

-- Retention Cleanup Function: purges expired raw scan evidence and requests
CREATE OR REPLACE FUNCTION purge_expired_scans() RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM scan_requests
    WHERE expires_at IS NOT NULL AND expires_at < NOW();
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;
