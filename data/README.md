# Data

These datasets are deterministic synthetic data for a public portfolio artifact. They do not represent real clients, campaigns, source files, warehouse tables, Tableau reports, wiki pages, employees, or production systems.

The generator uses seed `4268` and models a database marketing operations environment where campaign processes run on daily or weekly schedules, input files must reconcile to warehouse loads, QC evidence must be reviewed before report release, and wiki documentation must stay current enough for repeatable execution.

## Files

- `campaign_processes.csv`: synthetic process catalog.
- `process_runs.csv`: scheduled run execution and DWH load metrics.
- `file_inputs.csv`: source file quality signals.
- `qc_results.csv`: QC check evidence by run.
- `report_reviews.csv`: client reporting review and release decisions.
- `wiki_updates.csv`: process documentation freshness.
- `automation_candidates.csv`: recurring manual steps that can be automated.
