-- SQL checks mirror the synthetic CSV outputs in this public portfolio artifact.

-- 1. Monitor scheduled process execution and lateness.
SELECT
  process_id,
  COUNT(*) AS runs_reviewed,
  SUM(CASE WHEN status <> 'Complete' THEN 1 ELSE 0 END) AS late_or_failed_runs,
  AVG(lateness_minutes) AS avg_lateness_minutes
FROM process_runs
GROUP BY process_id
ORDER BY late_or_failed_runs DESC, avg_lateness_minutes DESC;

-- 2. Review DWH load completeness before downstream report release.
SELECT
  run_id,
  process_id,
  expected_rows,
  actual_rows,
  dwh_rows_loaded,
  completeness_pct
FROM process_runs
WHERE completeness_pct < 99.1
ORDER BY completeness_pct ASC;

-- 3. Find QC checks that should block report release.
SELECT
  run_id,
  process_id,
  check_name,
  severity,
  evidence_note
FROM qc_results
WHERE passed = 'No'
  AND severity IN ('High', 'Critical')
ORDER BY severity DESC, process_id;

-- 4. Prepare the client report handoff queue.
SELECT
  report_id,
  process_id,
  tableau_extract_status,
  metric_tieout_status,
  stakeholder_feedback,
  minor_enhancement,
  release_decision
FROM report_reviews
WHERE release_decision <> 'Release'
ORDER BY release_decision, process_id;

-- 5. Identify process documentation that needs update before more automation.
SELECT
  w.process_id,
  w.wiki_page,
  w.last_updated_days,
  w.missing_steps,
  a.manual_step,
  a.hours_saved_weekly,
  a.implementation_effort
FROM wiki_updates w
JOIN automation_candidates a
  ON w.process_id = a.process_id
WHERE w.missing_steps >= 3
   OR w.last_updated_days >= 45
ORDER BY w.missing_steps DESC, w.last_updated_days DESC;
