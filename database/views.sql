-- Views for Smart Civic Issue Reporting System
-- These views provide convenient access to commonly queried data

-- View for report summary with category and user information
CREATE VIEW report_summary AS
SELECT 
    cr.id,
    cr.title,
    cr.description,
    cr.status,
    cr.priority_level,
    cr.upvotes,
    cr.downvotes,
    cr.created_at,
    cr.updated_at,
    cr.resolved_at,
    cr.location_address,
    cr.is_anonymous,
    -- User information
    CASE 
        WHEN cr.is_anonymous THEN 'Anonymous'
        ELSE CONCAT(u.first_name, ' ', u.last_name)
    END as reporter_name,
    u.email as reporter_email,
    -- Issue type and category
    it.name as issue_type,
    ic.name as category,
    ic.color_code as category_color,
    -- Assignment information
    CONCAT(au.first_name, ' ', au.last_name) as assigned_to_name,
    ra.department,
    ra.deadline
FROM civic_reports cr
LEFT JOIN users u ON cr.user_id = u.id
JOIN issue_types it ON cr.issue_type_id = it.id
JOIN issue_categories ic ON it.category_id = ic.id
LEFT JOIN report_assignments ra ON cr.id = ra.report_id AND ra.is_active = TRUE
LEFT JOIN users au ON ra.assigned_to = au.id;

-- View for active reports (not resolved or rejected)
CREATE VIEW active_reports AS
SELECT * FROM report_summary
WHERE status NOT IN ('resolved', 'rejected');

-- View for high priority reports
CREATE VIEW high_priority_reports AS
SELECT * FROM report_summary
WHERE priority_level >= 4 AND status NOT IN ('resolved', 'rejected');

-- View for overdue reports
CREATE VIEW overdue_reports AS
SELECT 
    rs.*,
    ra.deadline,
    CURRENT_DATE - ra.deadline as days_overdue
FROM report_summary rs
JOIN report_assignments ra ON rs.id = ra.report_id
WHERE ra.is_active = TRUE 
AND ra.deadline < CURRENT_DATE
AND rs.status NOT IN ('resolved', 'rejected');

-- View for user notification summary
CREATE VIEW user_notifications AS
SELECT 
    n.id,
    n.user_id,
    n.report_id,
    n.type,
    n.title,
    n.message,
    n.is_read,
    n.created_at,
    cr.title as report_title,
    cr.status as report_status
FROM notifications n
LEFT JOIN civic_reports cr ON n.report_id = cr.id
ORDER BY n.created_at DESC;

-- View for department workload
CREATE VIEW department_workload AS
SELECT 
    d.name as department_name,
    COUNT(cr.id) as total_reports,
    COUNT(CASE WHEN cr.status = 'reported' THEN 1 END) as new_reports,
    COUNT(CASE WHEN cr.status = 'acknowledged' THEN 1 END) as acknowledged_reports,
    COUNT(CASE WHEN cr.status = 'in_progress' THEN 1 END) as in_progress_reports,
    COUNT(CASE WHEN cr.status = 'resolved' THEN 1 END) as resolved_reports,
    COUNT(CASE WHEN ra.deadline < CURRENT_DATE AND cr.status NOT IN ('resolved', 'rejected') THEN 1 END) as overdue_reports,
    AVG(CASE WHEN cr.status = 'resolved' THEN EXTRACT(DAYS FROM cr.resolved_at - cr.created_at) END) as avg_resolution_days
FROM departments d
LEFT JOIN report_assignments ra ON d.name = ra.department AND ra.is_active = TRUE
LEFT JOIN civic_reports cr ON ra.report_id = cr.id
WHERE d.is_active = TRUE
GROUP BY d.id, d.name;

-- View for issue type statistics
CREATE VIEW issue_type_stats AS
SELECT 
    it.name as issue_type,
    ic.name as category,
    COUNT(cr.id) as total_reports,
    COUNT(CASE WHEN cr.status = 'resolved' THEN 1 END) as resolved_reports,
    ROUND(
        COUNT(CASE WHEN cr.status = 'resolved' THEN 1 END) * 100.0 / 
        NULLIF(COUNT(cr.id), 0), 2
    ) as resolution_percentage,
    AVG(CASE WHEN cr.status = 'resolved' THEN EXTRACT(DAYS FROM cr.resolved_at - cr.created_at) END) as avg_resolution_days,
    SUM(cr.upvotes) as total_upvotes,
    AVG(cr.priority_level) as avg_priority
FROM issue_types it
JOIN issue_categories ic ON it.category_id = ic.id
LEFT JOIN civic_reports cr ON it.id = cr.issue_type_id
WHERE it.is_active = TRUE
GROUP BY it.id, it.name, ic.name
ORDER BY total_reports DESC;

-- View for monthly report trends
CREATE VIEW monthly_report_trends AS
SELECT 
    DATE_TRUNC('month', created_at) as month,
    COUNT(*) as total_reports,
    COUNT(CASE WHEN status = 'resolved' THEN 1 END) as resolved_reports,
    AVG(priority_level) as avg_priority,
    COUNT(CASE WHEN priority_level >= 4 THEN 1 END) as high_priority_reports
FROM civic_reports
GROUP BY DATE_TRUNC('month', created_at)
ORDER BY month DESC;

-- View for user activity summary
CREATE VIEW user_activity_summary AS
SELECT 
    u.id,
    u.username,
    u.email,
    u.role,
    COUNT(cr.id) as reports_submitted,
    COUNT(rsu.id) as status_updates_made,
    COUNT(rc.id) as comments_made,
    COUNT(rv.id) as votes_cast,
    u.last_login,
    u.created_at as user_since
FROM users u
LEFT JOIN civic_reports cr ON u.id = cr.user_id
LEFT JOIN report_status_updates rsu ON u.id = rsu.updated_by
LEFT JOIN report_comments rc ON u.id = rc.user_id
LEFT JOIN report_votes rv ON u.id = rv.user_id
WHERE u.is_active = TRUE
GROUP BY u.id, u.username, u.email, u.role, u.last_login, u.created_at;

-- View for recent activity feed
CREATE VIEW recent_activity AS
SELECT 
    'report' as activity_type,
    cr.id as item_id,
    cr.title as activity_title,
    CONCAT(u.first_name, ' ', u.last_name) as actor_name,
    'submitted a new report' as action_description,
    cr.created_at as activity_time
FROM civic_reports cr
JOIN users u ON cr.user_id = u.id
WHERE cr.created_at > CURRENT_TIMESTAMP - INTERVAL '7 days'

UNION ALL

SELECT 
    'status_update' as activity_type,
    rsu.report_id as item_id,
    cr.title as activity_title,
    CONCAT(u.first_name, ' ', u.last_name) as actor_name,
    CONCAT('changed status to ', rsu.new_status) as action_description,
    rsu.created_at as activity_time
FROM report_status_updates rsu
JOIN civic_reports cr ON rsu.report_id = cr.id
JOIN users u ON rsu.updated_by = u.id
WHERE rsu.created_at > CURRENT_TIMESTAMP - INTERVAL '7 days'

UNION ALL

SELECT 
    'comment' as activity_type,
    rc.report_id as item_id,
    cr.title as activity_title,
    CONCAT(u.first_name, ' ', u.last_name) as actor_name,
    'added a comment' as action_description,
    rc.created_at as activity_time
FROM report_comments rc
JOIN civic_reports cr ON rc.report_id = cr.id
JOIN users u ON rc.user_id = u.id
WHERE rc.created_at > CURRENT_TIMESTAMP - INTERVAL '7 days'
AND rc.is_internal = FALSE

ORDER BY activity_time DESC
LIMIT 50;

-- View for location-based report clustering
CREATE VIEW location_report_clusters AS
SELECT 
    ST_SnapToGrid(location_point, 0.001) as grid_location, -- Approximately 100m grid
    COUNT(*) as report_count,
    ic.name as primary_category,
    AVG(cr.priority_level) as avg_priority,
    COUNT(CASE WHEN cr.status NOT IN ('resolved', 'rejected') THEN 1 END) as active_count
FROM civic_reports cr
JOIN issue_types it ON cr.issue_type_id = it.id
JOIN issue_categories ic ON it.category_id = ic.id
WHERE cr.location_point IS NOT NULL
GROUP BY ST_SnapToGrid(location_point, 0.001), ic.name
HAVING COUNT(*) > 1
ORDER BY report_count DESC;
