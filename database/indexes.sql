-- Indexes for Smart Civic Issue Reporting System
-- These indexes optimize query performance for common operations

-- Users table indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_is_active ON users(is_active);
CREATE INDEX idx_users_created_at ON users(created_at);

-- Issue categories indexes
CREATE INDEX idx_issue_categories_name ON issue_categories(name);
CREATE INDEX idx_issue_categories_is_active ON issue_categories(is_active);

-- Issue types indexes
CREATE INDEX idx_issue_types_category_id ON issue_types(category_id);
CREATE INDEX idx_issue_types_name ON issue_types(name);
CREATE INDEX idx_issue_types_priority_level ON issue_types(priority_level);
CREATE INDEX idx_issue_types_is_active ON issue_types(is_active);

-- Civic reports indexes (most important for performance)
CREATE INDEX idx_civic_reports_user_id ON civic_reports(user_id);
CREATE INDEX idx_civic_reports_issue_type_id ON civic_reports(issue_type_id);
CREATE INDEX idx_civic_reports_status ON civic_reports(status);
CREATE INDEX idx_civic_reports_priority_level ON civic_reports(priority_level);
CREATE INDEX idx_civic_reports_created_at ON civic_reports(created_at);
CREATE INDEX idx_civic_reports_updated_at ON civic_reports(updated_at);
CREATE INDEX idx_civic_reports_resolved_at ON civic_reports(resolved_at);

-- Spatial index for location-based queries
CREATE INDEX idx_civic_reports_location ON civic_reports USING GIST(location_point);

-- Composite indexes for common query patterns
CREATE INDEX idx_civic_reports_status_created ON civic_reports(status, created_at);
CREATE INDEX idx_civic_reports_user_status ON civic_reports(user_id, status);
CREATE INDEX idx_civic_reports_type_status ON civic_reports(issue_type_id, status);

-- Report status updates indexes
CREATE INDEX idx_report_status_updates_report_id ON report_status_updates(report_id);
CREATE INDEX idx_report_status_updates_updated_by ON report_status_updates(updated_by);
CREATE INDEX idx_report_status_updates_new_status ON report_status_updates(new_status);
CREATE INDEX idx_report_status_updates_created_at ON report_status_updates(created_at);

-- Report assignments indexes
CREATE INDEX idx_report_assignments_report_id ON report_assignments(report_id);
CREATE INDEX idx_report_assignments_assigned_to ON report_assignments(assigned_to);
CREATE INDEX idx_report_assignments_department ON report_assignments(department);
CREATE INDEX idx_report_assignments_is_active ON report_assignments(is_active);
CREATE INDEX idx_report_assignments_deadline ON report_assignments(deadline);

-- Notifications indexes
CREATE INDEX idx_notifications_user_id ON notifications(user_id);
CREATE INDEX idx_notifications_report_id ON notifications(report_id);
CREATE INDEX idx_notifications_type ON notifications(type);
CREATE INDEX idx_notifications_is_read ON notifications(is_read);
CREATE INDEX idx_notifications_created_at ON notifications(created_at);

-- Composite index for unread notifications
CREATE INDEX idx_notifications_user_unread ON notifications(user_id, is_read, created_at);

-- Report comments indexes
CREATE INDEX idx_report_comments_report_id ON report_comments(report_id);
CREATE INDEX idx_report_comments_user_id ON report_comments(user_id);
CREATE INDEX idx_report_comments_is_internal ON report_comments(is_internal);
CREATE INDEX idx_report_comments_created_at ON report_comments(created_at);

-- Report votes indexes
CREATE INDEX idx_report_votes_report_id ON report_votes(report_id);
CREATE INDEX idx_report_votes_user_id ON report_votes(user_id);
CREATE INDEX idx_report_votes_vote_type ON report_votes(vote_type);

-- Report attachments indexes
CREATE INDEX idx_report_attachments_report_id ON report_attachments(report_id);
CREATE INDEX idx_report_attachments_file_type ON report_attachments(file_type);
CREATE INDEX idx_report_attachments_uploaded_by ON report_attachments(uploaded_by);

-- Departments indexes
CREATE INDEX idx_departments_name ON departments(name);
CREATE INDEX idx_departments_is_active ON departments(is_active);

-- Issue type departments indexes
CREATE INDEX idx_issue_type_departments_issue_type ON issue_type_departments(issue_type_id);
CREATE INDEX idx_issue_type_departments_department ON issue_type_departments(department_id);
CREATE INDEX idx_issue_type_departments_primary ON issue_type_departments(is_primary);

-- System settings indexes
CREATE INDEX idx_system_settings_key ON system_settings(setting_key);

-- Audit logs indexes
CREATE INDEX idx_audit_logs_table_record ON audit_logs(table_name, record_id);
CREATE INDEX idx_audit_logs_changed_by ON audit_logs(changed_by);
CREATE INDEX idx_audit_logs_changed_at ON audit_logs(changed_at);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);
