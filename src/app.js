const payloadUrl = "analysis/outputs/app_payload.json";

const state = {
  activeTab: "command",
  data: null,
};

const tabs = [
  { id: "command", label: "Command Center" },
  { id: "qc", label: "QC Matrix" },
  { id: "reports", label: "Report Handoff" },
  { id: "docs", label: "Docs and Automation" },
];

const formatNumber = (value) => Number(value).toLocaleString("en-US");

const scoreClass = (band) => {
  if (band === "Escalate") return "danger";
  if (band === "Watch") return "warn";
  return "good";
};

async function load() {
  const response = await fetch(payloadUrl);
  state.data = await response.json();
  render();
}

function render() {
  const root = document.querySelector("#app");
  root.innerHTML = `
    <header class="hero">
      <div class="hero-copy">
        <p class="eyebrow">Database marketing operations workbench</p>
        <h1>Marketing ETL Quality Automation Workbench</h1>
        <p class="lede">A production-quality review flow for scheduled campaign processes, DWH load checks, QC evidence, client report handoff, and wiki-ready documentation.</p>
      </div>
      <aside class="hero-panel" aria-label="Top priority">
        <span>Top priority</span>
        <strong>${state.data.summary.top_process}</strong>
        <p>Priority score ${state.data.summary.top_score}. Review the exception queue, attach QC evidence, then decide whether reporting can release.</p>
      </aside>
    </header>
    <section class="kpis" aria-label="Operating metrics">
      ${state.data.kpis.map(renderKpi).join("")}
    </section>
    <nav class="tabs" aria-label="Workbench surfaces">
      ${tabs.map(renderTab).join("")}
    </nav>
    ${renderActiveSurface()}
  `;

  document.querySelectorAll(".tab").forEach((button) => {
    button.addEventListener("click", () => {
      state.activeTab = button.dataset.tab;
      render();
    });
  });
}

function renderKpi(kpi) {
  return `
    <article>
      <span>${kpi.label}</span>
      <strong>${kpi.value}</strong>
      <em>${kpi.detail}</em>
    </article>
  `;
}

function renderTab(tab) {
  const active = tab.id === state.activeTab ? "active" : "";
  return `<button class="tab ${active}" type="button" data-tab="${tab.id}">${tab.label}</button>`;
}

function renderActiveSurface() {
  if (state.activeTab === "qc") return renderQcSurface();
  if (state.activeTab === "reports") return renderReportSurface();
  if (state.activeTab === "docs") return renderDocsSurface();
  return renderCommandSurface();
}

function renderCommandSurface() {
  const { topQueue, runStatusCounts, schedulerCounts } = state.data;
  return `
    <section class="surface command-surface" id="command-center">
      <div class="section-head">
        <div>
          <p class="eyebrow">Surface 01</p>
          <h2>Production Run Command Center</h2>
        </div>
        <p>Ranks process execution risk across late runs, row-count variance, QC failures, report holds, wiki gaps, and automation value.</p>
      </div>
      <div class="command-layout">
        <article class="panel table-panel">
          <table>
            <thead>
              <tr>
                <th>Process</th>
                <th>Type</th>
                <th>Risk</th>
                <th>QC</th>
                <th>Next action</th>
              </tr>
            </thead>
            <tbody>
              ${topQueue.map(renderQueueRow).join("")}
            </tbody>
          </table>
        </article>
        <aside class="panel stack">
          <h3>Run status mix</h3>
          ${renderBars(runStatusCounts)}
          <h3>Schedulers represented</h3>
          ${renderBars(schedulerCounts)}
        </aside>
      </div>
    </section>
  `;
}

function renderQueueRow(row) {
  return `
    <tr>
      <td>
        <strong>${row.campaign_program}</strong>
        <span>${row.process_id} · ${row.criticality}</span>
      </td>
      <td>${row.process_type}</td>
      <td><b class="pill ${scoreClass(row.risk_band)}">${row.risk_band}</b><small>${row.priority_score}</small></td>
      <td>${row.qc_failures} fails<br><small>${row.late_or_failed_runs} late or failed</small></td>
      <td>${row.next_action}</td>
    </tr>
  `;
}

function renderQcSurface() {
  return `
    <section class="surface qc-surface" id="qc-matrix">
      <div class="section-head">
        <div>
          <p class="eyebrow">Surface 02</p>
          <h2>ETL QC Control Matrix</h2>
        </div>
        <p>Groups the checks a programmer analyst would review before trusting the DWH update or reporting output.</p>
      </div>
      <div class="qc-grid">
        ${state.data.qcMatrix.map(renderQcCard).join("")}
      </div>
    </section>
  `;
}

function renderQcCard(row) {
  const pass = Number(row.pass_rate_pct);
  return `
    <article class="panel qc-card">
      <div>
        <span class="check-name">${row.check_name.replaceAll("_", " ")}</span>
        <strong>${row.pass_rate_pct}%</strong>
        <em>pass rate</em>
      </div>
      <div class="meter" aria-hidden="true"><i style="width:${pass}%"></i></div>
      <dl>
        <dt>Runs checked</dt><dd>${formatNumber(row.runs_checked)}</dd>
        <dt>Failures</dt><dd>${row.fail_count}</dd>
        <dt>Critical</dt><dd>${row.critical_count}</dd>
      </dl>
      <p>${row.recommended_control}</p>
    </article>
  `;
}

function renderReportSurface() {
  return `
    <section class="surface report-surface" id="report-handoff">
      <div class="section-head">
        <div>
          <p class="eyebrow">Surface 03</p>
          <h2>Client Report Handoff Queue</h2>
        </div>
        <p>Tracks extract refresh, metric tieout, stakeholder feedback, minor report enhancements, and release decision.</p>
      </div>
      <div class="report-list">
        ${state.data.reportHandoff.map(renderReportCard).join("")}
      </div>
    </section>
  `;
}

function renderReportCard(row) {
  const hold = row.release_decision === "Hold";
  return `
    <article class="panel report-card ${hold ? "hold" : ""}">
      <div class="report-top">
        <div>
          <strong>${row.report_name}</strong>
          <span>${row.process_id} · ${row.report_id}</span>
        </div>
        <b class="pill ${hold ? "danger" : "good"}">${row.release_decision}</b>
      </div>
      <dl>
        <dt>Extract</dt><dd>${row.tableau_extract_status}</dd>
        <dt>Tieout</dt><dd>${row.metric_tieout_status}</dd>
        <dt>Feedback</dt><dd>${row.stakeholder_feedback}</dd>
        <dt>Enhancement</dt><dd>${row.minor_enhancement}</dd>
      </dl>
    </article>
  `;
}

function renderDocsSurface() {
  return `
    <section class="surface docs-surface" id="documentation-automation">
      <div class="section-head">
        <div>
          <p class="eyebrow">Surface 04</p>
          <h2>Documentation and Automation Board</h2>
        </div>
        <p>Connects wiki freshness, missing steps, and repeated manual QC work into a defensible automation queue.</p>
      </div>
      <div class="doc-grid">
        ${state.data.docAutomation.map(renderDocCard).join("")}
      </div>
    </section>
  `;
}

function renderDocCard(row) {
  return `
    <article class="panel doc-card">
      <div class="doc-meta">
        <b>${row.process_id}</b>
        <span>${row.last_updated_days} days old</span>
      </div>
      <h3>${row.wiki_page}</h3>
      <p>${row.manual_step}</p>
      <dl>
        <dt>Missing steps</dt><dd>${row.missing_steps}</dd>
        <dt>Hours saved</dt><dd>${row.hours_saved_weekly}</dd>
        <dt>Defect reduction</dt><dd>${row.defect_reduction_pct}%</dd>
        <dt>Effort</dt><dd>${row.implementation_effort}</dd>
      </dl>
      <em>${row.queue_note}</em>
    </article>
  `;
}

function renderBars(counts) {
  const max = Math.max(...Object.values(counts));
  return `
    <div class="bars">
      ${Object.entries(counts)
        .map(([label, value]) => {
          const width = Math.max(8, (value / max) * 100);
          return `
            <div class="bar-row">
              <span>${label}</span>
              <div><i style="width:${width}%"></i></div>
              <b>${value}</b>
            </div>
          `;
        })
        .join("")}
    </div>
  `;
}

load();
