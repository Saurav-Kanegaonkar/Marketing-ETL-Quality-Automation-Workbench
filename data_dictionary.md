# Data Dictionary

| Table | Grain | Purpose |
|---|---|---|
| `campaign_processes.csv` | Campaign process | Process type, vertical, owner, cadence, criticality, expected volume, and business terminology. |
| `process_runs.csv` | Process run | Scheduler status, row counts, DWH rows loaded, completeness, duration, lateness, and restart count. |
| `file_inputs.csv` | Input file per run | Critical field coverage, missing required fields, duplicate key rate, and match rate. |
| `qc_results.csv` | QC check per run | Check result, severity, owner, and evidence note. |
| `report_reviews.csv` | Report review | Extract refresh status, metric tieout, stakeholder feedback, enhancement request, and release decision. |
| `wiki_updates.csv` | Wiki page | Documentation age, missing steps, owner, and update priority. |
| `automation_candidates.csv` | Automation idea | Manual step, weekly hours saved, defect reduction, effort, and suggested owner. |
| `analysis/outputs/run_exception_queue.csv` | Process | Ranked operating queue for production review. |
| `analysis/outputs/qc_control_matrix.csv` | QC check | Pass rate, critical failure count, evidence owner, and recommended control. |
| `analysis/outputs/client_report_handoff.csv` | Report | Release readiness and stakeholder review queue. |
| `analysis/outputs/documentation_automation_queue.csv` | Process | Wiki and automation prioritization queue. |
