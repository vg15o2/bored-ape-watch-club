const CATEGORIES = ['progress', 'engineering', 'health'];
const LABELS = { progress: 'Progress & blockers', engineering: 'Engineering', health: 'Product health' };
const STATES = { watching: 'Watching', attention: 'Needs review', unavailable: 'Unavailable', setup: 'Not connected', stale: 'Stale' };
const FRESH_MS = 45 * 60 * 1000;
const epoch = value => Number.isFinite(Date.parse(value)) ? Date.parse(value) : 0;
const validReport = value => value?.schema_version === 1 && value?.project?.id === 'themis' && typeof value.watches === 'object' && value.watches !== null;

function observationTime(value, now) {
  const at = epoch(value.observed_at);
  return at && at <= now ? at : -Infinity;
}

function isNewerObservation(candidate, current, now) {
  return !current || observationTime(candidate, now) > observationTime(current, now);
}

function observedState(value, now) {
  const at = observationTime(value, now);
  if (at === -Infinity) return 'unavailable';
  if (now - at > FRESH_MS || value.state === 'stale') return 'stale';
  return value.state;
}

export function mergeReports(values, now = Date.now()) {
  const reports = values.filter(validReport);
  const watches = {};
  for (const category of CATEGORIES) {
    let latest;
    for (const report of reports) {
      const candidate = report.watches[category];
      if (candidate && typeof candidate === 'object' && isNewerObservation(candidate, latest, now)) latest = candidate;
    }
    watches[category] = latest
      ? { ...latest, state: observedState(latest, now) }
      : { state: 'setup', observed_at: null, summary: 'No observation report is connected yet.', source_ids: [] };
  }
  const sources = new Map();
  const findings = new Map();
  const activity = new Map();
  for (const report of reports) {
    for (const source of Array.isArray(report.sources) ? report.sources : []) {
      if (typeof source?.id !== 'string') continue;
      if (isNewerObservation(source, sources.get(source.id), now)) sources.set(source.id, source);
    }
    for (const finding of Array.isArray(report.findings) ? report.findings : []) {
      if (typeof finding?.id !== 'string') continue;
      if (!findings.has(finding.id) || epoch(finding.last_seen_at) > epoch(findings.get(finding.id).last_seen_at)) findings.set(finding.id, finding);
    }
    for (const item of Array.isArray(report.activity) ? report.activity : []) {
      if (typeof item?.id === 'string') activity.set(item.id, item);
    }
  }
  const local = reports.filter(r => r.watches.progress || r.availability?.local_observed_at).sort((a, b) => epoch(b.generated_at) - epoch(a.generated_at))[0];
  return {
    watches,
    sources: [...sources.values()].map(s => ({ ...s, state: observedState(s, now) })),
    findings: [...findings.values()].sort((a, b) => epoch(b.last_seen_at) - epoch(a.last_seen_at)),
    activity: [...activity.values()].sort((a, b) => epoch(b.at) - epoch(a.at)).slice(0, 30),
    reasoning: local?.reasoning || { state: 'idle', summary: 'Local investigations are not connected yet.', last_run_at: null, steps: [] },
    agent: local?.agent || reports[0]?.agent || null,
  };
}

export function safeSourceURL(value) {
  try { const url = new URL(value); return ['https:', 'http:'].includes(url.protocol) ? url.href : null; }
  catch { return null; }
}

function relativeTime(value) {
  const at = epoch(value);
  if (!at) return 'time unavailable';
  const mins = Math.max(0, Math.floor((Date.now() - at) / 60000));
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins} min ago`;
  if (mins < 1440) return `${Math.floor(mins / 60)} hr ago`;
  return new Date(at).toLocaleDateString(undefined, { day: 'numeric', month: 'short' });
}
function fullTime(value) { return epoch(value) ? new Date(value).toLocaleString() : 'Observation time unavailable'; }

function node(tag, text, className) {
  const result = document.createElement(tag);
  if (text !== undefined) result.textContent = String(text);
  if (className) result.className = className;
  return result;
}

export function startReportPolling(page, refresh, render) {
  let timers = [];

  function start() {
    refresh();
    timers = [page.setInterval(refresh, 60000), page.setInterval(render, 30000)];
  }

  page.addEventListener('pagehide', () => {
    for (const timer of timers) page.clearInterval(timer);
    timers = [];
  });
  page.addEventListener('pageshow', event => {
    if (!event.persisted || timers.length) return;
    render();
    start();
  });
  start();
}

function startPage() {
  let retained = [null, null];
  let current = mergeReports(retained);
  let filter = 'all';
  let refreshRunning = false;
  const details = document.getElementById('watch-details');
  const open = document.getElementById('open-watch');
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');

  function renderFindings() {
    const container = document.getElementById('findings');
    container.replaceChildren();
    const selected = current.findings.filter(f => filter === 'all' || f.category === filter);
    if (!selected.length) container.append(node('p', 'No findings recorded for this watch yet.', 'empty'));
    for (const finding of selected) {
      const historical = finding.evidence_state === 'historical';
      const article = node('article', undefined, `finding${historical ? ' historical' : ''}`);
      const state = historical ? 'Historical evidence' : finding.status === 'resolved' ? 'Resolved' : finding.severity === 'critical' ? 'Needs attention' : finding.severity === 'attention' ? 'For review' : 'Observation';
      article.append(node('div', `${LABELS[finding.category] || 'Themis'} · ${state}`, 'finding-meta'));
      article.append(node('h3', finding.title || 'Recorded finding'));
      if (finding.detail) article.append(node('p', finding.detail));
      if (finding.next_action) article.append(node('p', `Next: ${finding.next_action}`, 'action'));
      const evidence = (Array.isArray(finding.evidence) ? finding.evidence : []).map(id => current.sources.find(s => s.id === id)?.label || id).join(', ');
      article.append(node('p', `Evidence: ${evidence || 'Not provided'}. Last recorded ${relativeTime(finding.last_seen_at)}.`, 'finding-meta'));
      container.append(article);
    }
    for (const button of document.querySelectorAll('[data-filter]')) button.setAttribute('aria-pressed', String(button.dataset.filter === filter));
  }

  function render() {
    current = mergeReports(retained);
    const watchStates = Object.values(current.watches).map(watch => watch.state);
    const clubState = ['attention', 'stale', 'unavailable', 'setup'].find(state => watchStates.includes(state)) || 'watching';
    window.__watchclubReport = { state: clubState };
    document.getElementById('club-agent-state').textContent = STATES[clubState] || 'Unavailable';
    window.dispatchEvent(new CustomEvent('watchclub:report', { detail: window.__watchclubReport }));
    for (const category of CATEGORIES) {
      const watch = current.watches[category];
      const state = document.getElementById(`${category}-state`);
      state.textContent = STATES[watch.state] || 'Unavailable';
      state.title = `${watch.summary || ''} ${fullTime(watch.observed_at)}`;
      document.querySelector(`[data-category='${category}']`).setAttribute('aria-label', `${LABELS[category]}: ${state.textContent}. Open observations.`);
    }
    const localAt = [current.watches.progress.observed_at, current.watches.engineering.observed_at].filter(Boolean).sort((a, b) => epoch(b) - epoch(a))[0];
    const healthAt = current.watches.health.observed_at;
    document.getElementById('observation-note').textContent = localAt
      ? `Project observed ${relativeTime(localAt)}. Public health ${relativeTime(healthAt)}.`
      : healthAt ? `Public health observed ${relativeTime(healthAt)}. Local watch not connected yet.` : 'Waiting for the first connected check.';
    document.getElementById('reasoning-summary').textContent = current.reasoning.summary || 'No investigation is recorded yet.';
    document.getElementById('reasoning-note').textContent = `Investigation: ${current.reasoning.state || 'idle'}${current.reasoning.last_run_at ? ` · ${fullTime(current.reasoning.last_run_at)}` : ''}. Local project checks require the laptop; public health checks run on GitHub.`;
    renderFindings();
    const sourceList = document.getElementById('sources');
    sourceList.replaceChildren();
    for (const source of current.sources) {
      const item = node('article', undefined, 'source');
      item.append(node('h3', source.label || source.id));
      item.append(node('p', `${source.scope || 'Recorded'} · ${source.state} · ${fullTime(source.observed_at)}`, 'quiet'));
      const url = safeSourceURL(source.url);
      if (url) { const link = node('a', 'Open public source'); link.href = url; link.target = '_blank'; link.rel = 'noopener noreferrer'; item.append(link); }
      item.append(node('pre', JSON.stringify(source.facts || {}, null, 2)));
      sourceList.append(item);
    }
    if (!current.sources.length) sourceList.append(node('p', 'No source observations are available yet.', 'empty'));
    const activity = document.getElementById('activity-list');
    activity.replaceChildren();
    for (const item of current.activity.slice(0, 6)) {
      const li = node('li');
      li.append(node('p', item.message || 'Recorded watch event'));
      const time = node('time', relativeTime(item.at));
      if (epoch(item.at)) time.dateTime = item.at;
      time.title = fullTime(item.at);
      li.append(time); activity.append(li);
    }
    if (!current.activity.length) activity.append(node('li', 'Waiting for the first recorded watch event.', 'empty'));
  }

  function reveal(category = 'all', { scroll = true } = {}) {
    filter = category;
    details.hidden = false;
    open.setAttribute('aria-expanded', 'true');
    renderFindings();
    if (scroll) {
      details.focus({ preventScroll: true });
      details.scrollIntoView({ behavior: reduced.matches ? 'auto' : 'smooth', block: 'start' });
    }
  }
  window.addEventListener('watchclub:enter-room', event => { if (event.detail.id === 'themis') reveal('all', { scroll: false }); });
  open.addEventListener('click', () => reveal());
  document.getElementById('close-watch').addEventListener('click', () => { details.hidden = true; open.setAttribute('aria-expanded', 'false'); open.focus(); });
  for (const button of document.querySelectorAll('[data-category]')) button.addEventListener('click', () => reveal(button.dataset.category));
  for (const button of document.querySelectorAll('[data-filter]')) button.addEventListener('click', () => { filter = button.dataset.filter; renderFindings(); });

  async function refresh() {
    if (refreshRunning) return;
    refreshRunning = true;
    const button = document.getElementById('refresh');
    button.disabled = true; button.textContent = 'Reading reports';
    const names = ['Local project', 'Cloud health'];
    const failures = [];
    await Promise.all(['./data/local.json', './data/cloud.json'].map(async (path, index) => {
      try {
        const response = await fetch(`${path}?t=${Date.now()}`, { cache: 'no-store' });
        if (!response.ok) throw new Error('Report is unavailable');
        const report = await response.json();
        if (!validReport(report)) throw new Error('Invalid report');
        retained[index] = report;
      } catch { failures.push(names[index]); }
    }));
    const notice = document.getElementById('report-notice');
    notice.hidden = failures.length === 0;
    notice.textContent = failures.length ? `${failures.join(' and ')} report could not be read. Retained observations keep their original times. Try Refresh reports again.` : '';
    render();
    button.disabled = false; button.textContent = 'Refresh reports'; refreshRunning = false;
  }
  document.getElementById('refresh').addEventListener('click', refresh);
  startReportPolling(window, refresh, render);
}

if (typeof document !== 'undefined') startPage();
