-- Triggers and Functions for Smart Civic Issue Reporting System
-- These enhance data integrity and automate common operations

-- Function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers to automatically update updated_at timestamps
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_civic_reports_updated_at BEFORE UPDATE ON civic_reports
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_report_comments_updated_at BEFORE UPDATE ON report_comments
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Function to automatically create status update records
CREATE OR REPLACE FUNCTION create_status_update()
RETURNS TRIGGER AS $$
BEGIN
    -- Only create status update if status actually changed
    IF OLD.status IS DISTINCT FROM NEW.status THEN
        INSERT INTO report_status_updates (report_id, previous_status, new_status, updated_by)
        VALUES (NEW.id, OLD.status, NEW.status, NEW.user_id);
        
        -- Set resolved_at timestamp when status changes to resolved
        IF NEW.status = 'resolved' AND OLD.status != 'resolved' THEN
            NEW.resolved_at = CURRENT_TIMESTAMP;
        END IF;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger to automatically create status updates
CREATE TRIGGER auto_create_status_update BEFORE UPDATE ON civic_reports
    FOR EACH ROW EXECUTE FUNCTION create_status_update();

-- Function to update vote counts
CREATE OR REPLACE FUNCTION update_vote_counts()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NEW.vote_type = 'upvote' THEN
            UPDATE civic_reports SET upvotes = upvotes + 1 WHERE id = NEW.report_id;
        ELSE
            UPDATE civic_reports SET downvotes = downvotes + 1 WHERE id = NEW.report_id;
        END IF;
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        IF OLD.vote_type = 'upvote' THEN
            UPDATE civic_reports SET upvotes = upvotes - 1 WHERE id = OLD.report_id;
        ELSE
            UPDATE civic_reports SET downvotes = downvotes - 1 WHERE id = OLD.report_id;
        END IF;
        RETURN OLD;
    ELSIF TG_OP = 'UPDATE' THEN
        -- Handle vote type changes
        IF OLD.vote_type = 'upvote' AND NEW.vote_type = 'downvote' THEN
            UPDATE civic_reports SET upvotes = upvotes - 1, downvotes = downvotes + 1 WHERE id = NEW.report_id;
        ELSIF OLD.vote_type = 'downvote' AND NEW.vote_type = 'upvote' THEN
            UPDATE civic_reports SET upvotes = upvotes + 1, downvotes = downvotes - 1 WHERE id = NEW.report_id;
        END IF;
        RETURN NEW;
    END IF;
    RETURN NULL;
END;
$$ language 'plpgsql';

-- Triggers for vote count updates
CREATE TRIGGER update_vote_counts_trigger
    AFTER INSERT OR UPDATE OR DELETE ON report_votes
    FOR EACH ROW EXECUTE FUNCTION update_vote_counts();

-- Function to create notification for status updates
CREATE OR REPLACE FUNCTION create_status_notification()
RETURNS TRIGGER AS $$
DECLARE
    report_user_id INTEGER;
    report_title VARCHAR(200);
BEGIN
    -- Get the user_id and title from the civic_reports table
    SELECT user_id, title INTO report_user_id, report_title
    FROM civic_reports WHERE id = NEW.report_id;
    
    -- Only create notification if the status update wasn't made by the report creator
    IF report_user_id IS NOT NULL AND report_user_id != NEW.updated_by THEN
        INSERT INTO notifications (user_id, report_id, type, title, message)
        VALUES (
            report_user_id,
            NEW.report_id,
            'status_update',
            'Report Status Updated',
            'Your report "' || report_title || '" status has been changed to ' || NEW.new_status || '.'
        );
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger to create notifications for status updates
CREATE TRIGGER create_status_notification_trigger
    AFTER INSERT ON report_status_updates
    FOR EACH ROW EXECUTE FUNCTION create_status_notification();

-- Function to audit table changes
CREATE OR REPLACE FUNCTION audit_table_changes()
RETURNS TRIGGER AS $$
DECLARE
    old_data JSONB;
    new_data JSONB;
    user_id INTEGER;
BEGIN
    -- Extract user_id from the record if it exists
    IF TG_OP = 'DELETE' THEN
        old_data = to_jsonb(OLD);
        IF OLD ? 'user_id' THEN
            user_id = (OLD.user_id)::INTEGER;
        END IF;
    ELSE
        new_data = to_jsonb(NEW);
        IF NEW ? 'user_id' THEN
            user_id = (NEW.user_id)::INTEGER;
        END IF;
    END IF;
    
    IF TG_OP = 'UPDATE' THEN
        old_data = to_jsonb(OLD);
    END IF;
    
    INSERT INTO audit_logs (table_name, record_id, action, old_values, new_values, changed_by)
    VALUES (
        TG_TABLE_NAME,
        CASE 
            WHEN TG_OP = 'DELETE' THEN (OLD.id)::INTEGER
            ELSE (NEW.id)::INTEGER
        END,
        TG_OP,
        old_data,
        new_data,
        user_id
    );
    
    RETURN CASE WHEN TG_OP = 'DELETE' THEN OLD ELSE NEW END;
END;
$$ language 'plpgsql';

-- Audit triggers for important tables
CREATE TRIGGER audit_civic_reports
    AFTER INSERT OR UPDATE OR DELETE ON civic_reports
    FOR EACH ROW EXECUTE FUNCTION audit_table_changes();

CREATE TRIGGER audit_users
    AFTER INSERT OR UPDATE OR DELETE ON users
    FOR EACH ROW EXECUTE FUNCTION audit_table_changes();

-- Function to prevent duplicate reports within a certain distance
CREATE OR REPLACE FUNCTION check_duplicate_reports()
RETURNS TRIGGER AS $$
DECLARE
    duplicate_count INTEGER;
    threshold_meters INTEGER;
BEGIN
    -- Get the duplicate threshold from system settings
    SELECT setting_value::INTEGER INTO threshold_meters
    FROM system_settings 
    WHERE setting_key = 'report_duplicate_threshold_meters';
    
    -- Default to 100 meters if setting not found
    IF threshold_meters IS NULL THEN
        threshold_meters = 100;
    END IF;
    
    -- Check for nearby reports of the same issue type within the last 24 hours
    SELECT COUNT(*) INTO duplicate_count
    FROM civic_reports cr
    WHERE cr.issue_type_id = NEW.issue_type_id
    AND cr.status NOT IN ('resolved', 'rejected', 'duplicate')
    AND cr.created_at > CURRENT_TIMESTAMP - INTERVAL '24 hours'
    AND cr.id != NEW.id
    AND ST_DWithin(cr.location_point, NEW.location_point, threshold_meters);
    
    -- If duplicates found, mark as potential duplicate
    IF duplicate_count > 0 THEN
        -- You might want to set a flag or status here
        -- For now, we'll just allow it but could modify status
        RAISE NOTICE 'Potential duplicate report detected within % meters', threshold_meters;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger to check for duplicate reports
CREATE TRIGGER check_duplicate_reports_trigger
    BEFORE INSERT OR UPDATE ON civic_reports
    FOR EACH ROW EXECUTE FUNCTION check_duplicate_reports();
