import csv
import json
import math
import random
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
ANALYSIS = ROOT / "analysis"
OUTPUTS = ANALYSIS / "outputs"
DOC_IMAGES = ROOT / "docs" / "images"
SEED = 4268


def write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n")


def pct(value):
    return round(value, 1)


def money(value):
    return f"${value:,.0f}"


def risk_band(score):
    if score >= 78:
        return "Escalate"
    if score >= 62:
        return "Watch"
    return "Healthy"


def main():
    random.seed(SEED)
    DATA.mkdir(exist_ok=True)
    ANALYSIS.mkdir(exist_ok=True)
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    DOC_IMAGES.mkdir(parents=True, exist_ok=True)

    for stale in [
        DATA / "entities.csv",
        DATA / "daily_metrics.csv",
        DATA / "source_events.csv",
        DATA / "recommended_actions.csv",
        OUTPUTS / "priority_queue.csv",
    ]:
        if stale.exists():
            stale.unlink()

    verticals = ["Financial Services", "Insurance", "Telecom", "Travel and Leisure"]
    process_types = ["Prospect file intake", "Trigger append", "Audience build", "DWH load", "Client report"]
    owners = ["Campaign Ops", "Data Processing", "Analytics", "Reporting", "Client Success"]

    processes = []
    for idx in range(1, 19):
        process_type = process_types[(idx - 1) % len(process_types)]
        vertical = verticals[(idx + 1) % len(verticals)]
        base_volume = random.randint(42000, 420000)
        criticality = random.choice(["Standard", "High", "High", "Mission Critical"])
        processes.append(
            {
                "process_id": f"MKP{idx:03d}",
                "campaign_program": f"{vertical} lifecycle program {idx:02d}",
                "process_type": process_type,
                "client_vertical": vertical,
                "owner_team": owners[idx % len(owners)],
                "scheduled_frequency": random.choice(["Daily", "Daily", "Weekly", "Twice weekly"]),
                "criticality": criticality,
                "expected_input_rows": base_volume,
                "business_term": random.choice(
                    ["response lift", "net new households", "renewal propensity", "offer eligibility", "matchback attribution"]
                ),
            }
        )

    start = date(2026, 4, 20)
    process_runs = []
    file_inputs = []
    qc_results = []
    report_reviews = []
    wiki_updates = []
    automation_candidates = []

    for process in processes:
        process_bias = random.uniform(-5, 8)
        for day_offset in range(20):
            run_date = start + timedelta(days=day_offset)
            if process["scheduled_frequency"] == "Weekly" and run_date.weekday() not in [1]:
                continue
            if process["scheduled_frequency"] == "Twice weekly" and run_date.weekday() not in [1, 4]:
                continue

            run_id = f"RUN-{process['process_id']}-{run_date.strftime('%Y%m%d')}"
            lateness = max(0, random.gauss(18 + process_bias * 2, 22))
            if process["criticality"] == "Mission Critical":
                lateness += random.choice([0, 0, 14, 22])
            status = "Complete"
            if lateness > 75 or random.random() < 0.035:
                status = random.choice(["Late Complete", "Failed"])
            elif lateness > 42:
                status = "Late Complete"

            expected = int(process["expected_input_rows"])
            actual = max(0, int(random.gauss(expected, expected * random.uniform(0.012, 0.065))))
            row_variance_pct = pct(((actual - expected) / expected) * 100)
            dwh_rows_loaded = int(actual * random.uniform(0.988, 1.002))
            completeness_pct = pct(min(100, (dwh_rows_loaded / actual) * 100 if actual else 0))
            duration_minutes = pct(max(8, random.gauss(34, 11) + expected / 40000))
            scheduler = random.choice(["Control-M", "SQL Agent", "Autosys", "Airflow"])
            restart_count = 0 if status == "Complete" else random.choice([1, 1, 2])
            process_runs.append(
                {
                    "run_id": run_id,
                    "run_date": run_date.isoformat(),
                    "process_id": process["process_id"],
                    "scheduler": scheduler,
                    "status": status,
                    "expected_rows": expected,
                    "actual_rows": actual,
                    "row_variance_pct": row_variance_pct,
                    "dwh_rows_loaded": dwh_rows_loaded,
                    "completeness_pct": completeness_pct,
                    "duration_minutes": duration_minutes,
                    "lateness_minutes": pct(lateness),
                    "restart_count": restart_count,
                }
            )

            for file_idx, file_name in enumerate(["customer_seed", "suppression", "offer_history"]):
                missing_required = random.randint(0, 5)
                if abs(row_variance_pct) > 4 or status == "Failed":
                    missing_required += random.randint(3, 18)
                file_inputs.append(
                    {
                        "file_input_id": f"FILE-{run_id}-{file_idx + 1}",
                        "run_id": run_id,
                        "process_id": process["process_id"],
                        "file_name": f"{file_name}_{process['process_id']}.csv",
                        "field_count": random.randint(18, 64),
                        "critical_field_count": random.randint(4, 12),
                        "missing_required_fields": missing_required,
                        "duplicate_key_pct": pct(max(0, random.gauss(0.45, 0.38))),
                        "match_rate_pct": pct(min(99.8, max(72, random.gauss(91.5, 4.2) - missing_required * 0.25))),
                    }
                )

            checks = [
                ("row_count_reconciliation", abs(row_variance_pct) <= 3.5),
                ("critical_field_presence", random.random() > 0.08 and status != "Failed"),
                ("dedupe_key_uniqueness", random.random() > 0.11),
                ("dwh_load_completeness", completeness_pct >= 99.1),
                ("suppression_logic_review", random.random() > 0.07),
                ("report_metric_tieout", random.random() > 0.1 and status != "Failed"),
            ]
            for check_name, passed in checks:
                severity = "None" if passed else random.choice(["Medium", "High", "High", "Critical"])
                qc_results.append(
                    {
                        "qc_id": f"QC-{run_id}-{check_name}",
                        "run_id": run_id,
                        "process_id": process["process_id"],
                        "check_name": check_name,
                        "passed": "Yes" if passed else "No",
                        "severity": severity,
                        "owner": random.choice(["Programmer Analyst", "SQL Developer", "Reporting Analyst"]),
                        "evidence_note": "Passed threshold" if passed else random.choice(
                            [
                                "Investigate source file variance",
                                "Confirm business rule before report release",
                                "Rerun DWH load and capture tieout",
                                "Update wiki with exception handling step",
                            ]
                        ),
                    }
                )

            if process["process_type"] == "Client report" or random.random() < 0.34:
                qc_blockers = sum(
                    1
                    for row in qc_results[-6:]
                    if row["passed"] == "No" and row["severity"] in ["High", "Critical"]
                )
                report_reviews.append(
                    {
                        "report_id": f"RPT-{run_id}",
                        "run_id": run_id,
                        "process_id": process["process_id"],
                        "report_name": f"{process['client_vertical']} campaign performance workbook",
                        "tableau_extract_status": "Refreshed" if status != "Failed" else "Blocked",
                        "metric_tieout_status": "Pass" if qc_blockers == 0 else "Needs review",
                        "stakeholder_feedback": random.choice(
                            ["Ready for client send", "Clarify suppression count", "Add notes on match rate", "Hold for QC fix"]
                        ),
                        "minor_enhancement": random.choice(
                            ["Add campaign filter", "Rename KPI label", "Add prior-week variance", "No change"]
                        ),
                        "release_decision": "Hold" if qc_blockers else random.choice(["Release", "Release", "Internal review"]),
                    }
                )

        wiki_age = random.randint(6, 94)
        wiki_updates.append(
            {
                "doc_id": f"DOC-{process['process_id']}",
                "process_id": process["process_id"],
                "wiki_page": f"{process['process_type']} SOP for {process['client_vertical']}",
                "last_updated_days": wiki_age,
                "missing_steps": random.randint(0, 5) + (2 if wiki_age > 60 else 0),
                "owner": process["owner_team"],
                "update_priority": "High" if wiki_age > 45 else random.choice(["Medium", "Low"]),
            }
        )
        automation_candidates.append(
            {
                "automation_id": f"AUTO-{process['process_id']}",
                "process_id": process["process_id"],
                "manual_step": random.choice(
                    [
                        "Copy QC exceptions into status email",
                        "Compare row counts across input and DWH tables",
                        "Refresh Tableau extract and save evidence",
                        "Summarize report review notes for stakeholders",
                    ]
                ),
                "hours_saved_weekly": pct(random.uniform(1.5, 7.5)),
                "defect_reduction_pct": pct(random.uniform(8, 34)),
                "implementation_effort": random.choice(["Low", "Medium", "Medium", "High"]),
                "suggested_owner": random.choice(["Programmer Analyst", "SQL Developer", "Reporting Analyst"]),
            }
        )

    write_csv(DATA / "campaign_processes.csv", processes, list(processes[0].keys()))
    write_csv(DATA / "process_runs.csv", process_runs, list(process_runs[0].keys()))
    write_csv(DATA / "file_inputs.csv", file_inputs, list(file_inputs[0].keys()))
    write_csv(DATA / "qc_results.csv", qc_results, list(qc_results[0].keys()))
    write_csv(DATA / "report_reviews.csv", report_reviews, list(report_reviews[0].keys()))
    write_csv(DATA / "wiki_updates.csv", wiki_updates, list(wiki_updates[0].keys()))
    write_csv(DATA / "automation_candidates.csv", automation_candidates, list(automation_candidates[0].keys()))

    run_by_process = defaultdict(list)
    qc_by_process = defaultdict(list)
    report_by_process = defaultdict(list)
    doc_by_process = {}
    auto_by_process = {}
    for row in process_runs:
        run_by_process[row["process_id"]].append(row)
    for row in qc_results:
        qc_by_process[row["process_id"]].append(row)
    for row in report_reviews:
        report_by_process[row["process_id"]].append(row)
    for row in wiki_updates:
        doc_by_process[row["process_id"]] = row
    for row in automation_candidates:
        auto_by_process[row["process_id"]] = row

    queue = []
    for process in processes:
        pid = process["process_id"]
        runs = run_by_process[pid]
        qcs = qc_by_process[pid]
        reports = report_by_process[pid]
        total_runs = len(runs)
        failed_or_late = sum(1 for row in runs if row["status"] != "Complete")
        avg_lateness = sum(float(row["lateness_minutes"]) for row in runs) / total_runs
        avg_variance = sum(abs(float(row["row_variance_pct"])) for row in runs) / total_runs
        qc_failures = sum(1 for row in qcs if row["passed"] == "No")
        critical_failures = sum(1 for row in qcs if row["severity"] == "Critical")
        hold_reports = sum(1 for row in reports if row["release_decision"] == "Hold")
        doc_gap = int(doc_by_process[pid]["missing_steps"]) * 4 + int(doc_by_process[pid]["last_updated_days"]) / 6
        auto_value = float(auto_by_process[pid]["hours_saved_weekly"]) * 2
        criticality_weight = {"Standard": 4, "High": 9, "Mission Critical": 15}[process["criticality"]]
        score = (
            failed_or_late * 7
            + avg_lateness * 0.35
            + avg_variance * 4.2
            + qc_failures * 2.4
            + critical_failures * 8
            + hold_reports * 6
            + doc_gap
            + auto_value
            + criticality_weight
        )
        queue.append(
            {
                "process_id": pid,
                "campaign_program": process["campaign_program"],
                "process_type": process["process_type"],
                "owner_team": process["owner_team"],
                "criticality": process["criticality"],
                "runs_reviewed": total_runs,
                "late_or_failed_runs": failed_or_late,
                "qc_failures": qc_failures,
                "critical_qc_failures": critical_failures,
                "held_reports": hold_reports,
                "avg_row_variance_pct": pct(avg_variance),
                "avg_lateness_minutes": pct(avg_lateness),
                "wiki_missing_steps": doc_by_process[pid]["missing_steps"],
                "automation_hours_saved_weekly": auto_by_process[pid]["hours_saved_weekly"],
                "priority_score": pct(score),
                "risk_band": risk_band(score),
                "next_action": next_action(score, qc_failures, hold_reports, int(doc_by_process[pid]["missing_steps"])),
            }
        )

    queue = sorted(queue, key=lambda row: float(row["priority_score"]), reverse=True)
    write_csv(OUTPUTS / "run_exception_queue.csv", queue, list(queue[0].keys()))

    qc_matrix = []
    for check_name in sorted({row["check_name"] for row in qc_results}):
        rows = [row for row in qc_results if row["check_name"] == check_name]
        fail_count = sum(1 for row in rows if row["passed"] == "No")
        critical_count = sum(1 for row in rows if row["severity"] == "Critical")
        qc_matrix.append(
            {
                "check_name": check_name,
                "runs_checked": len(rows),
                "fail_count": fail_count,
                "critical_count": critical_count,
                "pass_rate_pct": pct((len(rows) - fail_count) / len(rows) * 100),
                "evidence_owner": "Programmer Analyst",
                "recommended_control": control_recommendation(check_name, fail_count, critical_count),
            }
        )
    write_csv(OUTPUTS / "qc_control_matrix.csv", qc_matrix, list(qc_matrix[0].keys()))

    handoff = sorted(
        report_reviews,
        key=lambda row: (row["release_decision"] == "Hold", row["metric_tieout_status"] == "Needs review"),
        reverse=True,
    )
    write_csv(OUTPUTS / "client_report_handoff.csv", handoff, list(handoff[0].keys()))

    doc_auto = []
    for process in processes:
        pid = process["process_id"]
        doc = doc_by_process[pid]
        auto = auto_by_process[pid]
        doc_auto.append(
            {
                "process_id": pid,
                "wiki_page": doc["wiki_page"],
                "last_updated_days": doc["last_updated_days"],
                "missing_steps": doc["missing_steps"],
                "manual_step": auto["manual_step"],
                "hours_saved_weekly": auto["hours_saved_weekly"],
                "defect_reduction_pct": auto["defect_reduction_pct"],
                "implementation_effort": auto["implementation_effort"],
                "queue_note": doc_queue_note(doc, auto),
            }
        )
    doc_auto = sorted(doc_auto, key=lambda row: (int(row["missing_steps"]), float(row["hours_saved_weekly"])), reverse=True)
    write_csv(OUTPUTS / "documentation_automation_queue.csv", doc_auto, list(doc_auto[0].keys()))

    summary = {
        "process_count": len(processes),
        "run_count": len(process_runs),
        "file_input_count": len(file_inputs),
        "qc_check_count": len(qc_results),
        "report_review_count": len(report_reviews),
        "wiki_page_count": len(wiki_updates),
        "automation_candidate_count": len(automation_candidates),
        "late_or_failed_runs": sum(1 for row in process_runs if row["status"] != "Complete"),
        "qc_failure_count": sum(1 for row in qc_results if row["passed"] == "No"),
        "held_report_count": sum(1 for row in report_reviews if row["release_decision"] == "Hold"),
        "total_hours_saved_weekly": pct(sum(float(row["hours_saved_weekly"]) for row in automation_candidates)),
        "top_process": queue[0]["campaign_program"],
        "top_score": queue[0]["priority_score"],
    }
    write_text(OUTPUTS / "summary.json", json.dumps(summary, indent=2))

    app_payload = build_app_payload(summary, processes, process_runs, qc_matrix, queue, handoff, doc_auto)
    write_text(OUTPUTS / "app_payload.json", json.dumps(app_payload, indent=2))
    write_docs(summary, queue, qc_matrix, handoff, doc_auto)

    print(f"Generated {summary['run_count']} process runs, {summary['qc_check_count']} QC checks, and {len(queue)} ranked process records.")
    print(f"Top queue item: {summary['top_process']} with score {summary['top_score']}.")


def next_action(score, qc_failures, hold_reports, missing_steps):
    if hold_reports:
        return "Hold report release until metric tieout and DWH evidence are attached."
    if qc_failures >= 9:
        return "Run QC drilldown and document root cause before the next scheduled job."
    if missing_steps >= 4:
        return "Update the wiki runbook with exception handling and restart steps."
    if score >= 62:
        return "Add to weekly watchlist and automate the recurring row-count check."
    return "Keep in normal monitoring cadence."


def control_recommendation(check_name, fail_count, critical_count):
    if critical_count:
        return f"Add mandatory sign-off for {check_name} before report release."
    if fail_count > 12:
        return f"Convert {check_name} into a scheduled exception report."
    return f"Keep {check_name} in the standard QC evidence pack."


def doc_queue_note(doc, auto):
    if int(doc["missing_steps"]) >= 4:
        return "Runbook gap is high, refresh documentation before automating."
    if float(auto["hours_saved_weekly"]) >= 5:
        return "Good automation candidate after current QC evidence is stable."
    return "Maintain in normal documentation review cadence."


def build_app_payload(summary, processes, process_runs, qc_matrix, queue, handoff, doc_auto):
    run_status_counts = defaultdict(int)
    scheduler_counts = defaultdict(int)
    for row in process_runs:
        run_status_counts[row["status"]] += 1
        scheduler_counts[row["scheduler"]] += 1

    return {
        "summary": summary,
        "kpis": [
            {"label": "Process runs monitored", "value": f"{summary['run_count']}", "detail": "scheduled jobs"},
            {"label": "Late or failed runs", "value": f"{summary['late_or_failed_runs']}", "detail": "need review"},
            {"label": "QC failures found", "value": f"{summary['qc_failure_count']}", "detail": "evidence items"},
            {"label": "Weekly automation value", "value": f"{summary['total_hours_saved_weekly']} hrs", "detail": "candidate savings"},
        ],
        "runStatusCounts": dict(run_status_counts),
        "schedulerCounts": dict(scheduler_counts),
        "topQueue": queue[:8],
        "qcMatrix": qc_matrix,
        "reportHandoff": handoff[:10],
        "docAutomation": doc_auto[:9],
        "processExamples": processes[:6],
    }


def write_docs(summary, queue, qc_matrix, handoff, doc_auto):
    readme = f"""
# Marketing ETL Quality Automation Workbench

An interactive portfolio artifact for a database marketing operations team that needs scheduled campaign processes, warehouse updates, QC reports, Tableau-style reporting, and process documentation to stay trustworthy before client reporting goes out.

## What this project is

This workbench models the weekly operating rhythm of a Programmer Analyst supporting marketing analytics production work. It turns scheduled process runs, campaign input files, ETL QC checks, report review notes, wiki updates, and automation candidates into a practical quality-control queue.

The project is intentionally not just a dashboard. It shows how an analyst can monitor existing process execution, review QC evidence, verify DWH load completeness, prepare client report handoffs, and document repeatable process steps.

## Screenshots

![Production run command center](docs/images/command-center.png)

The command center ranks campaign processes by late runs, row-count variance, QC failures, held reports, documentation gaps, and automation value.

![ETL QC control matrix](docs/images/qc-matrix.png)

The QC matrix groups recurring checks such as row-count reconciliation, critical field presence, DWH load completeness, suppression logic, and report metric tieout.

![Report handoff queue](docs/images/report-handoff.png)

The report handoff surface shows Tableau-style refresh status, metric tieout status, stakeholder feedback, release decisions, and minor enhancement requests.

![Documentation and automation board](docs/images/documentation-automation.png)

The documentation board connects stale wiki pages and missing runbook steps to automation candidates that can reduce manual QC work.

## Data sources

All data is deterministic synthetic data generated by `scripts/score_operating_data.py` with seed `{SEED}`. It is modeled on common database marketing operations patterns, not on any private client, employer, or production system.

- `campaign_processes.csv`: 18 synthetic campaign process records across prospect file intake, trigger append, audience build, DWH load, and client reporting.
- `process_runs.csv`: {summary['run_count']} scheduled run records with scheduler, status, expected rows, actual rows, DWH rows loaded, completeness, duration, lateness, and restart count.
- `file_inputs.csv`: {summary['file_input_count']} campaign input file records with critical fields, missing required fields, duplicate keys, and match rate.
- `qc_results.csv`: {summary['qc_check_count']} QC evidence records covering row-count reconciliation, critical field presence, dedupe uniqueness, DWH completeness, suppression logic, and report metric tieout.
- `report_reviews.csv`: {summary['report_review_count']} client reporting review records with extract refresh status, metric tieout, feedback, enhancement requests, and release decision.
- `wiki_updates.csv`: 18 process documentation records with page age, missing steps, owner, and update priority.
- `automation_candidates.csv`: 18 automation ideas with weekly hours saved, estimated defect reduction, effort, and owner.

The synthetic distributions use process criticality, expected row volume, scheduler cadence, row-count variance, lateness, and QC failure rates to create realistic operating pressure. Higher criticality processes have more penalty weight in the priority score. Failed or late runs increase QC risk, report hold risk, and documentation urgency.

## Analysis outputs

- `analysis/outputs/run_exception_queue.csv`: ranked operating queue for daily review.
- `analysis/outputs/qc_control_matrix.csv`: grouped QC check performance and recommended controls.
- `analysis/outputs/client_report_handoff.csv`: report release and stakeholder feedback queue.
- `analysis/outputs/documentation_automation_queue.csv`: wiki freshness and automation prioritization queue.
- `analysis/sql_checks.sql`: SQL examples for process monitoring, QC review, DWH completeness, report handoff, and documentation upkeep.

## Role connection

This artifact demonstrates the work behind a marketing analytics Programmer Analyst role: SQL-driven QC, scheduled process monitoring, DWH load verification, report generation support, stakeholder-ready review notes, careful documentation, and practical automation of repeated production tasks.

## Scope

This is a public static portfolio artifact with reproducible synthetic data and transparent scoring logic. It does not connect to live schedulers, data warehouses, Tableau Server, Outlook, client systems, production scripts, wiki software, or private campaign data. It shows how the operating workflow can be structured, scored, documented, and explained.

## Run locally

```bash
npm run analyze
npm run start
```
"""
    write_text(ROOT / "README.md", readme)

    data_readme = f"""
# Data

These datasets are deterministic synthetic data for a public portfolio artifact. They do not represent real clients, campaigns, source files, warehouse tables, Tableau reports, wiki pages, employees, or production systems.

The generator uses seed `{SEED}` and models a database marketing operations environment where campaign processes run on daily or weekly schedules, input files must reconcile to warehouse loads, QC evidence must be reviewed before report release, and wiki documentation must stay current enough for repeatable execution.

## Files

- `campaign_processes.csv`: synthetic process catalog.
- `process_runs.csv`: scheduled run execution and DWH load metrics.
- `file_inputs.csv`: source file quality signals.
- `qc_results.csv`: QC check evidence by run.
- `report_reviews.csv`: client reporting review and release decisions.
- `wiki_updates.csv`: process documentation freshness.
- `automation_candidates.csv`: recurring manual steps that can be automated.
"""
    write_text(DATA / "README.md", data_readme)

    dictionary = """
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
"""
    write_text(ROOT / "data_dictionary.md", dictionary)

    findings = f"""
# Executive Findings

## What I analyzed

I generated and scored {summary['run_count']} scheduled process runs, {summary['file_input_count']} file input records, {summary['qc_check_count']} QC checks, {summary['report_review_count']} report reviews, 18 wiki records, and 18 automation candidates for a synthetic database marketing operations environment.

## Findings

- The highest-priority process is `{queue[0]['campaign_program']}` with a priority score of {queue[0]['priority_score']}.
- The top queue item combines {queue[0]['late_or_failed_runs']} late or failed runs, {queue[0]['qc_failures']} QC failures, {queue[0]['held_reports']} held reports, and {queue[0]['wiki_missing_steps']} missing wiki steps.
- The QC control with the lowest pass rate is `{min(qc_matrix, key=lambda row: float(row['pass_rate_pct']))['check_name']}`, which should be reviewed before report release decisions are automated.
- The report handoff queue contains {summary['held_report_count']} held report decisions that need metric tieout or DWH evidence before external delivery.
- The automation backlog estimates {summary['total_hours_saved_weekly']} weekly hours saved if recurring row-count comparison, QC summaries, Tableau refresh evidence, and stakeholder notes are automated.

## Recommendation

Use the run exception queue as the daily operating artifact, use the QC matrix as the evidence pack, and use the documentation automation board to reduce repeated manual review work without hiding control failures.
"""
    write_text(ANALYSIS / "executive_findings.md", findings)

    plan = """
# Analysis Plan

1. Build a synthetic process catalog that reflects database marketing campaign operations.
2. Generate scheduled process runs with row counts, DWH load completeness, duration, lateness, and restart behavior.
3. Generate source file and QC evidence that mirrors critical campaign-processing controls.
4. Score each process using late or failed runs, QC failures, critical failures, report holds, row variance, documentation gaps, and automation value.
5. Produce operating outputs for run monitoring, QC control review, report handoff, and wiki automation prioritization.
6. Render the outputs into a static, interview-ready artifact with clear scope and reproducible data.
"""
    write_text(ANALYSIS / "analysis_plan.md", plan)

    methodology = f"""
# Methodology

The artifact uses deterministic synthetic data generated with seed `{SEED}`. The scoring model weights production reliability, data quality, reporting readiness, documentation health, and automation value.

## Priority score

The score combines late or failed runs, average lateness, average row-count variance, QC failure count, critical QC failures, held report count, wiki documentation gaps, expected automation value, and process criticality.

This is not a predictive model. It is an operational triage model that helps a programmer analyst decide what to review first and what evidence to attach before a report goes out.
"""
    write_text(ANALYSIS / "methodology.md", methodology)

    sql = """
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
"""
    write_text(ANALYSIS / "sql_checks.sql", sql)

    status = """
# Status

- Status: upgraded through the Portfolio Artifact Upgrade Workflow.
- Safe to link as a database marketing ETL QC, reporting operations, and documentation automation portfolio artifact after changes are pushed.
"""
    write_text(ROOT / "STATUS.md", status)


if __name__ == "__main__":
    main()
