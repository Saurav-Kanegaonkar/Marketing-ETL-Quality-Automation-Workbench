# Methodology

The artifact uses deterministic synthetic data generated with seed `4268`. The scoring model weights production reliability, data quality, reporting readiness, documentation health, and automation value.

## Priority score

The score combines late or failed runs, average lateness, average row-count variance, QC failure count, critical QC failures, held report count, wiki documentation gaps, expected automation value, and process criticality.

This is not a predictive model. It is an operational triage model that helps a programmer analyst decide what to review first and what evidence to attach before a report goes out.
