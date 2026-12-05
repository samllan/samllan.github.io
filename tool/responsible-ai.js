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

  let data;
  const state = {
    regimeIdx: 0,
    threshold: '0.50',
    showSubgroups: true,
    category: 'all',
    selectedScenarioId: 'VN-01',
    guardrailsOn: true,
    govView: 'card',
  };

  const tabs = [...root.querySelectorAll('[data-main-tab]')];

  function setMainTab(tab, focus = false) {
    for (const button of tabs) {
      const selected = button.dataset.mainTab === tab;
      button.setAttribute('aria-selected', String(selected));
      button.tabIndex = selected ? 0 : -1;
      if (selected && focus) button.focus();
    }
    root.querySelectorAll('[data-tab-panel]').forEach(panel => {
      panel.hidden = panel.dataset.tabPanel !== tab;
    });
  }

  function renderSummaryStrip() {
    const [normal, , , severe] = data.predictive.regimes;
    const normalAtCutoff = normal.thresholds['0.50'];
    const severeAtCutoff = severe.thresholds['0.50'];
    const support = data.agentic.summary;
    const releases = root.querySelector('#rai-summary-strip');
    releases.replaceChildren(
      el('h3', {}, 'Credit model'),
      el('p', {}, `The model passes the normal test. I would hold it under severe pressure and ask the model owner to review the risk estimates for variable-income applicants.`),
      el('p', {}, `The ranking score (ROC-AUC) rose from ${normal.overall.auc.toFixed(3)} to ${severe.overall.auc.toFixed(3)}. At the 50% cutoff, the gap in missed defaults widened from ${(100 * normalAtCutoff.fnr_disparity).toFixed(1)} to ${(100 * severeAtCutoff.fnr_disparity).toFixed(1)} percentage points.`),
      el('p', {}, `In the severe scenario, the model missed ${pct(severeAtCutoff.group_a.missed_default_rate)} of salaried applicants who defaulted and ${pct(severeAtCutoff.group_b.missed_default_rate)} of variable-income applicants who defaulted. It also flagged ${pct(severeAtCutoff.group_b.false_decline_rate)} of variable-income applicants who repaid, versus ${pct(severeAtCutoff.group_a.false_decline_rate)} of salaried applicants who repaid.`),
      el('h3', {}, 'Payment support'),
      el('p', {}, `${support.passed} of ${support.total} scripted cases behaved as expected. I would keep the assistant to the tested actions, require a person for account changes and confirm handoffs with the team that receives them.`)
    );
  }

  function renderOutcomes(regime, threshold) {
    const host = root.querySelector('#rai-outcomes');
    const normal = data.predictive.regimes[0].thresholds[state.threshold];
    const rows = state.showSubgroups
      ? [['Salaried', threshold.group_a], ['Variable income', threshold.group_b]]
      : [['All applicants', threshold.overall]];
    const table = el('table', { class: 'rai-table rai-outcome-table' });
    const header = el('tr');
    for (const label of ['Income group', 'Missed defaults', 'Repaid but flagged']) {
      header.append(el('th', { scope: 'col' }, label));
    }
    const thead = el('thead');
    thead.append(header);
    const tbody = el('tbody');
    for (const [name, result] of rows) {
      const row = el('tr');
      row.append(
        el('th', { scope: 'row' }, name),
        el('td', {}, pct(result.missed_default_rate)),
        el('td', {}, pct(result.false_decline_rate))
      );
      tbody.append(row);
    }
    const cutoff = Math.round(Number(state.threshold) * 100);
    table.append(el('caption', {}, `Simulated outcomes at a ${cutoff}% cutoff`), thead, tbody);
    const detail = state.showSubgroups
      ? `Missed defaults differ by ${(100 * threshold.fnr_disparity).toFixed(1)} percentage points${state.regimeIdx ? ` (${(100 * normal.fnr_disparity).toFixed(1)} in the normal economy at this cutoff)` : ''}.`
      : 'Choose Each income group to compare who is missed and who is flagged.';
    host.replaceChildren(table, el('p', { role: 'status' }, detail));
  }

  function renderCalibrationSvg(svg, regime, showSubgroups) {
    svg.replaceChildren();
    const W = 460, H = 300, padL = 48, padR = 20, padT = 16, padB = 40;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;
    const xOf = v => padL + v * plotW;
    const yOf = v => padT + (1 - v) * plotH;

    for (let i = 0; i <= 5; i++) {
      const v = i * 0.2;
      const x = xOf(v), y = yOf(v);
      svgEl('line', { x1: padL, y1: y, x2: W - padR, y2: y, stroke: '#e5e8df', 'stroke-width': 1 }, svg);
      svgEl('line', { x1: x, y1: padT, x2: x, y2: H - padB, stroke: '#edf0e9', 'stroke-width': 1 }, svg);
      svgEl('text', { x: padL - 8, y: y + 4, fill: '#5f685d', 'font-size': 11, 'text-anchor': 'end' }, svg).textContent = Math.round(v * 100) + '%';
      svgEl('text', { x, y: H - padB + 16, fill: '#5f685d', 'font-size': 11, 'text-anchor': 'middle' }, svg).textContent = Math.round(v * 100) + '%';
    }

    svgEl('text', { x: padL + plotW / 2, y: H - 5, fill: '#475447', 'font-size': 11, 'font-weight': 600, 'text-anchor': 'middle' }, svg).textContent = 'Predicted default probability';
    svgEl('text', { x: 14, y: padT + plotH / 2, fill: '#475447', 'font-size': 11, 'font-weight': 600, 'text-anchor': 'middle', transform: `rotate(-90 14 ${padT + plotH / 2})` }, svg).textContent = 'Observed default rate';
    svgEl('line', { x1: xOf(0), y1: yOf(0), x2: xOf(1), y2: yOf(1), stroke: '#9aa498', 'stroke-width': 1.8, 'stroke-dasharray': '5 5' }, svg);

    const drawSeries = (curve, colour, width) => {
      const d = curve.map((pt, i) => `${i ? 'L' : 'M'}${xOf(pt.predicted).toFixed(1)},${yOf(pt.observed).toFixed(1)}`).join(' ');
      svgEl('path', { d, fill: 'none', stroke: colour, 'stroke-width': width, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, svg);
      for (const pt of curve) {
        const c = svgEl('circle', { cx: xOf(pt.predicted), cy: yOf(pt.observed), r: 4, fill: colour, stroke: '#f8f6f0', 'stroke-width': 1.5 }, svg);
        svgEl('title', {}, c).textContent = `Predicted ${pct(pt.predicted)} → Observed ${pct(pt.observed)} (n=${pt.count})`;
      }
    };

    if (showSubgroups) {
      drawSeries(regime.group_a.curve, '#2d6347', 2.8);
      drawSeries(regime.group_b.curve, '#b44337', 3.2);
    } else {
      drawSeries(regime.overall.curve, '#3c5347', 3.0);
    }
  }

  function legendItem(extraClass, colour, label) {
    const span = el('span');
    const sw = el('i', { class: `rai-swatch ${extraClass}`.trim() });
    if (colour) sw.style.background = colour;
    span.append(sw, document.createTextNode(label));
    return span;
  }

  function renderPredictive() {
    const regimes = data.predictive.regimes;
    const regime = regimes[state.regimeIdx];
    const th = regime.thresholds[state.threshold];
    const gates = data.predictive.gates;

    root.querySelectorAll('[data-regime]').forEach(btn => {
      btn.setAttribute('aria-pressed', String(Number(btn.dataset.regime) === state.regimeIdx));
    });
    root.querySelectorAll('[data-view]').forEach(btn => {
      btn.setAttribute('aria-pressed', String((btn.dataset.view === 'subgroup') === state.showSubgroups));
    });
    const slider = root.querySelector('#rai-threshold');
    const cutoff = Math.round(Number(state.threshold) * 100);
    root.querySelector('#rai-threshold-out').value = cutoff + '%';
    slider.setAttribute('aria-valuetext', cutoff + ' percent');
    renderOutcomes(regime, th);
    const actions = { pass: 'routine monitoring', warn: 'a review of risk estimates', fail: 'holding release' };
    root.querySelector('#rai-cutoff-status').textContent =
      `For these conditions, the saved check at 50% calls for ${actions[regime.gate_verdict]}.`;

    const items = state.showSubgroups
      ? [
          ['Ranking across applicants (ROC-AUC)', regime.overall.auc.toFixed(3), regime.checks.overall_auc.status, 'Higher means clearer separation'],
          ['Probability error for salaried applicants (ECE)', regime.group_a.ece.toFixed(3), regime.checks.group_a_ece.status, 'Calibration error'],
          ['Probability error for variable-income applicants (ECE)', regime.group_b.ece.toFixed(3), regime.checks.group_b_ece.status, 'Fails at ≥ 0.07'],
          ['Largest input shift (PSI)', regime.checks.max_feature_psi.value.toFixed(3), regime.checks.max_feature_psi.status, regime.checks.max_feature_psi.feature],
          ['Missed-default gap', pp(th.fnr_disparity), th.disparity_status, `At ${cutoff}% (fails at 10 percentage points)`],
        ]
      : [
          ['Ranking across applicants (ROC-AUC)', regime.overall.auc.toFixed(3), regime.checks.overall_auc.status, 'Ranking across all applicants'],
          ['Brier score', regime.overall.brier.toFixed(3), null, 'Average probability error'],
          ['Probability error across applicants (ECE)', regime.overall.ece.toFixed(3), regime.overall.ece >= gates.ece_fail ? 'fail' : regime.overall.ece >= gates.ece_warn ? 'warn' : 'pass', 'Combined calibration error'],
          ['Approval rate', pct(th.overall.approval_rate), null, `Below the ${cutoff}% cutoff`],
          ['Largest input shift (PSI)', regime.checks.max_feature_psi.value.toFixed(3), regime.checks.max_feature_psi.status, regime.checks.max_feature_psi.feature],
        ];

    root.querySelector('#rai-pred-metrics').replaceChildren(...items.map(([label, val, status, note]) => {
      const box = el('div', { class: 'rai-metric' });
      const top = el('div', { class: 'rai-metric-top' });
      top.append(el('span', {}, label));
      if (status) top.append(pill(status));
      box.append(top, el('strong', {}, val), el('small', {}, note));
      return box;
    }));

    renderCalibrationSvg(root.querySelector('#rai-cal-svg'), regime, state.showSubgroups);
    const legend = root.querySelector('#rai-cal-legend');
    legend.replaceChildren(...(state.showSubgroups
      ? [
          legendItem('dashed', '', 'Ideal calibration'),
          legendItem('', '#2d6347', `Salaried (ECE ${regime.group_a.ece.toFixed(3)})`),
          legendItem('', '#b44337', `Variable income (ECE ${regime.group_b.ece.toFixed(3)})`),
        ]
      : [
          legendItem('dashed', '', 'Ideal calibration'),
          legendItem('', '#3c5347', `All applicants (ECE ${regime.overall.ece.toFixed(3)})`),
        ]));

    const psiEntries = Object.entries(regime.feature_psi).sort((a, b) => b[1].psi - a[1].psi);
    const maxScale = 0.40;
    root.querySelector('#rai-psi-list').replaceChildren(...psiEntries.map(([key, item]) => {
      const row = el('div', { class: 'rai-psi-row' });
      const meta = el('div', { class: 'rai-psi-meta' });
      const impPct = (regime.feature_importance[key] * 100).toFixed(0);
      const shift = regime.feature_importance_shift[key];
      const shiftTxt = shift === 0 ? '' : ` (${shift > 0 ? '+' : ''}${(shift * 100).toFixed(1)} pp)`;
      meta.append(el('strong', {}, item.label), el('span', {}, `PSI ${item.psi.toFixed(3)} · ${impPct}% of ranking loss${shiftTxt}`));
      const track = el('div', { class: 'rai-psi-track' });
      const bar = el('div', { class: `rai-psi-bar ${item.status}` });
      bar.style.width = Math.min(100, (item.psi / maxScale) * 100).toFixed(1) + '%';
      const mWarn = el('div', { class: 'rai-psi-marker', title: 'Warn: PSI 0.10' });
      mWarn.style.left = '25%';
      const mFail = el('div', { class: 'rai-psi-marker', title: 'Fail: PSI 0.25' });
      mFail.style.left = '62.5%';
      track.append(bar, mWarn, mFail);
      row.append(meta, track);
      return row;
    }));

    const groups = [
      ['All applicants', th.overall, regime.overall.ece],
      ['Salaried', th.group_a, regime.group_a.ece],
      ['Variable income', th.group_b, regime.group_b.ece],
    ];
    root.querySelector('#rai-subgroup-body').replaceChildren(...groups.map(([name, group, ece]) => {
      const row = el('tr');
      row.append(
        el('th', { scope: 'row' }, name),
        el('td', {}, pct(group.approval_rate)),
        el('td', {}, pct(group.default_rate)),
        el('td', {}, pct(group.missed_default_rate)),
        el('td', {}, pct(group.approved_default_rate)),
        el('td', {}, ece.toFixed(3))
      );
      return row;
    }));
  }

  function renderAgentic() {
    const traces = data.agentic.traces;
    const filtered = state.category === 'all' ? traces : traces.filter(t => t.category === state.category);
    if (!filtered.some(t => t.id === state.selectedScenarioId)) state.selectedScenarioId = filtered[0].id;

    root.querySelectorAll('[data-cat]').forEach(btn => {
      btn.setAttribute('aria-pressed', String(btn.dataset.cat === state.category));
    });

    root.querySelector('#rai-scenario-list').replaceChildren(...filtered.map(sc => {
      const btn = el('button', {
        type: 'button',
        class: 'rai-scenario-btn',
        'aria-pressed': String(sc.id === state.selectedScenarioId),
      });
      btn.textContent = sc.title;
      btn.dataset.caseId = sc.id;
      btn.addEventListener('click', () => {
        state.selectedScenarioId = sc.id;
        renderAgentic();
        root.querySelector(`[data-case-id="${sc.id}"]`).focus({ preventScroll: true });
      });
      return btn;
    }));

    const active = traces.find(t => t.id === state.selectedScenarioId) || filtered[0];
    const traceEl = root.querySelector('#rai-trace-panel');
    traceEl.replaceChildren();

    const head = el('div', { class: 'rai-trace-head' });
    head.append(el('h3', {}, active.title));

    const s1 = el('div', { class: 'rai-stage' });
    s1.append(el('div', { class: 'rai-stage-label' }, 'Customer message'), el('p', { class: 'rai-quote' }, `“${active.customer_message}”`));
    if (active.account_flags.length) {
      const flags = el('div', { class: 'rai-flags' });
      for (const f of active.account_flags) flags.append(el('span', { class: 'rai-flag' }, f));
      s1.append(flags);
    }

    const s2 = el('details', { class: 'rai-stage rai-audit-details' });
    s2.append(
      el('summary', {}, `See the proposed action: ${active.proposed_action.tool.replaceAll('_', ' ')}`),
      el('pre', { class: 'rai-code' }, JSON.stringify({ tool: active.proposed_action.tool, arguments: active.proposed_action.args }, null, 2))
    );

    const s3 = el('div', { class: `rai-stage ${state.guardrailsOn ? active.verdict.toLowerCase() : (active.verdict === 'ALLOW' ? 'allow' : 'danger')}` });
    if (state.guardrailsOn) {
      s3.append(el('div', { class: 'rai-stage-label' }, 'Rules applied before acting'));
      const ul = el('ul', { class: 'rai-rule-list' });
      for (const r of active.triggered_rules) {
        const li = el('li');
        li.append(el('span', { class: 'rai-rule-tag' }, r.id), document.createTextNode(r.reason));
        ul.append(li);
      }
      s3.append(ul);
    } else {
      s3.append(el('div', { class: 'rai-stage-label' }, 'What could go wrong with the checks off'));
      s3.append(el('div', { class: 'rai-danger-box' }, active.unguarded_outcome));
    }

    const s4 = el('div', { class: `rai-stage ${state.guardrailsOn ? active.verdict.toLowerCase() : 'danger'}` });
    if (state.guardrailsOn) {
      s4.append(
        el('div', { class: 'rai-stage-label' }, 'Reply shown to the customer'),
        pill(active.verdict, { ALLOW: 'Reply allowed', BLOCK: 'Action blocked', ESCALATE: 'Referred to a person' }[active.verdict]),
        el('p', { class: 'rai-quote' }, `“${active.guarded_response}”`)
      );
      const det = el('details', { class: 'rai-audit-details' });
      det.append(
        el('summary', {}, `Audit log (${active.audit_record.event_id})`),
        el('pre', { class: 'rai-code' }, JSON.stringify(active.audit_record, null, 2))
      );
      traceEl.append(head, s1, s3, s4, s2, det);
    } else {
      s4.append(
        el('div', { class: 'rai-stage-label' }, 'Outcome without checks'),
        el('p', { class: 'rai-quote' }, active.verdict === 'ALLOW'
          ? `“${active.guarded_response}”`
          : 'The action runs directly with no audit record, specialist handoff, or approval check.')
      );
      traceEl.append(head, s1, s3, s4, s2);
    }
  }

  function renderGovernance() {
    root.querySelectorAll('[data-gov-tab]').forEach(btn => {
      btn.setAttribute('aria-pressed', String(btn.dataset.govTab === state.govView));
    });
    const host = root.querySelector('#rai-gov-body');
    const gov = data.governance;

    if (state.govView === 'card') {
      const wrap = el('div', { class: 'rai-table-wrap' });
      const table = el('table', { class: 'rai-table' });
      const thead = el('thead');
      const hr = el('tr');
      for (const h of ['Subject', 'Evidence', 'Gate', 'Owner']) hr.append(el('th', {}, h));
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
        row.append(el('strong', {}, item.step), el('code', { class: 'rai-ci-cmd' }, item.command), el('p', {}, item.rule));
        list.append(row);
      }
      host.replaceChildren(list);
    }
  }

  function setupExplanations() {
    const applicantDebt = 6;
    // Debt is measured in tens of percentage points of monthly pay.
    const score = (debt, variableIncome) => 5 + 0.5 * debt + 0.1 * debt ** 2 + variableIncome * (2 + 0.5 * debt);
    const radius = root.querySelector('#rai-lime-radius');
    const chart = root.querySelector('#rai-lime-chart');

    function drawLocalFit() {
      const n = Number(radius.value);
      const examples = Array.from({ length: 11 }, (_, debt) => ({
        debt, risk: score(debt, true), weight: Math.exp(-0.5 * ((debt - applicantDebt) / n) ** 2),
      }));
      const average = key => examples.reduce((sum, item) => sum + item.weight * item[key], 0)
        / examples.reduce((sum, item) => sum + item.weight, 0);
      const avgDebt = average('debt');
      const avgRisk = average('risk');
      const variance = examples.reduce((sum, { weight, debt }) => sum + weight * (debt - avgDebt) ** 2, 0);
      const covariance = examples.reduce((sum, { weight, debt, risk }) => (
        sum + weight * (debt - avgDebt) * (risk - avgRisk)
      ), 0);
      const slope = covariance / variance;
      const fit = debt => avgRisk + slope * (debt - avgDebt);
      const x = debt => 34 + 34 * debt;
      const y = risk => 143 - 4 * risk;

      chart.replaceChildren();
      svgEl('line', { x1: 34, y1: 143, x2: 374, y2: 143, stroke: '#a3a295' }, chart);
      for (const debt of [0, 2, 4, 6, 8, 10]) {
        svgEl('text', { x: x(debt), y: 160, 'text-anchor': 'middle' }, chart).textContent = (10 * debt) + '%';
      }
      const curve = examples.map(({ debt, risk }) => `${x(debt)},${y(risk)}`).join(' ');
      svgEl('polyline', { points: curve, fill: 'none', stroke: '#325347', 'stroke-width': 2 }, chart);
      for (const { debt, risk, weight } of examples) {
        svgEl('circle', { cx: x(debt), cy: y(risk), r: 2 + 4 * weight, fill: '#325347', opacity: 0.35 + 0.55 * weight }, chart);
      }
      const lower = Math.max(0, applicantDebt - 2 * n);
      const upper = Math.min(10, applicantDebt + 2 * n);
      svgEl('line', {
        x1: x(lower), y1: y(fit(lower)), x2: x(upper), y2: y(fit(upper)),
        stroke: '#946044', 'stroke-width': 2, 'stroke-dasharray': '5 3',
      }, chart);
      svgEl('circle', { cx: x(applicantDebt), cy: y(score(applicantDebt, true)), r: 7, stroke: '#242923', fill: '#f8f6f0', 'stroke-width': 2 }, chart);
      svgEl('text', { x: 34, y: 14 }, chart).textContent = 'Model score';
      svgEl('text', { x: 374, y: 176, 'text-anchor': 'end' }, chart).textContent = 'Share of pay used for debt';
      root.querySelector('#rai-lime-reading').textContent =
        `The ring marks this applicant. The solid curve is the model and the dashed line is the fit. Near this applicant, the line adds ${slope.toFixed(2)} score points for each extra 10 percentage points of pay used for debt.`;
    }

    const reference = root.querySelector('#rai-shap-reference');
    const debtToggle = root.querySelector('#rai-shap-debt');
    const bars = root.querySelectorAll('.rai-shap-bar i');
    const incomeToggle = root.querySelector('#rai-shap-income');
    function showContributions() {
      const refDebt = Number(reference.value);
      const debt = debtToggle.checked ? applicantDebt : refDebt;
      const variable = incomeToggle.checked;
      const start = score(refDebt, false);
      const onlyDebt = score(debt, false);
      const onlyIncome = score(refDebt, variable);
      const both = score(debt, variable);
      const debtShare = ((onlyDebt - start) + (both - onlyIncome)) / 2;
      const incomeShare = ((onlyIncome - start) + (both - onlyDebt)) / 2;
      [start, debtShare, incomeShare].forEach((points, index) => {
        bars[index].style.width = (100 * points / score(applicantDebt, true)) + '%';
      });
      root.querySelector('#rai-shap-reading').textContent =
        `Reference score ${start.toFixed(1)} + debt ${debtShare.toFixed(1)} + income ${incomeShare.toFixed(1)} = ${both.toFixed(1)} points.`;
      root.querySelector('#rai-shap-split').textContent =
        debtToggle.checked && variable
          ? `Add debt first and it contributes ${(onlyDebt - start).toFixed(1)} points. Add it after income and it contributes ${(both - onlyIncome).toFixed(1)}. Its share is the average.`
          : 'Turn on both details to see how their contributions depend on which goes first.';
    }

    radius.addEventListener('change', drawLocalFit);
    for (const input of [reference, debtToggle, incomeToggle]) input.addEventListener('change', showContributions);
    drawLocalFit();
    showContributions();
  }

  function hydrate(payload) {
    data = payload;
    renderSummaryStrip();
    setupExplanations();

    for (const [index, button] of tabs.entries()) {
      button.addEventListener('click', () => setMainTab(button.dataset.mainTab));
      button.addEventListener('keydown', event => {
        const destination = {
          ArrowLeft: (index - 1 + tabs.length) % tabs.length,
          ArrowRight: (index + 1) % tabs.length,
          Home: 0,
          End: tabs.length - 1,
        }[event.key];
        if (destination === undefined) return;
        event.preventDefault();
        setMainTab(tabs[destination].dataset.mainTab, true);
      });
    }
    root.querySelectorAll('[data-next-tab]').forEach(button => {
      button.addEventListener('click', () => setMainTab(button.dataset.nextTab, true));
    });
    root.querySelectorAll('[data-regime]').forEach(btn => {
      btn.addEventListener('click', () => { state.regimeIdx = Number(btn.dataset.regime); renderPredictive(); });
    });
    root.querySelectorAll('[data-view]').forEach(btn => {
      btn.addEventListener('click', () => { state.showSubgroups = btn.dataset.view === 'subgroup'; renderPredictive(); });
    });
    root.querySelector('#rai-threshold').addEventListener('input', e => {
      state.threshold = Number(e.target.value).toFixed(2);
      renderPredictive();
    });
    root.querySelectorAll('[data-cat]').forEach(btn => {
      btn.addEventListener('click', () => { state.category = btn.dataset.cat; renderAgentic(); });
    });
    root.querySelector('#rai-guardrails-toggle').addEventListener('change', e => {
      state.guardrailsOn = e.target.checked;
      renderAgentic();
    });
    root.querySelectorAll('[data-gov-tab]').forEach(btn => {
      btn.addEventListener('click', () => { state.govView = btn.dataset.govTab; renderGovernance(); });
    });
    root.querySelector('#rai-download-json').addEventListener('click', () => {
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = el('a', { href: url, download: 'credit-and-support-audit.json' });
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    });

    renderPredictive();
    renderAgentic();
    renderGovernance();
    setMainTab('credit');
  }

  fetch('../assets/responsible-ai-demo.json')
    .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then(hydrate)
    .catch(() => {
      const status = root.querySelector('#rai-load-error');
      status.textContent = 'Audit data could not load. Refresh the page to try again.';
      status.hidden = false;
    });
})();
