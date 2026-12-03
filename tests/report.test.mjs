import test from 'node:test';
import assert from 'node:assert/strict';

let app;
try { app = await import('../app.js'); }
catch (error) { if (error.code !== 'ERR_MODULE_NOT_FOUND') throw error; }

const NOW = Date.parse('2026-12-03T12:00:00Z');
function report(at, watches = {}, extra = {}) {
  return { schema_version: 1, project: { id: 'themis', name: 'Themis' }, generated_at: at,
    watches, sources: [], findings: [], activity: [], ...extra };
}
function watch(at, summary) { return { state: 'watching', observed_at: at, summary, source_ids: [] }; }

test('new cloud health cannot refresh an old local progress observation', () => {
  assert.ok(app, 'Report rendering is not implemented yet');
  const result = app.mergeReports([
    report('2026-12-03T11:00:00Z', { progress: watch('2026-12-03T11:00:00Z', 'Local notes'), health: watch('2026-12-03T11:00:00Z', 'Earlier health') }),
    report('2026-12-03T11:59:00Z', { health: watch('2026-12-03T11:59:00Z', 'Fresh cloud health') }),
  ], NOW);
  assert.equal(result.watches.progress.state, 'stale');
  assert.equal(result.watches.progress.observed_at, '2026-12-03T11:00:00Z');
  assert.equal(result.watches.health.state, 'watching');
  assert.equal(result.watches.health.summary, 'Fresh cloud health');
});

test('an empty or malformed response does not imply successful monitoring', () => {
  assert.ok(app);
  const result = app.mergeReports([null, {}, { schema_version: 99 }, report('2026-12-03T11:59:00Z')], NOW);
  assert.equal(result.watches.progress.state, 'setup');
  assert.equal(result.watches.engineering.state, 'setup');
  assert.equal(result.watches.health.state, 'setup');
  assert.equal(result.findings.length, 0);
});

test('invalid and future timestamps never count as fresh observations', () => {
  assert.ok(app);
  const result = app.mergeReports([
    report('invalid', { progress: watch('invalid', 'Bad timestamp'), health: watch('2027-01-01T00:00:00Z', 'Future timestamp') }),
  ], NOW);
  assert.equal(result.watches.progress.state, 'unavailable');
  assert.equal(result.watches.health.state, 'unavailable');
});

test('source merging follows each source timestamp instead of the report clock', () => {
  assert.ok(app);
  const result = app.mergeReports([
    report('2026-12-03T11:59:00Z', {}, { sources: [{ id: 'themis-health', observed_at: '2026-12-03T11:00:00Z', state: 'healthy', facts: { http_status: 200 } }] }),
    report('2026-12-03T11:58:00Z', {}, { sources: [{ id: 'themis-health', observed_at: '2026-12-03T11:58:00Z', state: 'attention', facts: { http_status: 503 } }] }),
  ], NOW);
  assert.equal(result.sources[0].facts.http_status, 503);
});

test('duplicate watches and sources prefer usable observations in either report order', () => {
  const evidence = (at, summary, status) => report(at, { health: watch(at, summary) }, {
    sources: [{ id: 'themis-health', observed_at: at, state: 'healthy', facts: { http_status: status } }],
  });
  const latest = evidence('2026-12-03T11:57:00Z', 'Latest valid check', 200);
  for (const at of ['2027-01-01T00:00:00Z', '2026-12-03T12:01:00Z', 'unparseable']) {
    const unusable = evidence(at, 'Unusable check', 503);
    for (const reports of [[latest, unusable], [unusable, latest]]) {
      const result = app.mergeReports(reports, NOW);
      assert.deepEqual(
        [result.watches.health.summary, result.watches.health.state, result.sources[0].facts.http_status, result.sources[0].state],
        ['Latest valid check', 'watching', 200, 'healthy'],
        `evidence at ${at} must not outrank the valid check`,
      );
    }
  }
});

test('duplicate watches and sources remain unavailable when all observation times are unusable', () => {
  const reports = ['unparseable', '2027-01-01T00:00:00Z'].map(at => report(at, { health: watch(at, 'Unusable check') }, {
    sources: [{ id: 'themis-health', observed_at: at, state: 'healthy' }],
  }));
  const result = app.mergeReports(reports, NOW);
  assert.equal(result.watches.health.state, 'unavailable');
  assert.equal(result.sources.length, 1);
  assert.equal(result.sources[0].state, 'unavailable');
});

test('a cached page immediately re-evaluates observation age and resumes polling on each restore', () => {
  const page = new EventTarget();
  const timers = new Map();
  page.setInterval = callback => {
    const timer = Symbol();
    timers.set(timer, callback);
    return timer;
  };
  page.clearInterval = timer => timers.delete(timer);
  const runTimers = () => { for (const callback of timers.values()) callback(); };
  const show = persisted => page.dispatchEvent(Object.assign(new Event('pageshow'), { persisted }));

  const reports = [report('2026-12-03T11:59:00Z', { health: watch('2026-12-03T11:59:00Z', 'Last health check') })];
  let now = NOW;
  let reads = 0;
  const renderedStates = [];
  app.startReportPolling(page, () => { reads++; }, () => {
    renderedStates.push(app.mergeReports(reports, now).watches.health.state);
  });
  show(false);
  runTimers();
  assert.equal(reads, 2);
  assert.deepEqual(renderedStates, ['watching']);

  for (let restore = 1; restore <= 2; restore++) {
    const previousReads = reads;
    const previousRenders = renderedStates.length;
    page.dispatchEvent(new Event('pagehide'));
    now += 60 * 60 * 1000;
    runTimers();
    assert.equal(reads, previousReads);
    assert.equal(renderedStates.length, previousRenders);

    show(true);
    assert.equal(renderedStates.at(-1), 'stale');
    assert.equal(renderedStates.length, previousRenders + 1);
    assert.equal(reads, previousReads + 1);
    runTimers();
    assert.equal(reads, previousReads + 2);
    assert.equal(renderedStates.length, previousRenders + 2);
  }
});

test('historical model findings are distinguishable from current alerts', () => {
  assert.ok(app);
  const result = app.mergeReports([
    report('2026-12-03T11:59:00Z', {}, { findings: [{ id: 'old', status: 'open', evidence_state: 'historical' }, { id: 'current', status: 'open', evidence_state: 'current' }] }),
  ], NOW);
  assert.equal(result.findings.find(f => f.id === 'old').evidence_state, 'historical');
  assert.equal(result.findings.find(f => f.id === 'current').evidence_state, 'current');
});

test('a cloud update does not replace the local analyst result', () => {
  assert.ok(app);
  const result = app.mergeReports([
    report('2026-12-03T11:58:00Z', { progress: watch('2026-12-03T11:58:00Z', 'Notes') }, { reasoning: { state: 'ready', last_run_at: '2026-12-03T11:57:00Z', summary: 'Local investigation' } }),
    report('2026-12-03T11:59:00Z', { health: watch('2026-12-03T11:59:00Z', 'Health') }, { reasoning: { state: 'idle', summary: 'Cloud checks only' } }),
  ], NOW);
  assert.equal(result.reasoning.summary, 'Local investigation');
});

test('source URLs cannot execute provider-authored script', () => {
  assert.ok(app);
  assert.equal(app.safeSourceURL('javascript:alert(1)'), null);
  assert.equal(app.safeSourceURL('data:text/html,hello'), null);
  assert.equal(app.safeSourceURL('https://themis.apexflo.ai/api/v2/health'), 'https://themis.apexflo.ai/api/v2/health');
});
