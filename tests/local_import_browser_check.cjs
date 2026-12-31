// Optional browser check of the OpenCloning local import API (needs a running
// local OpenCloning web app with ENABLE_LOCAL_IMPORT=1, e.g. the portable
// `UGENE/opencloning/web/opencloning_web.py` started with OPENCLONING_NO_BROWSER=1
// and OPENCLONING_WEB_PORT=<port>).
//
// Covered: a failed seed import (`/?local_import=<token>`) is retried by inbox
// polling and acknowledged, a normal seed import is applied exactly once, and a
// seed whose ack fails is applied once and stays queued for another tab.
//
// Usage: node tests/local_import_browser_check.cjs <base-url> <fixture.gb>
//   PLAYWRIGHT_MODULE       directory whose node_modules holds playwright
//                           (default: require('playwright'))
//   PLAYWRIGHT_BROWSER_PATH Chromium-based browser executable (default: Edge)
// Verified on Windows with headless Edge: 14/14 (v1.2.0).

const path = require('path');
const fs = require('fs');

function loadPlaywright() {
  try {
    return require('playwright');
  } catch (error) {
    const dir = process.env.PLAYWRIGHT_MODULE;
    if (!dir) throw error;
    return require(path.join(dir, 'playwright'));
  }
}

const { chromium } = loadPlaywright();

const BASE = process.argv[2] || 'http://127.0.0.1:8000';
const FIXTURE = process.argv[3];
const EDGE = process.env.PLAYWRIGHT_BROWSER_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';

async function upload(sourceName) {
  const form = new FormData();
  form.append('file', new Blob([fs.readFileSync(FIXTURE)]), path.basename(FIXTURE));
  form.append('source_name', sourceName);
  const res = await fetch(`${BASE}/local_import/import`, { method: 'POST', body: form });
  const json = await res.json();
  if (!res.ok) throw new Error(`upload failed ${res.status} ${JSON.stringify(json)}`);
  return json.token;
}

async function inboxCount() {
  const res = await fetch(`${BASE}/local_import/inbox`);
  return (await res.json()).count;
}

async function withPage(browser, fn) {
  const context = await browser.newContext();
  const page = await context.newPage();
  const seen = new Set();
  const errors = [];
  const jobFetches = {};
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('request', (req) => {
    const m = req.url().match(/local_import\/job\/([0-9a-f]+)\.json/);
    if (m) jobFetches[m[1]] = (jobFetches[m[1]] || 0) + 1;
  });
  const timer = setInterval(async () => {
    try {
      const texts = await page.$$eval('[role="alert"]', (els) => els.map((e) => e.textContent.trim()));
      texts.forEach((t) => seen.add(t));
    } catch {
      /* page navigated */
    }
  }, 200);
  try {
    return await fn(page, seen, errors, jobFetches);
  } finally {
    clearInterval(timer);
    await context.close();
  }
}

const countMatching = (seen, needle) => [...seen].filter((t) => t.includes(needle)).length;

(async () => {
  const browser = await chromium.launch({ executablePath: EDGE, headless: true, args: ['--no-proxy-server'] });
  const results = [];
  const check = (name, ok, detail = '') => {
    results.push({ name, ok, detail });
    console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? `  (${detail})` : ''}`);
  };

  // 1. Seed import with a transient download failure: the job must be retried by inbox polling.
  const tokenA = await upload('SeedRetry');
  await withPage(browser, async (page, seen, errors, jobFetches) => {
    let failures = 0;
    await page.route('**/local_import/job/*.json', async (route) => {
      const url = route.request().url();
      if (url.includes(`/job/${tokenA}.json`) && failures < 1) {
        failures += 1;
        return route.fulfill({ status: 500, body: 'transient failure' });
      }
      return route.continue();
    });
    await page.goto(`${BASE}/?local_import=${tokenA}`);
    await page.waitForFunction(() => [...document.querySelectorAll('[role="alert"]')].some((e) => /Imported from local tool/.test(e.textContent)), null, { timeout: 30000 }).catch(() => {});
    await page.waitForTimeout(2500);
    const errorAlerts = countMatching(seen, 'Error loading sequence from local import API');
    const successAlerts = countMatching(seen, 'Imported from local tool: SeedRetry');
    check('seed retry: error alert shown for the failed download', errorAlerts >= 1, `errors=${errorAlerts}`);
    check('seed retry: inbox polling retried and imported the seed job', successAlerts === 1, `success=${successAlerts}`);
    check('seed retry: job acknowledged', (await inboxCount()) === 0, `inbox=${await inboxCount()}`);
    check('seed retry: job downloaded exactly twice (failed seed + inbox retry)', jobFetches[tokenA] === 2, `fetches=${jobFetches[tokenA]}`);
    check('seed retry: no page errors', errors.length === 0, errors.join(' | ').slice(0, 200));
  });

  // 2. Control: a normal seed import is applied once and never duplicated by inbox polling.
  const tokenB = await upload('SeedNormal');
  await withPage(browser, async (page, seen, errors, jobFetches) => {
    await page.goto(`${BASE}/?local_import=${tokenB}`);
    await page.waitForFunction((n) => document.body.innerText.includes(n), 'SeedNormal', { timeout: 30000 }).catch(() => {});
    await page.waitForTimeout(7000);
    const shown = await page.evaluate(() => document.body.innerText.includes('SeedNormal'));
    check('seed normal: source shown on the canvas', shown);
    check('seed normal: job downloaded/applied once', jobFetches[tokenB] === 1, `fetches=${jobFetches[tokenB]}`);
    check('seed normal: acknowledged', (await inboxCount()) === 0, `inbox=${await inboxCount()}`);
    check('seed normal: no error alerts', countMatching(seen, 'Error') === 0, [...seen].join(' | ').slice(0, 200));
    check('seed normal: no page errors', errors.length === 0, errors.join(' | ').slice(0, 200));
  });

  // 3. Seed applied but ack fails: the job stays queued for other tabs, but is not re-imported here.
  const tokenC = await upload('SeedAckFail');
  await withPage(browser, async (page, seen, errors, jobFetches) => {
    await page.route(`**/local_import/ack/${tokenC}`, (route) => route.fulfill({ status: 500, body: 'ack failure' }));
    await page.goto(`${BASE}/?local_import=${tokenC}`);
    await page.waitForFunction((n) => document.body.innerText.includes(n), 'SeedAckFail', { timeout: 30000 }).catch(() => {});
    await page.waitForTimeout(9000);
    const shown = await page.evaluate(() => document.body.innerText.includes('SeedAckFail'));
    check('seed ack-fail: source shown on the canvas', shown);
    check('seed ack-fail: job downloaded/applied once (no duplicate)', jobFetches[tokenC] === 1, `fetches=${jobFetches[tokenC]}`);
    check('seed ack-fail: job stays queued for another tab', (await inboxCount()) === 1, `inbox=${await inboxCount()}`);
    check('seed ack-fail: no page errors', errors.length === 0, errors.join(' | ').slice(0, 200));
  });

  await browser.close();
  const failed = results.filter((r) => !r.ok);
  console.log(`\n${results.length - failed.length}/${results.length} checks passed`);
  process.exit(failed.length ? 1 : 0);
})().catch((e) => {
  console.error(e);
  process.exit(2);
});
