-- Sample Data for Smart Civic Issue Reporting System
-- This file contains example seed data for testing and development

-- Insert sample users (citizens and admins)
INSERT INTO users (username, email, password_hash, first_name, last_name, phone_number, role, email_verified) VALUES
('john_citizen', 'john.doe@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6SAWjpwFfq', 'John', 'Doe', '+1234567890', 'citizen', TRUE),
('jane_admin', 'jane.admin@city.gov', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6SAWjpwFfq', 'Jane', 'Smith', '+1234567891', 'admin', TRUE),
('mike_citizen', 'mike.wilson@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6SAWjpwFfq', 'Mike', 'Wilson', '+1234567892', 'citizen', TRUE),
('sarah_moderator', 'sarah.jones@city.gov', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6SAWjpwFfq', 'Sarah', 'Jones', '+1234567893', 'moderator', TRUE),
('alex_citizen', 'alex.brown@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6SAWjpwFfq', 'Alex', 'Brown', '+1234567894', 'citizen', TRUE);

-- Insert departments
INSERT INTO departments (name, description, contact_email, contact_phone, head_official) VALUES
('Public Works Department', 'Responsible for road maintenance, infrastructure, and public utilities', 'publicworks@city.gov', '+1-555-0101', 'Robert Johnson'),
('Sanitation Department', 'Handles waste management, garbage collection, and cleanliness', 'sanitation@city.gov', '+1-555-0102', 'Maria Garcia'),
('Parks and Recreation', 'Maintains parks, recreational facilities, and green spaces', 'parks@city.gov', '+1-555-0103', 'David Lee'),
('Traffic Management', 'Manages traffic signals, signs, and road safety', 'traffic@city.gov', '+1-555-0104', 'Lisa Thompson'),
('Water Department', 'Handles water supply, drainage, and water-related issues', 'water@city.gov', '+1-555-0105', 'James Wilson');

-- Insert issue categories
INSERT INTO issue_categories (name, description, icon_url, color_code) VALUES
('Road Infrastructure', 'Issues related to roads, sidewalks, and street infrastructure', '/icons/road.svg', '#FF6B35'),
('Sanitation & Waste', 'Garbage collection, littering, and cleanliness issues', '/icons/waste.svg', '#4CAF50'),
('Public Safety', 'Safety concerns, lighting, and security issues', '/icons/safety.svg', '#F44336'),
('Water & Drainage', 'Water supply, leakage, flooding, and drainage problems', '/icons/water.svg', '#2196F3'),
('Parks & Environment', 'Parks maintenance, trees, and environmental concerns', '/icons/park.svg', '#8BC34A'),
('Traffic & Transportation', 'Traffic signals, parking, and transportation issues', '/icons/traffic.svg', '#FF9800'),
('Public Utilities', 'Electricity, streetlights, and utility-related problems', '/icons/utilities.svg', '#9C27B0');

-- Insert issue types
INSERT INTO issue_types (category_id, name, description, priority_level, estimated_resolution_days) VALUES
-- Road Infrastructure
(1, 'Pothole', 'Road surface damage requiring repair', 4, 7),
(1, 'Broken Sidewalk', 'Damaged or cracked sidewalks', 3, 14),
(1, 'Road Crack', 'Cracks in road surface', 2, 21),
(1, 'Missing Manhole Cover', 'Dangerous missing or damaged manhole covers', 5, 1),

-- Sanitation & Waste
(2, 'Overflowing Garbage Bin', 'Public garbage bins that are overflowing', 3, 2),
(2, 'Illegal Dumping', 'Illegal waste disposal in public areas', 4, 3),
(2, 'Missed Garbage Collection', 'Scheduled garbage collection was missed', 3, 1),
(2, 'Littering', 'Public areas with excessive litter', 2, 5),

-- Public Safety
(3, 'Broken Street Light', 'Non-functioning street lighting', 4, 5),
(3, 'Vandalism', 'Property damage due to vandalism', 3, 10),
(3, 'Unsafe Structure', 'Buildings or structures posing safety risks', 5, 3),

-- Water & Drainage
(4, 'Water Leak', 'Pipe leaks or water wastage', 4, 3),
(4, 'Blocked Drain', 'Drainage system blockages', 4, 5),
(4, 'Flooding', 'Water accumulation in public areas', 5, 1),
(4, 'No Water Supply', 'Areas without water supply', 5, 2),

-- Parks & Environment
(5, 'Damaged Park Equipment', 'Broken playground or park facilities', 3, 14),
(5, 'Tree Maintenance', 'Trees requiring pruning or removal', 2, 21),
(5, 'Park Cleanliness', 'Parks requiring cleaning or maintenance', 2, 7),

-- Traffic & Transportation
(6, 'Broken Traffic Light', 'Malfunctioning traffic signals', 5, 2),
(6, 'Missing Road Sign', 'Missing or damaged road signage', 4, 7),
(6, 'Illegal Parking', 'Vehicles parked in restricted areas', 2, 1),

-- Public Utilities
(7, 'Power Outage', 'Electrical supply interruptions', 5, 1),
(7, 'Damaged Utility Pole', 'Damaged electrical or utility poles', 4, 7);

-- Link issue types to departments
INSERT INTO issue_type_departments (issue_type_id, department_id, is_primary) VALUES
-- Road Infrastructure -> Public Works
(1, 1, TRUE), (2, 1, TRUE), (3, 1, TRUE), (4, 1, TRUE),
-- Sanitation -> Sanitation Department
(5, 2, TRUE), (6, 2, TRUE), (7, 2, TRUE), (8, 2, TRUE),
-- Public Safety -> Public Works (for street lights), Parks for structures
(9, 1, TRUE), (10, 3, FALSE), (11, 1, TRUE),
-- Water & Drainage -> Water Department
(12, 5, TRUE), (13, 5, TRUE), (14, 5, TRUE), (15, 5, TRUE),
-- Parks -> Parks and Recreation
(16, 3, TRUE), (17, 3, TRUE), (18, 3, TRUE),
-- Traffic -> Traffic Management
(19, 4, TRUE), (20, 4, TRUE), (21, 4, TRUE),
-- Utilities -> Public Works
(22, 1, TRUE), (23, 1, TRUE);

-- Insert sample civic reports
INSERT INTO civic_reports (user_id, issue_type_id, title, description, location_point, location_address, photo_urls, status, priority_level) VALUES
(1, 1, 'Large pothole on Main Street', 'There is a very large pothole on Main Street near the intersection with Oak Avenue. It''s causing damage to vehicles and is dangerous for cyclists.', 
 ST_GeogFromText('POINT(-74.0059 40.7128)'), '123 Main Street, New York, NY', 
 ARRAY['https://storage.example.com/reports/pothole_001.jpg', 'https://storage.example.com/reports/pothole_002.jpg'], 
 'acknowledged', 4),

(3, 5, 'Overflowing garbage bin in Central Park', 'The garbage bin near the central fountain in Central Park has been overflowing for several days. It''s attracting pests and creating an unpleasant smell.', 
 ST_GeogFromText('POINT(-73.9665 40.7812)'), 'Central Park, Near Central Fountain, New York, NY', 
 ARRAY['https://storage.example.com/reports/garbage_001.jpg'], 
 'in_progress', 3),

(1, 9, 'Broken street light on Elm Street', 'The street light on Elm Street between 5th and 6th Avenue has been out for over a week. The area is very dark at night and feels unsafe.', 
 ST_GeogFromText('POINT(-74.0020 40.7180)'), '567 Elm Street, New York, NY', 
 ARRAY['https://storage.example.com/reports/streetlight_001.jpg'], 
 'reported', 4),

(5, 12, 'Water leak on Broadway', 'There appears to be a significant water leak on Broadway near Times Square. Water is flowing into the street and creating a puddle.', 
 ST_GeogFromText('POINT(-73.9857 40.7589)'), 'Broadway near Times Square, New York, NY', 
 ARRAY['https://storage.example.com/reports/waterleak_001.jpg', 'https://storage.example.com/reports/waterleak_002.jpg'], 
 'acknowledged', 4),

(3, 16, 'Broken swing in Riverside Park', 'One of the swings in the children''s playground area of Riverside Park is broken and potentially dangerous.', 
 ST_GeogFromText('POINT(-73.9441 40.8176)'), 'Riverside Park Playground, New York, NY', 
 ARRAY['https://storage.example.com/reports/swing_001.jpg'], 
 'resolved', 3);

-- Insert report status updates
INSERT INTO report_status_updates (report_id, previous_status, new_status, updated_by, notes) VALUES
(1, NULL, 'reported', 1, 'Initial report submitted'),
(1, 'reported', 'acknowledged', 2, 'Report reviewed and acknowledged by admin'),
(2, NULL, 'reported', 3, 'Initial report submitted'),
(2, 'reported', 'acknowledged', 2, 'Forwarded to sanitation department'),
(2, 'acknowledged', 'in_progress', 4, 'Sanitation team dispatched to location'),
(3, NULL, 'reported', 1, 'Initial report submitted'),
(4, NULL, 'reported', 5, 'Initial report submitted'),
(4, 'reported', 'acknowledged', 2, 'Water department notified'),
(5, NULL, 'reported', 3, 'Initial report submitted'),
(5, 'reported', 'in_progress', 4, 'Maintenance team assigned'),
(5, 'in_progress', 'resolved', 4, 'Swing repaired and tested for safety');

-- Insert report assignments
INSERT INTO report_assignments (report_id, assigned_to, assigned_by, department, deadline) VALUES
(1, 4, 2, 'Public Works Department', CURRENT_DATE + INTERVAL '7 days'),
(2, 4, 2, 'Sanitation Department', CURRENT_DATE + INTERVAL '2 days'),
(3, 4, 2, 'Public Works Department', CURRENT_DATE + INTERVAL '5 days'),
(4, 4, 2, 'Water Department', CURRENT_DATE + INTERVAL '3 days'),
(5, 4, 2, 'Parks and Recreation', CURRENT_DATE + INTERVAL '14 days');

-- Insert notifications
INSERT INTO notifications (user_id, report_id, type, title, message) VALUES
(1, 1, 'status_update', 'Report Acknowledged', 'Your pothole report on Main Street has been acknowledged and assigned to the Public Works Department.'),
(1, 3, 'status_update', 'Report Received', 'Thank you for reporting the broken street light on Elm Street. We will investigate this issue.'),
(3, 2, 'status_update', 'Work in Progress', 'The overflowing garbage bin you reported is now being addressed by our sanitation team.'),
(3, 5, 'status_update', 'Issue Resolved', 'The broken swing you reported in Riverside Park has been repaired. Thank you for helping keep our parks safe!'),
(5, 4, 'status_update', 'Report Acknowledged', 'Your water leak report on Broadway has been forwarded to the Water Department for immediate attention.');

-- Insert report comments
INSERT INTO report_comments (report_id, user_id, comment) VALUES
(1, 2, 'Thank you for this detailed report. We have forwarded this to our road maintenance crew.'),
(1, 1, 'Thank you for the quick response! When can I expect this to be fixed?'),
(2, 4, 'Our team will be there within 24 hours to empty the bin and clean the area.'),
(4, 2, 'This appears to be a major leak. We have marked this as high priority.'),
(5, 3, 'Great job on the quick repair! The playground is safe for children again.');

-- Insert report votes
INSERT INTO report_votes (report_id, user_id, vote_type) VALUES
(1, 3, 'upvote'),
(1, 5, 'upvote'),
(2, 1, 'upvote'),
(2, 5, 'upvote'),
(3, 3, 'upvote'),
(3, 5, 'upvote'),
(4, 1, 'upvote'),
(4, 3, 'upvote');

-- Update vote counts in civic_reports
UPDATE civic_reports SET upvotes = 2 WHERE id = 1;
UPDATE civic_reports SET upvotes = 2 WHERE id = 2;
UPDATE civic_reports SET upvotes = 2 WHERE id = 3;
UPDATE civic_reports SET upvotes = 2 WHERE id = 4;

-- Insert system settings
INSERT INTO system_settings (setting_key, setting_value, description) VALUES
('max_photo_upload_size', '10485760', 'Maximum photo upload size in bytes (10MB)'),
('max_voice_recording_duration', '300', 'Maximum voice recording duration in seconds (5 minutes)'),
('auto_assignment_enabled', 'true', 'Enable automatic assignment of reports to departments'),
('citizen_voting_enabled', 'true', 'Allow citizens to vote on reports'),
('anonymous_reporting_enabled', 'true', 'Allow anonymous report submission'),
('email_notifications_enabled', 'true', 'Enable email notifications'),
('push_notifications_enabled', 'true', 'Enable push notifications'),
('report_duplicate_threshold_meters', '100', 'Distance threshold for detecting duplicate reports');

-- Insert sample audit logs
INSERT INTO audit_logs (table_name, record_id, action, new_values, changed_by) VALUES
('civic_reports', 1, 'INSERT', '{"status": "reported", "title": "Large pothole on Main Street"}', 1),
('civic_reports', 1, 'UPDATE', '{"status": "acknowledged"}', 2),
('civic_reports', 2, 'INSERT', '{"status": "reported", "title": "Overflowing garbage bin in Central Park"}', 3),
('civic_reports', 5, 'UPDATE', '{"status": "resolved"}', 4);
