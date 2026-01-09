-- Sample SQL Queries for PagerDuty Data Analysis
-- These queries help you get started analyzing your PagerDuty data in Databricks

-- =============================================================================
-- INCIDENTS ANALYSIS
-- =============================================================================

-- 1. Count incidents by status
SELECT 
  status,
  COUNT(*) as incident_count
FROM main.pagerduty.incidents
GROUP BY status
ORDER BY incident_count DESC;

-- 2. Incidents created in the last 7 days
SELECT 
  incident_number,
  title,
  status,
  urgency,
  created_at,
  service.name as service_name
FROM main.pagerduty.incidents
WHERE created_at >= CURRENT_DATE - INTERVAL 7 DAYS
ORDER BY created_at DESC;

-- 3. High urgency incidents that are still open
SELECT 
  incident_number,
  title,
  status,
  created_at,
  service.name as service_name,
  DATEDIFF(CURRENT_DATE, DATE(created_at)) as days_open
FROM main.pagerduty.incidents
WHERE urgency = 'high'
  AND status IN ('triggered', 'acknowledged')
ORDER BY created_at ASC;

-- 4. Average time to acknowledge incidents (by service)
SELECT 
  service.name as service_name,
  COUNT(*) as incident_count,
  AVG(DATEDIFF(updated_at, created_at)) as avg_days_to_acknowledge
FROM main.pagerduty.incidents
WHERE status = 'acknowledged'
GROUP BY service.name
ORDER BY avg_days_to_acknowledge DESC;

-- 5. Incidents by day of week
SELECT 
  DAYOFWEEK(created_at) as day_of_week,
  CASE DAYOFWEEK(created_at)
    WHEN 1 THEN 'Sunday'
    WHEN 2 THEN 'Monday'
    WHEN 3 THEN 'Tuesday'
    WHEN 4 THEN 'Wednesday'
    WHEN 5 THEN 'Thursday'
    WHEN 6 THEN 'Friday'
    WHEN 7 THEN 'Saturday'
  END as day_name,
  COUNT(*) as incident_count
FROM main.pagerduty.incidents
GROUP BY DAYOFWEEK(created_at)
ORDER BY day_of_week;

-- 6. Incidents by hour of day
SELECT 
  HOUR(created_at) as hour,
  COUNT(*) as incident_count
FROM main.pagerduty.incidents
GROUP BY HOUR(created_at)
ORDER BY hour;

-- 7. Top 10 services by incident count
SELECT 
  service.name as service_name,
  service.id as service_id,
  COUNT(*) as incident_count
FROM main.pagerduty.incidents
GROUP BY service.name, service.id
ORDER BY incident_count DESC
LIMIT 10;

-- 8. Incident resolution time analysis
SELECT 
  service.name as service_name,
  COUNT(*) as resolved_count,
  AVG(DATEDIFF(updated_at, created_at)) as avg_days_to_resolve,
  MIN(DATEDIFF(updated_at, created_at)) as min_days_to_resolve,
  MAX(DATEDIFF(updated_at, created_at)) as max_days_to_resolve
FROM main.pagerduty.incidents
WHERE status = 'resolved'
GROUP BY service.name
ORDER BY avg_days_to_resolve DESC;

-- 9. Incidents trend over time (last 30 days)
SELECT 
  DATE(created_at) as incident_date,
  COUNT(*) as incident_count,
  SUM(CASE WHEN urgency = 'high' THEN 1 ELSE 0 END) as high_urgency_count
FROM main.pagerduty.incidents
WHERE created_at >= CURRENT_DATE - INTERVAL 30 DAYS
GROUP BY DATE(created_at)
ORDER BY incident_date;

-- 10. Incidents with multiple assignments
SELECT 
  incident_number,
  title,
  status,
  SIZE(assignments) as assignment_count,
  service.name as service_name
FROM main.pagerduty.incidents
WHERE SIZE(assignments) > 1
ORDER BY assignment_count DESC;

-- =============================================================================
-- USERS ANALYSIS
-- =============================================================================

-- 11. List all users with their roles
SELECT 
  name,
  email,
  role,
  job_title,
  time_zone
FROM main.pagerduty.users
ORDER BY name;

-- 12. Users by role
SELECT 
  role,
  COUNT(*) as user_count
FROM main.pagerduty.users
GROUP BY role
ORDER BY user_count DESC;

-- 13. Users with team membership
SELECT 
  name,
  email,
  SIZE(teams) as team_count
FROM main.pagerduty.users
WHERE SIZE(teams) > 0
ORDER BY team_count DESC;

-- =============================================================================
-- SERVICES ANALYSIS
-- =============================================================================

-- 14. List all active services
SELECT 
  name,
  description,
  status,
  created_at
FROM main.pagerduty.services
WHERE status = 'active'
ORDER BY name;

-- 15. Services by status
SELECT 
  status,
  COUNT(*) as service_count
FROM main.pagerduty.services
GROUP BY status;

-- 16. Services with their incident counts
SELECT 
  s.name as service_name,
  s.status,
  COUNT(i.id) as incident_count
FROM main.pagerduty.services s
LEFT JOIN main.pagerduty.incidents i ON s.id = i.service.id
GROUP BY s.name, s.status
ORDER BY incident_count DESC;

-- =============================================================================
-- SCHEDULES AND ONCALLS ANALYSIS
-- =============================================================================

-- 17. List all schedules
SELECT 
  name,
  description,
  time_zone,
  SIZE(users) as user_count
FROM main.pagerduty.schedules
ORDER BY name;

-- 18. Current on-call assignments
SELECT 
  user.name as user_name,
  schedule.name as schedule_name,
  escalation_policy.name as policy_name,
  escalation_level,
  start,
  end
FROM main.pagerduty.oncalls
WHERE start <= CURRENT_TIMESTAMP
  AND end >= CURRENT_TIMESTAMP
ORDER BY escalation_level, schedule.name;

-- 19. Upcoming on-call shifts
SELECT 
  user.name as user_name,
  schedule.name as schedule_name,
  start,
  end,
  DATEDIFF(start, CURRENT_TIMESTAMP) as days_until_start
FROM main.pagerduty.oncalls
WHERE start > CURRENT_TIMESTAMP
ORDER BY start
LIMIT 20;

-- =============================================================================
-- ESCALATION POLICIES ANALYSIS
-- =============================================================================

-- 20. List escalation policies with service count
SELECT 
  ep.name as policy_name,
  ep.description,
  ep.num_loops,
  SIZE(ep.services) as service_count
FROM main.pagerduty.escalation_policies ep
ORDER BY service_count DESC;

-- =============================================================================
-- LOG ENTRIES ANALYSIS
-- =============================================================================

-- 21. Recent log entries
SELECT 
  type,
  created_at,
  incident.id as incident_id,
  user.name as user_name
FROM main.pagerduty.log_entries
ORDER BY created_at DESC
LIMIT 100;

-- 22. Log entry types distribution
SELECT 
  type,
  COUNT(*) as entry_count
FROM main.pagerduty.log_entries
GROUP BY type
ORDER BY entry_count DESC;

-- 23. User activity from log entries
SELECT 
  user.name as user_name,
  COUNT(*) as action_count,
  MIN(created_at) as first_action,
  MAX(created_at) as last_action
FROM main.pagerduty.log_entries
WHERE user.name IS NOT NULL
GROUP BY user.name
ORDER BY action_count DESC;

-- =============================================================================
-- TEAMS ANALYSIS
-- =============================================================================

-- 24. List all teams
SELECT 
  name,
  description,
  default_role
FROM main.pagerduty.teams
ORDER BY name;

-- =============================================================================
-- CROSS-TABLE ANALYSIS
-- =============================================================================

-- 25. Service health dashboard
SELECT 
  s.name as service_name,
  COUNT(DISTINCT i.id) as total_incidents,
  SUM(CASE WHEN i.status = 'triggered' THEN 1 ELSE 0 END) as triggered_count,
  SUM(CASE WHEN i.status = 'acknowledged' THEN 1 ELSE 0 END) as acknowledged_count,
  SUM(CASE WHEN i.status = 'resolved' THEN 1 ELSE 0 END) as resolved_count,
  SUM(CASE WHEN i.urgency = 'high' THEN 1 ELSE 0 END) as high_urgency_count,
  AVG(CASE WHEN i.status = 'resolved' 
    THEN DATEDIFF(i.updated_at, i.created_at) 
    ELSE NULL END) as avg_resolution_days
FROM main.pagerduty.services s
LEFT JOIN main.pagerduty.incidents i ON s.id = i.service.id
WHERE i.created_at >= CURRENT_DATE - INTERVAL 30 DAYS
GROUP BY s.name
ORDER BY total_incidents DESC;

-- 26. User incident workload
SELECT 
  u.name as user_name,
  u.email,
  COUNT(DISTINCT i.id) as assigned_incidents,
  SUM(CASE WHEN i.status IN ('triggered', 'acknowledged') THEN 1 ELSE 0 END) as open_incidents,
  SUM(CASE WHEN i.urgency = 'high' THEN 1 ELSE 0 END) as high_urgency_incidents
FROM main.pagerduty.users u
LEFT JOIN main.pagerduty.incidents i ON u.id IN (
  SELECT a.user.id FROM (SELECT EXPLODE(i.assignments) as a FROM main.pagerduty.incidents)
)
WHERE i.created_at >= CURRENT_DATE - INTERVAL 30 DAYS
GROUP BY u.name, u.email
ORDER BY assigned_incidents DESC;

-- 27. Weekly incident summary
SELECT 
  DATE_TRUNC('week', created_at) as week_start,
  COUNT(*) as total_incidents,
  SUM(CASE WHEN urgency = 'high' THEN 1 ELSE 0 END) as high_urgency,
  SUM(CASE WHEN status = 'resolved' THEN 1 ELSE 0 END) as resolved,
  AVG(CASE WHEN status = 'resolved' 
    THEN DATEDIFF(updated_at, created_at) 
    ELSE NULL END) as avg_resolution_days
FROM main.pagerduty.incidents
WHERE created_at >= CURRENT_DATE - INTERVAL 90 DAYS
GROUP BY DATE_TRUNC('week', created_at)
ORDER BY week_start DESC;

-- 28. Incident response time by escalation policy
SELECT 
  ep.name as policy_name,
  COUNT(DISTINCT i.id) as incident_count,
  AVG(DATEDIFF(i.updated_at, i.created_at)) as avg_response_days
FROM main.pagerduty.escalation_policies ep
LEFT JOIN main.pagerduty.incidents i ON ep.id = i.escalation_policy.id
WHERE i.created_at >= CURRENT_DATE - INTERVAL 30 DAYS
GROUP BY ep.name
ORDER BY avg_response_days DESC;

-- =============================================================================
-- ALERTING QUERIES (for monitoring)
-- =============================================================================

-- 29. Incidents open longer than 24 hours
SELECT 
  incident_number,
  title,
  status,
  urgency,
  created_at,
  DATEDIFF(CURRENT_TIMESTAMP, created_at) as hours_open,
  service.name as service_name
FROM main.pagerduty.incidents
WHERE status IN ('triggered', 'acknowledged')
  AND created_at < CURRENT_TIMESTAMP - INTERVAL 24 HOURS
ORDER BY created_at ASC;

-- 30. Services with high incident rate (last 7 days)
SELECT 
  service.name as service_name,
  COUNT(*) as incident_count,
  COUNT(*) / 7.0 as incidents_per_day
FROM main.pagerduty.incidents
WHERE created_at >= CURRENT_DATE - INTERVAL 7 DAYS
GROUP BY service.name
HAVING COUNT(*) > 10
ORDER BY incident_count DESC;

-- =============================================================================
-- NOTES
-- =============================================================================
-- 
-- Remember to:
-- 1. Replace 'main.pagerduty' with your actual catalog.schema
-- 2. Adjust date ranges based on your data volume
-- 3. Add WHERE clauses to filter by specific services, users, etc.
-- 4. Create views for frequently used queries
-- 5. Set up scheduled queries for regular reports
-- 6. Build dashboards using these queries in Databricks SQL
--
-- =============================================================================

