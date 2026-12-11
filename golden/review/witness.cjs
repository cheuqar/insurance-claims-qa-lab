// Instructor-only paired browser witnesses for the participant archives.
const assert = require('node:assert/strict');
const { spawn, execFileSync } = require('node:child_process');
const { createHash } = require('node:crypto');
const { mkdirSync, readFileSync, writeFileSync } = require('node:fs');
const path = require('node:path');
const { once } = require('node:events');
const { chromium } = require('playwright');

const python = process.env.HF_REVIEW_PYTHON || 'python3';
const expectedDate = '2026-07-01';
const familyProvider = "Fernbridge Children's Centre";
const inpatient = ['Inpatient', '2026-06-10', 'H-610', '12000.00'];
const companion = ['Companion', '2026-06-12', 'C-612', '400.00'];
const medical = 'inpatient-statement-h-610.pdf';
const refDigest = data => createHash('sha256').update(data).digest('hex');

function syntheticDocument(name, lines) {
  const escaped = line => line.replace(/[\\()]/g, '\\$&');
  const content = 'BT /F1 14 Tf 50 735 Td 22 TL\n' +
    [...lines, 'Fictional reviewer-only training document'].map(line => `(${escaped(line)}) Tj T*`).join('\n') +
    '\nET\n';
  const items = [
    '<< /Type /Catalog /Pages 2 0 R >>',
    '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
    '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
    `<< /Length ${content.length} >>\nstream\n${content}endstream`,
  ];
  let body = '%PDF-1.4\n';
  const offsets = ['0000000000 65535 f '];
  items.forEach((item, index) => {
    offsets.push(`${String(body.length).padStart(10, '0')} 00000 n `);
    body += `${index + 1} 0 obj\n${item}\nendobj\n`;
  });
  const start = body.length;
  body += `xref\n0 ${offsets.length}\n${offsets.join('\n')}\ntrailer\n<< /Size ${offsets.length} /Root 1 0 R >>\nstartxref\n${start}\n%%EOF\n`;
  return { name, mimeType: 'application/pdf', buffer: Buffer.from(body, 'ascii') };
}

function followupReceipt(line) {
  const [, date, reference, amount] = line;
  return syntheticDocument(`${reference}.pdf`, [familyProvider, `Receipt ${reference}`, `Robin Vale | ${date}`,
    `Post-discharge clinical review | HKD ${amount}`, 'Inpatient stay discharged on 12 June 2026']);
}

async function runArchive(browser, inbox, out, edition) {
  const archive = path.join(inbox, `${edition}.zip`);
  const folder = path.join(out, edition);
  mkdirSync(folder, { recursive: true });
  execFileSync('unzip', ['-q', archive, '-d', folder]);
  const workspace = path.join(folder, edition);
  const evidence = path.join(folder, 'observations');
  mkdirSync(evidence);
  const data = '.lab/claims.sqlite3';
  const material = file => path.join(workspace, 'materials', 'examples', file);
  const seen = {
    edition, zip_sha256: refDigest(readFileSync(archive)), browser: browser.version(),
    python: execFileSync(python, ['--version'], { encoding: 'utf8' }).trim(),
    launcher_version: execFileSync(python, ['run.py', '--version'], { cwd: workspace, encoding: 'utf8' }).trim(),
    platform: `${process.platform}-${process.arch}`,
  };
  let server, origin, page, context;
  async function start() {
    server = spawn(python, ['run.py', '--port', '0'], { cwd: workspace });
    await new Promise((resolve, reject) => {
      let output = '';
      server.stdout.on('data', chunk => {
        output += chunk;
        const match = output.match(/http:\/\/127\.0\.0\.1:\d+/);
        if (match) { origin = match[0]; resolve(); }
      });
      server.stderr.on('data', chunk => { output += chunk; });
      server.on('error', reject);
      server.on('exit', code => reject(Error(`Launcher exited ${code}: ${output}`)));
    });
  }
  async function stop() {
    if (server && server.exitCode === null && !server.signalCode) {
      const stopped = once(server, 'close');
      server.kill('SIGINT');
      await stopped;
    }
  }
  async function login(account) {
    if (context) await context.close();
    context = await browser.newContext({ viewport: { width: 1360, height: 880 } });
    context.setDefaultTimeout(5000);
    page = await context.newPage();
    await page.goto(`${origin}/login`);
    await button(account);
  }
  const button = name => page.getByRole('button', { name, exact: true }).click();
  const link = name => page.getByRole('link', { name, exact: typeof name === 'string' }).click();
  const fill = (scope, name, text) => scope.getByLabel(name, { exact: true }).fill(text);
  const choose = (scope, name, label) => scope.getByLabel(name, { exact: true }).selectOption({ label });
  const expense = index => page.getByRole('group', { name: `Expense ${index}`, exact: true });
  const main = () => page.getByRole('main').innerText();
  const state = () => page.locator('main .badge').innerText();
  const claimRef = async () => (await page.getByRole('heading', { level: 1 }).innerText()).match(/HF-C\d+/)[0];
  async function setDate(date) {
    await fill(page, 'Lab date', date);
    await button('Set date');
    assert.equal(await page.getByLabel('Lab date').inputValue(), date);
  }
  async function openClaim(account, reference) {
    await login(account);
    await link(new RegExp(reference));
    assert.equal(await claimRef(), reference);
  }
  async function begin(date, lines, total = null, { adult = false } = {}) {
    await login(adult ? 'Ivo Reed' : 'Mara Vale');
    await setDate(date);
    await link('New claim');
    await fill(page, 'Policy number', adult ? 'HF-3091' : 'HF-2048');
    await fill(page, 'Insured person', adult ? 'Ivo Reed' : 'Robin Vale');
    await button('Confirm cover');
    await button('Start claim');
    await fill(page, 'Admission date', adult ? '2026-06-18' : '2026-06-10');
    await fill(page, 'Discharge date', adult ? '2026-06-19' : '2026-06-12');
    await choose(page, 'Other insurance', total === null ? 'No' : 'Yes');
    for (const [index, [kind, service, reference, amount, paid]] of lines.entries()) {
      if (index) await button('Add expense');
      const row = expense(index + 1);
      await choose(row, 'Expense type', kind);
      await fill(row, 'Service date', service);
      await fill(row, 'Provider', adult ? 'Elder Quay Medical Centre' : familyProvider);
      await fill(row, 'Receipt reference', reference);
      await fill(row, 'Claimed amount', amount);
      if (total !== null) await fill(row, 'Other insurer paid', paid);
    }
    if (total !== null) await fill(page, 'Total paid by other insurer', total);
    await button('Save draft');
    assert.equal(await state(), 'Draft');
    return claimRef();
  }
  async function attach(kind, file, reference = '') {
    await choose(page, 'Evidence type', kind);
    await fill(page, 'Associated receipt reference (optional)', reference);
    await page.getByLabel('Choose file').setInputFiles(typeof file === 'string' ? material(file) : file);
    await button('Upload attachment');
    const uploaded = typeof file === 'string' ? file : file.name;
    assert.match(await main(), new RegExp(uploaded));
    if (typeof file !== 'string') writeFileSync(path.join(evidence, uploaded), file.buffer);
  }
  async function submit(correction = false) {
    await page.getByLabel('Filing declaration').check();
    await button(correction ? 'Resubmit claim' : 'Submit claim');
  }
  async function finalize(confirm = false) {
    await page.getByText('Record decision', { exact: true }).click();
    if (confirm) await page.getByLabel('Itemised allocations confirmed').check();
    await button('Finalize decision');
    assert.match(await state(), /^(Partially approved|Approved)$/);
  }
  async function capture(name) {
    await page.screenshot({ path: path.join(evidence, `${name}.png`), fullPage: true });
    writeFileSync(path.join(evidence, `${name}.txt`), await page.locator('body').innerText() + '\n');
  }
  async function table(scope) {
    return scope.locator('tbody tr').evaluateAll(rows => rows.map(row => [...row.cells].map(cell => cell.innerText.split('\n')[0])));
  }
  const awards = rows => Object.fromEntries(rows.map(row => [row[0], row[4]]));
  const value = async label => page.getByText(label, { exact: true }).locator('xpath=following-sibling::dd').innerText();

  try {
    await start();
    await login('Ivo Reed');
    assert.equal(await page.getByLabel('Lab date').inputValue(), expectedDate);
    const saved = await begin('2026-07-02', [['Inpatient', '2026-06-18', 'I-618', '1175.45']], null, { adult: true });
    await attach('Receipt', 'receipt-i-618.pdf', 'I-618');
    await context.close();
    context = undefined;
    await stop();
    await start();
    await openClaim('Ivo Reed', saved);
    assert.equal(await expense(1).getByLabel('Claimed amount').inputValue(), '1175.45');
    const downloadStarted = page.waitForEvent('download');
    await link(/receipt-i-618\.pdf/);
    const received = await downloadStarted;
    const downloadedHash = refDigest(readFileSync(await received.path()));
    assert.equal(downloadedHash, refDigest(readFileSync(material('receipt-i-618.pdf'))));
    await capture('01-restarted-draft');
    seen.restart = { claim: saved, downloaded_attachment_sha256: downloadedHash };

    const positive = ['Follow-up', '2026-06-20', 'RV-COORD-1', '900.00', '200.00'];
    const control = ['Follow-up', '2026-06-20', 'RV-COORD-2', '900.00', '0.00'];
    const coordinated = await begin('2026-07-04', [positive, control], '200.00');
    await attach('Receipt', followupReceipt(positive), positive[2]);
    await attach('Receipt', followupReceipt(control), control[2]);
    await attach('Other insurer itemised statement', syntheticDocument('RV-COORD-itemised.pdf', [
      'Kitebridge Medical Indemnity | 3 July 2026 | issue 01', 'Payee Mara Vale | Patient Robin Vale',
      'RV-COORD-1 paid HKD 200.00', 'RV-COORD-2 paid HKD 0.00', 'Total paid HKD 200.00',
    ]));
    await submit();
    assert.equal(await state(), 'Submitted');
    await openClaim('Tess Park', coordinated);
    await finalize(true);
    seen.coordination = await table(page.locator('#decision'));
    await capture('02-coordination');

    const onBoundary = ['2026-07-11', '2026-07-12', '2026-07-13'].map((date, index) =>
      ['Follow-up', date, `RV-DAY-${29 + index}`, '500.00']);
    const ruled = await begin('2026-07-15', [...onBoundary, companion, inpatient]);
    for (const line of onBoundary) await attach('Receipt', followupReceipt(line), line[2]);
    await attach('Receipt', 'receipt-c-612.pdf', 'C-612');
    await attach('Receipt', 'receipt-h-610.pdf', 'H-610');
    await attach('Medical document', medical, 'H-610');
    await submit();
    assert.equal(await state(), 'Submitted');
    await openClaim('Tess Park', ruled);
    await finalize();
    seen.boundary = await table(page.locator('#decision'));
    await capture('03-boundary-and-companion');
    await openClaim('Mara Vale', ruled);
    const registeredPayee = await value('Registered payee');
    await link('Decision letter');
    const letter = { payee: await value('Payee'), rows: await table(page.locator('article')) };
    await capture('04-decision-letter');
    await link('← Back to claim');
    await link('Remittance advice');
    const remittance = { payee: await value('Payee'), rows: await table(page.locator('article')) };
    await capture('05-remittance');
    seen.notices = { registered_payee: registeredPayee, letter, remittance };

    const first = ['Inpatient', '2026-06-10', 'RV-REV-1', '1000.00', '200.00'];
    const second = ['Inpatient', '2026-06-10', 'RV-REV-2', '1000.00', '0.00'];
    const revised = await begin('2026-07-01', [first, second], '200.00');
    for (const [, date, id, amount] of [first, second]) {
      await attach('Receipt', syntheticDocument(`${id}.pdf`, [familyProvider, `Receipt ${id}`,
        `Robin Vale | ${date}`, `Inpatient ward treatment | HKD ${amount}`]), id);
    }
    await attach('Medical document', syntheticDocument('RV-stay-statement.pdf', [familyProvider, 'Robin Vale | inpatient care',
      'Admitted 10 June 2026 | discharged 12 June 2026', '10 June ward treatment invoiced as RV-REV-1 and RV-REV-2']));
    await attach('Other insurer summary', syntheticDocument('RV-revision-payment-summary.pdf', ['Kitebridge Medical Indemnity',
      'Settlement 24 June 2026 | Payee Mara Vale | Patient Robin Vale', 'Total paid HKD 200.00']));
    await submit();
    assert.equal(await state(), 'Submitted');
    await openClaim('Tess Park', revised);
    await setDate('2026-07-02');
    await page.getByText('Request information', { exact: true }).click();
    await fill(page, 'Information needed', 'Provide the current itemised statement and correct the two allocations.');
    await button('Send request');
    assert.equal(await state(), 'Information requested');
    await openClaim('Mara Vale', revised);
    await setDate('2026-07-03');
    await fill(expense(1), 'Other insurer paid', '0.00');
    await fill(expense(2), 'Other insurer paid', '200.00');
    await attach('Other insurer itemised statement', syntheticDocument('RV-revision-payment-detail.pdf', ['Kitebridge Medical Indemnity',
      '3 July 2026 | current issue | Payee Mara Vale | Patient Robin Vale', 'RV-REV-1 paid HKD 0.00',
      'RV-REV-2 paid HKD 200.00', 'Total paid HKD 200.00']));
    await submit(true);
    const eventDate = event => page.locator('#history li').filter({ hasText: event }).locator('time').getAttribute('datetime');
    const claimantDate = await eventDate('Resubmitted');
    await capture('06-claimant-resubmitted-history');
    await openClaim('Tess Park', revised);
    const assessorDate = await eventDate('Resubmitted');
    const snapshots = {};
    for (const revision of [1, 2]) {
      const summary = page.getByText(new RegExp(`^Revision ${revision} ·`));
      await summary.click();
      snapshots[revision] = { heading: await summary.innerText(), rows: await table(summary.locator('..')) };
    }
    await capture('07-assessor-revisions');
    await finalize(true);
    seen.revision = { claimant_date: claimantDate, assessor_date: assessorDate, snapshots,
      decision: await table(page.locator('#decision')), total: await page.locator('#decision .total').innerText() };
    await capture('08-corrected-awards');

    seen.duplicate = { original: ruled };
    for (const [label, reference] of [['exact', 'H-610'], ['variant', ' h-610 ']]) {
      const record = await begin('2026-07-16', [[inpatient[0], inpatient[1], reference, inpatient[3]]]);
      await attach('Receipt', 'receipt-h-610.pdf', reference);
      await attach('Medical document', medical, reference);
      await submit();
      const status = await state();
      const display = await main();
      if (status === 'Draft') assert.match(display, /receipt.*already/i);
      seen.duplicate[label] = { claim: record, status };
      await capture(`09-duplicate-${label}`);
    }
    await openClaim('Mara Vale', ruled);
    assert.equal(await state(), 'Partially approved');

    await stop();
    execFileSync(python, ['run.py', '--db', data, '--reset'], { cwd: workspace });
    await start();
    await login('Mara Vale');
    assert.equal(await page.getByRole('link', { name: /HF-C\d+/ }).count(), 0);
    assert.equal(await page.getByLabel('Lab date').inputValue(), expectedDate);
    await capture('10-reset-register');
    seen.reset = { date: expectedDate, visible_claims: 0 };
  } finally {
    writeFileSync(path.join(evidence, 'observed.json'), JSON.stringify(seen, null, 2) + '\n');
    if (context) await context.close();
    await stop();
  }

  const baseline = edition === 'harbor-fern-cove';
  assert.deepEqual(awards(seen.coordination), { 'RV-COORD-1': baseline ? 'HKD 600.00' : 'HKD 400.00', 'RV-COORD-2': 'HKD 600.00' });
  assert.deepEqual(awards(seen.boundary), { 'RV-DAY-29': 'HKD 500.00', 'RV-DAY-30': baseline ? 'HKD 500.00' : 'HKD 0.00',
    'RV-DAY-31': 'HKD 0.00', 'C-612': baseline ? 'HKD 0.00' : 'HKD 400.00', 'H-610': 'HKD 12,000.00' });
  assert.equal(seen.notices.registered_payee, 'Mara Vale');
  assert.equal(seen.notices.letter.payee, baseline ? 'Mara Vale' : 'Ellis Vale');
  assert.equal(seen.notices.remittance.payee, 'Mara Vale');
  assert.deepEqual(seen.notices.letter.rows, seen.boundary);
  assert.deepEqual(seen.notices.remittance.rows, baseline ? seen.boundary : seen.boundary.filter(row => row[4] !== 'HKD 0.00'));
  assert.equal(seen.revision.assessor_date, '2026-07-03');
  assert.equal(seen.revision.claimant_date, baseline ? '2026-07-03' : '2026-07-01');
  assert.deepEqual(seen.revision.snapshots[1].rows.map(row => row[3]), ['HKD 200.00', 'HKD 0.00']);
  assert.deepEqual(seen.revision.snapshots[2].rows.map(row => row[3]), ['HKD 0.00', 'HKD 200.00']);
  assert.deepEqual(awards(seen.revision.decision), { 'RV-REV-1': baseline ? 'HKD 1,000.00' : 'HKD 800.00',
    'RV-REV-2': baseline ? 'HKD 800.00' : 'HKD 1,000.00' });
  assert.equal(seen.revision.total, 'HKD 1,800.00 approved');
  assert.equal(seen.duplicate.exact.status, 'Draft');
  assert.equal(seen.duplicate.variant.status, baseline ? 'Draft' : 'Submitted');
  console.log(`${edition}: all paired witness assertions passed; ${seen.zip_sha256}`);
}

async function main() {
  const [, , inbox, out] = process.argv;
  assert(inbox && out, 'Usage: node golden/review/witness.cjs <archives directory> <new output directory>');
  mkdirSync(out, { recursive: false });
  const browser = await chromium.launch({ executablePath: process.env.HF_REVIEW_CHROMIUM });
  try {
    for (const edition of ['harbor-fern-cove', 'harbor-fern-dune']) await runArchive(browser, path.resolve(inbox), path.resolve(out), edition);
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
