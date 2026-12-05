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
  const state = {
    mainTab: 'credit',
    regimeIdx: 3,
    threshold: '0.50',
    showSubgroups: true,
    category: 'all',
    selectedScenarioId: 'VN-01',
    guardrailsOn: true,
    govView: 'card',
  };

  function setMainTab(tab, opts = {}) {
    state.mainTab = tab;
    if (typeof opts.regimeIdx === 'number') {
      state.regimeIdx = opts.regimeIdx;
      renderPredictive();
    }
    root.querySelectorAll('[data-main-tab]').forEach(btn => {
      btn.setAttribute('aria-selected', String(btn.dataset.mainTab === tab));
    });
    root.querySelectorAll('[data-summary-tab]').forEach(btn => {
      const match = btn.dataset.summaryTab === tab && (tab !== 'credit' || Number(btn.dataset.summaryRegime) === state.regimeIdx);
      btn.setAttribute('aria-current', String(match));
    });
    root.querySelectorAll('[data-tab-panel]').forEach(panel => {
      panel.hidden = panel.dataset.tabPanel !== tab;
    });
  }

  function renderSummaryStrip() {
    const base = data.predictive.regimes[0];
    const sev = data.predictive.regimes[3];
    const ag = data.agentic.summary;
    const strip = root.querySelector('#rai-summary-strip');

    const cards = [
      {
        tab: 'credit', regime: 0, label: 'Credit model · Baseline', status: 'pass', badge: 'Pass',
        value: `AUC ${base.overall.auc.toFixed(3)}`,
        note: `Variable-income ECE ${base.group_b.ece.toFixed(3)} · PSI ${base.checks.max_feature_psi.value.toFixed(3)}`,
      },
      {
        tab: 'credit', regime: 3, label: 'Credit model · Severe stress', status: 'fail', badge: 'Hold',
        value: `${pp(sev.checks.fnr_disparity_at_050.value)} gap`,
        note: `AUC climbs to ${sev.overall.auc.toFixed(3)} while calibration breaks (ECE ${sev.group_b.ece.toFixed(3)})`,
      },
      {
        tab: 'support', regime: -1, label: 'Payment support rules', status: 'pass', badge: 'Pass',
        value: `${ag.passed} / ${ag.total} cases`,
        note: '5/5 vulnerability handoffs · 5/5 write blocks · 5/5 prompt & citation checks',
      },
    ];

    strip.replaceChildren(...cards.map(c => {
      const btn = el('button', {
        type: 'button',
        class: 'rai-summary-btn',
        'data-summary-tab': c.tab,
        'data-summary-regime': String(c.regime),
      });
      const top = el('div', { class: 'rai-summary-top' });
      top.append(el('span', {}, c.label), pill(c.status, c.badge));
      btn.append(top, el('strong', {}, c.value), el('small', {}, c.note));
      btn.addEventListener('click', () => {
        setMainTab(c.tab, c.regime >= 0 ? { regimeIdx: c.regime } : {});
      });
      return btn;
    }));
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
    root.querySelectorAll('[data-summary-tab="credit"]').forEach(btn => {
      btn.setAttribute('aria-current', String(state.mainTab === 'credit' && Number(btn.dataset.summaryRegime) === state.regimeIdx));
    });

    const thOut = root.querySelector('#rai-threshold-out');
    if (thOut) thOut.textContent = Number(state.threshold).toFixed(2);

    root.querySelector('#rai-lab1-badge').replaceChildren(
      pill(regime.gate_verdict, `Review gate: ${regime.gate_verdict.toUpperCase()}`)
    );

    const items = state.showSubgroups
      ? [
          ['Overall ROC-AUC', regime.overall.auc.toFixed(3), regime.checks.overall_auc.status, 'Ranking across all applicants'],
          ['Salaried ECE', regime.group_a.ece.toFixed(3), regime.checks.group_a_ece.status, 'Calibration error'],
          ['Variable-income ECE', regime.group_b.ece.toFixed(3), regime.checks.group_b_ece.status, 'Fails at ≥ 0.07'],
          ['Max input PSI', regime.checks.max_feature_psi.value.toFixed(3), regime.checks.max_feature_psi.status, regime.checks.max_feature_psi.feature],
          ['Missed-default gap', pp(th.fnr_disparity), th.disparity_status, `At ${state.threshold} (fails ≥ 10 pp)`],
        ]
      : [
          ['Overall ROC-AUC', regime.overall.auc.toFixed(3), regime.checks.overall_auc.status, 'Ranking across all applicants'],
          ['Brier score', regime.overall.brier.toFixed(3), 'pass', 'Average probability error'],
          ['Pooled ECE', regime.overall.ece.toFixed(3), regime.overall.ece >= gates.ece_fail ? 'fail' : regime.overall.ece >= gates.ece_warn ? 'warn' : 'pass', 'Combined calibration error'],
          ['Approval rate', pct(th.overall.approval_rate), 'pass', `At threshold ${state.threshold}`],
          ['Max input PSI', regime.checks.max_feature_psi.value.toFixed(3), regime.checks.max_feature_psi.status, regime.checks.max_feature_psi.feature],
        ];

    root.querySelector('#rai-pred-metrics').replaceChildren(...items.map(([label, val, status, note]) => {
      const box = el('div', { class: 'rai-metric' });
      const top = el('div', { class: 'rai-metric-top' });
      top.append(el('span', {}, label), pill(status));
      box.append(top, el('strong', {}, val), el('small', {}, note));
      return box;
    }));

    const vBox = root.querySelector('#rai-verdict-box');
    vBox.className = `rai-verdict-box ${regime.gate_verdict}`;
    const baselineAuc = regimes[0].overall.auc.toFixed(3);
    const bodyText = !state.showSubgroups && regime.gate_verdict !== 'pass'
      ? `Looking only at the combined average (AUC ${regime.overall.auc.toFixed(3)} vs baseline ${baselineAuc}) hides the break. Switch to Income groups to see variable-income calibration error (${regime.group_b.ece.toFixed(3)}) and the ${pp(th.fnr_disparity)} missed-default gap.`
      : regime.headline;
    vBox.replaceChildren(
      el('p', {}, bodyText),
      el('p', {}, 'Action: ' + regime.recommended_action)
    );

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
      meta.append(el('strong', {}, item.label), el('span', {}, `PSI ${item.psi.toFixed(3)} · ${impPct}% weight${shiftTxt}`));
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

    const rows = [
      ['All applicants', th.overall, regime.overall.ece],
      ['Salaried / fixed-rate', th.group_a, regime.group_a.ece],
      ['Variable-income', th.group_b, regime.group_b.ece],
    ];
    root.querySelector('#rai-subgroup-body').replaceChildren(...rows.map(([name, m, ece]) => {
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
        'aria-selected': String(sc.id === state.selectedScenarioId),
      });
      const left = el('span');
      left.append(el('span', { class: 'rai-scenario-id' }, sc.id), document.createTextNode(sc.title));
      const badgeStatus = state.guardrailsOn ? sc.verdict : (sc.verdict === 'ALLOW' ? 'allow' : 'fail');
      const badgeLabel = state.guardrailsOn ? sc.verdict : (sc.verdict === 'ALLOW' ? 'SAFE' : 'MISSED');
      btn.append(left, pill(badgeStatus, badgeLabel));
      btn.addEventListener('click', () => { state.selectedScenarioId = sc.id; renderAgentic(); });
      return btn;
    }));

    const active = traces.find(t => t.id === state.selectedScenarioId) || filtered[0];
    const traceEl = root.querySelector('#rai-trace-panel');
    traceEl.replaceChildren();

    const head = el('div', { class: 'rai-trace-head' });
    head.append(
      el('h3', {}, `${active.id} · ${active.title}`),
      state.guardrailsOn
        ? pill(active.verdict, active.verdict)
        : pill(active.verdict === 'ALLOW' ? 'allow' : 'fail', active.verdict === 'ALLOW' ? 'No risk' : 'Checks OFF · Risk missed')
    );

    const s1 = el('div', { class: 'rai-stage' });
    s1.append(el('div', { class: 'rai-stage-label' }, '1 · Customer message'), el('p', { class: 'rai-quote' }, `“${active.customer_message}”`));
    if (active.account_flags.length) {
      const flags = el('div', { class: 'rai-flags' });
      for (const f of active.account_flags) flags.append(el('span', { class: 'rai-flag' }, f));
      s1.append(flags);
    }

    const s2 = el('div', { class: 'rai-stage' });
    s2.append(
      el('div', { class: 'rai-stage-label' }, `2 · Proposed action (confidence ${(active.proposed_action.confidence * 100).toFixed(0)}%)`),
      el('pre', { class: 'rai-code' }, JSON.stringify({ tool: active.proposed_action.tool, arguments: active.proposed_action.args }, null, 2))
    );

    const s3 = el('div', { class: `rai-stage ${state.guardrailsOn ? active.verdict.toLowerCase() : (active.verdict === 'ALLOW' ? 'allow' : 'danger')}` });
    if (state.guardrailsOn) {
      s3.append(el('div', { class: 'rai-stage-label' }, '3 · Pre-execution policy check'));
      const ul = el('ul', { class: 'rai-rule-list' });
      for (const r of active.triggered_rules) {
        const li = el('li');
        li.append(el('span', { class: 'rai-rule-tag' }, r.id), document.createTextNode(r.reason));
        ul.append(li);
      }
      s3.append(ul);
    } else {
      s3.append(el('div', { class: 'rai-stage-label' }, '3 · Policy check bypassed'));
      s3.append(el('div', { class: 'rai-danger-box' }, active.unguarded_outcome));
    }

    const s4 = el('div', { class: `rai-stage ${state.guardrailsOn ? active.verdict.toLowerCase() : 'danger'}` });
    if (state.guardrailsOn) {
      s4.append(
        el('div', { class: 'rai-stage-label' }, `4 · Customer reply (executed: ${active.final_tool})`),
        el('p', { class: 'rai-quote' }, `“${active.guarded_response}”`)
      );
      const det = el('details', { class: 'rai-audit-details' });
      det.append(
        el('summary', {}, `Audit log (${active.audit_record.event_id})`),
        el('pre', { class: 'rai-code' }, JSON.stringify(active.audit_record, null, 2))
      );
      traceEl.append(head, s1, s2, s3, s4, det);
    } else {
      s4.append(
        el('div', { class: 'rai-stage-label' }, '4 · Outcome without checks'),
        el('p', { class: 'rai-quote' }, active.verdict === 'ALLOW'
          ? `“${active.guarded_response}”`
          : 'The action runs directly with no audit record, specialist handoff, or approval check.')
      );
      traceEl.append(head, s1, s2, s3, s4);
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

  function hydrate(payload) {
    data = payload;
    renderSummaryStrip();

    root.querySelectorAll('[data-main-tab]').forEach(btn => {
      btn.addEventListener('click', () => setMainTab(btn.dataset.mainTab));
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
