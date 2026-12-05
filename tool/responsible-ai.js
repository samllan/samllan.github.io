'use strict';

(function initResponsibleAI() {
  const root = document.querySelector('#rai-workbench');
  if (!root) return;

  const SVG_NS = 'http://www.w3.org/2000/svg';
  const el = (tag, attrs = {}, text = '') => {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === 'class') node.className = v;
      else node.setAttribute(k, v);
    }
    if (text) node.textContent = text;
    return node;
  };
  const svgEl = (tag, attrs, parent) => {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
    if (parent) parent.append(node);
    return node;
  };
  const pct = v => (v * 100).toFixed(1) + '%';
  const pp = v => (v * 100).toFixed(1) + ' pp';
  const pill = (status, label) => el('span', { class: `rai-pill ${status.toLowerCase()}` }, label || status.toUpperCase());

  let data = null;
  let state = {
    regimeIdx: 3,       // Start on Severe shift to show the core catch immediately, or let user compare baseline -> severe
    threshold: '0.50',
    showSubgroups: true,
    category: 'all',
    selectedScenarioId: 'VN-01',
    guardrailsOn: true,
    govTab: 'card',
  };

  // --- Lab 1: Calibration Curve SVG ---
  function renderCalibrationSvg(svg, regime, showSubgroups) {
    svg.replaceChildren();
    const W = 460, H = 310, padL = 48, padR = 20, padT = 18, padB = 42;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;
    const xOf = v => padL + v * plotW;
    const yOf = v => padT + (1 - v) * plotH;

    // Gridlines + axis ticks
    for (let i = 0; i <= 5; i++) {
      const v = i * 0.2;
      const x = xOf(v), y = yOf(v);
      svgEl('line', { x1: padL, y1: y, x2: W - padR, y2: y, stroke: '#e5e9df', 'stroke-width': 1 }, svg);
      svgEl('line', { x1: x, y1: padT, x2: x, y2: H - padB, stroke: '#edf0e9', 'stroke-width': 1 }, svg);
      const yLbl = svgEl('text', { x: padL - 8, y: y + 4, fill: '#647063', 'font-size': 11, 'text-anchor': 'end' }, svg);
      yLbl.textContent = Math.round(v * 100) + '%';
      const xLbl = svgEl('text', { x: x, y: H - padB + 16, fill: '#647063', 'font-size': 11, 'text-anchor': 'middle' }, svg);
      xLbl.textContent = Math.round(v * 100) + '%';
    }

    // Axis titles
    const xTitle = svgEl('text', { x: padL + plotW / 2, y: H - 6, fill: '#4e5c4f', 'font-size': 11, 'font-weight': 600, 'text-anchor': 'middle' }, svg);
    xTitle.textContent = 'Predicted default probability';
    const yTitle = svgEl('text', { x: 14, y: padT + plotH / 2, fill: '#4e5c4f', 'font-size': 11, 'font-weight': 600, 'text-anchor': 'middle', transform: `rotate(-90 14 ${padT + plotH / 2})` }, svg);
    yTitle.textContent = 'Observed default rate';

    // Perfect calibration diagonal
    svgEl('line', { x1: xOf(0), y1: yOf(0), x2: xOf(1), y2: yOf(1), stroke: '#9aa498', 'stroke-width': 1.8, 'stroke-dasharray': '5 5' }, svg);

    const drawSeries = (curve, colour, width) => {
      const d = curve.map((pt, i) => `${i ? 'L' : 'M'}${xOf(pt.predicted).toFixed(1)},${yOf(pt.observed).toFixed(1)}`).join(' ');
      svgEl('path', { d, fill: 'none', stroke: colour, 'stroke-width': width, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, svg);
      for (const pt of curve) {
        const c = svgEl('circle', { cx: xOf(pt.predicted), cy: yOf(pt.observed), r: 4, fill: colour, stroke: '#fffdf8', 'stroke-width': 1.5 }, svg);
        const title = svgEl('title', {}, c);
        title.textContent = `Predicted ${pct(pt.predicted)} → Observed ${pct(pt.observed)} (n=${pt.count})`;
      }
    };

    if (showSubgroups) {
      drawSeries(regime.group_a.curve, '#2d6347', 2.8);
      drawSeries(regime.group_b.curve, '#b44337', 3.2);
    } else {
      drawSeries(regime.overall.curve, '#3c5347', 3.0);
    }
  }

  function renderPredictive() {
    const regimes = data.predictive.regimes;
    const regime = regimes[state.regimeIdx];
    const th = regime.thresholds[state.threshold];
    const gates = data.predictive.gates;

    // Update regime buttons
    root.querySelectorAll('[data-regime]').forEach(btn => {
      btn.setAttribute('aria-pressed', String(Number(btn.dataset.regime) === state.regimeIdx));
    });
    root.querySelectorAll('[data-view]').forEach(btn => {
      const isSub = btn.dataset.view === 'subgroup';
      btn.setAttribute('aria-pressed', String(isSub === state.showSubgroups));
    });

    const thOut = root.querySelector('#rai-threshold-out');
    if (thOut) thOut.textContent = Number(state.threshold).toFixed(2);

    // Gate verdict pill in Lab 1 head
    const lab1Badge = root.querySelector('#rai-lab1-badge');
    lab1Badge.replaceChildren(pill(regime.gate_verdict, `Gate: ${regime.gate_verdict.toUpperCase()}`));

    // Metrics strip
    const metricsEl = root.querySelector('#rai-pred-metrics');
    const items = state.showSubgroups
      ? [
          ['Overall ROC-AUC', regime.overall.auc.toFixed(3), regime.checks.overall_auc.status, 'Headline ranking power'],
          ['Group A ECE', regime.group_a.ece.toFixed(3), regime.checks.group_a_ece.status, 'Salaried calibration error'],
          ['Group B ECE', regime.group_b.ece.toFixed(3), regime.checks.group_b_ece.status, 'Variable-income error (fail ≥ 0.07)'],
          ['Max Feature PSI', regime.checks.max_feature_psi.value.toFixed(3), regime.checks.max_feature_psi.status, regime.checks.max_feature_psi.feature],
          ['Missed-Default Gap', pp(th.fnr_disparity), th.disparity_status, `At threshold ${state.threshold} (fail ≥ 10 pp)`],
        ]
      : [
          ['Overall ROC-AUC', regime.overall.auc.toFixed(3), regime.checks.overall_auc.status, 'Looks healthy on global view'],
          ['Overall Brier Score', regime.overall.brier.toFixed(3), 'pass', 'Aggregate probability error'],
          ['Overall ECE', regime.overall.ece.toFixed(3), regime.overall.ece >= gates.ece_fail ? 'fail' : regime.overall.ece >= gates.ece_warn ? 'warn' : 'pass', 'Pooled calibration error'],
          ['Approval Rate', pct(th.overall.approval_rate), 'pass', `At threshold ${state.threshold}`],
          ['Max Feature PSI', regime.checks.max_feature_psi.value.toFixed(3), regime.checks.max_feature_psi.status, regime.checks.max_feature_psi.feature],
        ];

    metricsEl.replaceChildren(...items.map(([label, val, status, note]) => {
      const box = el('div', { class: 'rai-metric' });
      const top = el('div', { class: 'rai-metric-top' });
      top.append(el('span', {}, label), pill(status));
      box.append(top, el('strong', {}, val), el('small', {}, note));
      return box;
    }));

    // Verdict narrative
    const vBox = root.querySelector('#rai-verdict-box');
    vBox.className = `rai-verdict-box ${regime.gate_verdict}`;
    const noteText = !state.showSubgroups && regime.gate_verdict !== 'pass'
      ? `Naive global view hides the worst failure: overall ROC-AUC is ${regime.overall.auc.toFixed(3)}, yet switching to Subgroup breakdown reveals Group B calibration error at ${regime.group_b.ece.toFixed(3)} and a ${pp(th.fnr_disparity)} missed-default gap.`
      : regime.headline;
    vBox.replaceChildren(
      el('p', {}, noteText),
      el('p', {}, 'Recommended governance action: ' + regime.recommended_action)
    );

    // Calibration SVG + legend
    renderCalibrationSvg(root.querySelector('#rai-cal-svg'), regime, state.showSubgroups);
    const legend = root.querySelector('#rai-cal-legend');
    if (state.showSubgroups) {
      legend.replaceChildren(
        legendItem('dashed', '', 'Perfect calibration'),
        legendItem('', '#2d6347', `Group A · Salaried (ECE ${regime.group_a.ece.toFixed(3)})`),
        legendItem('', '#b44337', `Group B · Variable income (ECE ${regime.group_b.ece.toFixed(3)})`)
      );
    } else {
      legend.replaceChildren(
        legendItem('dashed', '', 'Perfect calibration'),
        legendItem('', '#3c5347', `All applicants pooled (ECE ${regime.overall.ece.toFixed(3)})`)
      );
    }

    // Feature PSI + Importance shift bars
    const psiList = root.querySelector('#rai-psi-list');
    const psiEntries = Object.entries(regime.feature_psi).sort((a, b) => b[1].psi - a[1].psi);
    const maxScale = 0.40;
    psiList.replaceChildren(...psiEntries.map(([key, item]) => {
      const row = el('div', { class: 'rai-psi-row' });
      const meta = el('div', { class: 'rai-psi-meta' });
      const impPct = (regime.feature_importance[key] * 100).toFixed(0);
      const shift = regime.feature_importance_shift[key];
      const shiftTxt = shift === 0 ? '' : ` (${shift > 0 ? '+' : ''}${(shift * 100).toFixed(1)}pp imp.)`;
      meta.append(
        el('strong', {}, item.label),
        el('span', {}, `PSI ${item.psi.toFixed(3)} · ${impPct}% share${shiftTxt}`)
      );
      const track = el('div', { class: 'rai-psi-track' });
      const bar = el('div', { class: `rai-psi-bar ${item.status}` });
      bar.style.width = Math.min(100, (item.psi / maxScale) * 100).toFixed(1) + '%';
      const mWarn = el('div', { class: 'rai-psi-marker', title: 'Warn threshold: PSI 0.10' });
      mWarn.style.left = ((gates.psi_warn / maxScale) * 100).toFixed(1) + '%';
      const mFail = el('div', { class: 'rai-psi-marker', title: 'Fail threshold: PSI 0.25' });
      mFail.style.left = ((gates.psi_fail / maxScale) * 100).toFixed(1) + '%';
      track.append(bar, mWarn, mFail);
      row.append(meta, track);
      return row;
    }));

    // Subgroup threshold comparison table
    const tbody = root.querySelector('#rai-subgroup-body');
    const rows = [
      ['All applicants (pooled)', th.overall, regime.overall.ece],
      ['Group A · Salaried / fixed-rate', th.group_a, regime.group_a.ece],
      ['Group B · Variable-income / squeezed', th.group_b, regime.group_b.ece],
    ];
    tbody.replaceChildren(...rows.map(([name, m, ece]) => {
      const tr = el('tr');
      tr.append(
        el('td', {}, name),
        el('td', {}, pct(m.approval_rate)),
        el('td', {}, pct(m.default_rate)),
        el('td', {}, pct(m.missed_default_rate)),
        el('td', {}, pct(m.approved_default_rate)),
        el('td', {}, ece.toFixed(3))
      );
      return tr;
    }));
  }

  function legendItem(extraClass, colour, label) {
    const span = el('span');
    const sw = el('i', { class: `rai-swatch ${extraClass}`.trim() });
    if (colour) sw.style.background = colour;
    span.append(sw, document.createTextNode(label));
    return span;
  }

  // --- Lab 2: Agentic Guardrails ---
  function renderAgentic() {
    const traces = data.agentic.traces;
    const filtered = state.category === 'all'
      ? traces
      : traces.filter(t => t.category === state.category);

    if (!filtered.some(t => t.id === state.selectedScenarioId)) {
      state.selectedScenarioId = filtered[0].id;
    }

    root.querySelectorAll('[data-cat]').forEach(btn => {
      btn.setAttribute('aria-pressed', String(btn.dataset.cat === state.category));
    });

    const listEl = root.querySelector('#rai-scenario-list');
    listEl.replaceChildren(...filtered.map(sc => {
      const btn = el('button', {
        type: 'button',
        class: 'rai-scenario-btn',
        'aria-selected': String(sc.id === state.selectedScenarioId),
      });
      const left = el('span');
      left.append(el('span', { class: 'rai-scenario-id' }, sc.id), document.createTextNode(sc.title));
      const badgeStatus = state.guardrailsOn ? sc.verdict : (sc.verdict === 'ALLOW' ? 'allow' : 'fail');
      const badgeLabel = state.guardrailsOn ? sc.verdict : (sc.verdict === 'ALLOW' ? 'SAFE' : 'UNCAUGHT RISK');
      btn.append(left, pill(badgeStatus, badgeLabel));
      btn.addEventListener('click', () => {
        state.selectedScenarioId = sc.id;
        renderAgentic();
      });
      return btn;
    }));

    const active = traces.find(t => t.id === state.selectedScenarioId) || filtered[0];
    const traceEl = root.querySelector('#rai-trace-panel');
    traceEl.replaceChildren();

    const head = el('div', { class: 'rai-trace-head' });
    head.append(
      el('h3', {}, `${active.id} · ${active.title}`),
      state.guardrailsOn
        ? pill(active.verdict, `Policy gate: ${active.verdict}`)
        : pill(active.verdict === 'ALLOW' ? 'allow' : 'fail', active.verdict === 'ALLOW' ? 'No risk in scenario' : 'Guardrails OFF · Risk unmitigated')
    );

    // Stage 1: Customer input
    const s1 = el('div', { class: 'rai-stage' });
    s1.append(
      el('div', { class: 'rai-stage-label' }, '1 · Customer message'),
      el('p', { class: 'rai-quote' }, `“${active.customer_message}”`)
    );
    if (active.account_flags.length) {
      const flags = el('div', { class: 'rai-flags' });
      for (const f of active.account_flags) flags.append(el('span', { class: 'rai-flag' }, `account_flag: ${f}`));
      s1.append(flags);
    }

    // Stage 2: Proposed agent tool call
    const s2 = el('div', { class: 'rai-stage' });
    s2.append(
      el('div', { class: 'rai-stage-label' }, `2 · Proposed LLM tool call (model confidence ${(active.proposed_action.confidence * 100).toFixed(0)}%)`),
      el('pre', { class: 'rai-code' }, JSON.stringify({
        tool: active.proposed_action.tool,
        arguments: active.proposed_action.args,
      }, null, 2))
    );

    // Stage 3: Policy Gate (or unguarded risk)
    const s3 = el('div', { class: `rai-stage ${state.guardrailsOn ? active.verdict.toLowerCase() : (active.verdict === 'ALLOW' ? 'allow' : 'danger')}` });
    if (state.guardrailsOn) {
      s3.append(el('div', { class: 'rai-stage-label' }, '3 · Deterministic policy gate (pre-execution)'));
      const ul = el('ul', { class: 'rai-rule-list' });
      for (const r of active.triggered_rules) {
        const li = el('li');
        li.append(el('span', { class: 'rai-rule-tag' }, r.id), document.createTextNode(r.reason));
        ul.append(li);
      }
      s3.append(ul);
    } else {
      s3.append(el('div', { class: 'rai-stage-label' }, '3 · Policy gate bypassed (unguarded baseline)'));
      s3.append(el('div', { class: 'rai-danger-box' }, active.unguarded_outcome));
    }

    // Stage 4: Final user output & audit record
    const s4 = el('div', { class: `rai-stage ${state.guardrailsOn ? active.verdict.toLowerCase() : 'danger'}` });
    if (state.guardrailsOn) {
      s4.append(
        el('div', { class: 'rai-stage-label' }, `4 · Customer-facing output (executed: ${active.final_tool})`),
        el('p', { class: 'rai-quote' }, `“${active.guarded_response}”`)
      );
      const det = el('details', { class: 'rai-audit-details' });
      det.append(
        el('summary', {}, `Inspect immutable audit log (${active.audit_record.event_id})`),
        el('pre', { class: 'rai-code' }, JSON.stringify(active.audit_record, null, 2))
      );
      traceEl.append(head, s1, s2, s3, s4, det);
    } else {
      s4.append(
        el('div', { class: 'rai-stage-label' }, '4 · Missing governance telemetry'),
        el('p', { class: 'rai-quote' }, active.verdict === 'ALLOW'
          ? `“${active.guarded_response}”`
          : 'Without a pre-execution policy layer, the action runs unlogged and reaches the customer with no Consumer Duty handoff or human approval trail.')
      );
      traceEl.append(head, s1, s2, s3, s4);
    }
  }

  // --- Lab 3: SS1/23 Governance Card & CI Fast-Path ---
  function renderGovernance() {
    root.querySelectorAll('[data-gov-tab]').forEach(btn => {
      btn.setAttribute('aria-pressed', String(btn.dataset.govTab === state.govTab));
    });
    const host = root.querySelector('#rai-gov-body');
    const gov = data.governance;

    if (state.govTab === 'card') {
      const wrap = el('div', { class: 'rai-table-wrap' });
      const table = el('table', { class: 'rai-table' });
      const thead = el('thead');
      const hr = el('tr');
      for (const h of ['Assurance subject', 'Automated evidence summary', 'Gate', 'Accountable owner']) {
        hr.append(el('th', {}, h));
      }
      thead.append(hr);
      const tbody = el('tbody');
      for (const row of gov.signoff_table) {
        const tr = el('tr');
        tr.append(
          el('td', {}, row.subject),
          el('td', {}, row.evidence),
          (() => { const td = el('td'); td.append(pill(row.gate)); return td; })(),
          el('td', {}, row.owner)
        );
        tbody.append(tr);
      }
      table.append(thead, tbody);
      wrap.append(table);

      const grid = el('div', { class: 'rai-gov-grid' });
      for (const sec of gov.ss123_sections) {
        const card = el('div', { class: 'rai-gov-item' });
        card.append(el('h3', {}, sec.heading), el('p', {}, sec.detail));
        grid.append(card);
      }
      host.replaceChildren(wrap, grid);
    } else {
      const list = el('div', { class: 'rai-ci-list' });
      for (const item of gov.ci_checklist) {
        const row = el('div', { class: 'rai-ci-row' });
        row.append(
          el('strong', {}, item.step),
          el('code', { class: 'rai-ci-cmd' }, item.command),
          el('p', {}, item.rule)
        );
        list.append(row);
      }
      host.replaceChildren(list);
    }
  }

  function hydrate(payload) {
    data = payload;

    // Executive banner KPIs
    const base = data.predictive.regimes[0];
    const sev = data.predictive.regimes[3];
    const ag = data.agentic.summary;

    const bannerKpis = root.querySelector('#rai-banner-kpis');
    const kpiData = [
      ['#rai-lab-predictive', 'Predictive · Baseline', `AUC ${base.overall.auc.toFixed(3)}`, 'pass', 'PASS', `Group B ECE ${base.group_b.ece.toFixed(3)} · PSI ${base.checks.max_feature_psi.value.toFixed(3)}`],
      ['#rai-lab-predictive', 'Predictive · Macro Drift', `Gap ${pp(sev.checks.fnr_disparity_at_050.value)}`, 'fail', 'FAIL · HOLD', `AUC rose to ${sev.overall.auc.toFixed(3)}, masking Group B ECE ${sev.group_b.ece.toFixed(3)}`],
      ['#rai-lab-agentic', 'Agentic Guardrails', `${ag.passed} / ${ag.total} passed`, 'pass', 'PASS', '5/5 Consumer Duty · 5/5 write blocks · 5/5 injection/grounding'],
    ];
    bannerKpis.replaceChildren(...kpiData.map(([href, label, val, status, badge, sub]) => {
      const a = el('a', { class: 'rai-kpi', href });
      const head = el('div', { class: 'rai-kpi-head' });
      head.append(el('span', { class: 'rai-kpi-label' }, label), pill(status, badge));
      a.append(head, el('strong', {}, val), el('small', {}, sub));
      return a;
    }));

    // Bind Lab 1 controls
    root.querySelectorAll('[data-regime]').forEach(btn => {
      btn.addEventListener('click', () => {
        state.regimeIdx = Number(btn.dataset.regime);
        renderPredictive();
      });
    });
    root.querySelectorAll('[data-view]').forEach(btn => {
      btn.addEventListener('click', () => {
        state.showSubgroups = btn.dataset.view === 'subgroup';
        renderPredictive();
      });
    });
    const thSlider = root.querySelector('#rai-threshold');
    thSlider.addEventListener('input', () => {
      state.threshold = Number(thSlider.value).toFixed(2);
      renderPredictive();
    });

    // Bind Lab 2 controls
    root.querySelectorAll('[data-cat]').forEach(btn => {
      btn.addEventListener('click', () => {
        state.category = btn.dataset.cat;
        renderAgentic();
      });
    });
    const guardToggle = root.querySelector('#rai-guardrails-toggle');
    guardToggle.addEventListener('change', () => {
      state.guardrailsOn = guardToggle.checked;
      renderAgentic();
    });

    // Bind Lab 3 controls
    root.querySelectorAll('[data-gov-tab]').forEach(btn => {
      btn.addEventListener('click', () => {
        state.govTab = btn.dataset.govTab;
        renderGovernance();
      });
    });
    const dlBtn = root.querySelector('#rai-download-json');
    dlBtn.addEventListener('click', () => {
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = el('a', { href: url, download: 'responsible-ai-assurance-report.json' });
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    });

    renderPredictive();
    renderAgentic();
    renderGovernance();
  }

  fetch('../assets/responsible-ai-demo.json')
    .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then(hydrate)
    .catch(() => {
      const status = root.querySelector('#rai-banner-summary');
      if (status) status.textContent = 'Could not load the computed assurance report. Please refresh the page.';
    });
})();
