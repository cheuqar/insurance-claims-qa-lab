#!/usr/bin/env python3
"""Replay the instructor cases through Chromium against disposable local lab instances."""
import argparse
from contextlib import contextmanager, suppress
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import re
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import urlopen

from playwright.sync_api import Error as BrowserError, sync_playwright

GOLDEN = Path(__file__).resolve().parent
REPO = GOLDEN.parent
EXAMPLES = REPO / 'materials' / 'examples'
HOSPITAL = "Fernbridge Children's Centre"
ADULT_PROVIDER = 'Elder Quay Medical Centre'
ROBIN = ('Mara Vale', 'HF-2048', 'Robin Vale')
IVO = ('Ivo Reed', 'HF-3091', 'Ivo Reed')
ROBIN_LINES = [
    ('Inpatient', '2026-06-10', HOSPITAL, 'H-610', '12000.00', '6700.00'),
    ('Follow-up', '2026-06-20', HOSPITAL, 'F-620', '900.00', '300.00'),
    ('Companion', '2026-06-12', HOSPITAL, 'C-612', '400.00', '0.00'),
]
IVO_LINES = [('Inpatient', '2026-06-18', ADULT_PROVIDER, 'I-618', '1175.45', '0.00')]
CLAIM_ID = re.compile(r'HF-C\d+')


class Blocked(Exception):
    """A later step depends on a prior observed state."""


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(file, payload):
    file.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def has_money(text, amount):
    return bool(re.search(r'(?<![\d.])' + re.escape(amount).replace(',', ',?') + r'(?![\d.])', text))


def changed_payments(lines):
    return [(*row[:5], paid) for row, paid in zip(lines, ('7000.00', '0.00', '0.00'))]


@contextmanager
def server(profile, directory, log_path):
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        port = probe.getsockname()[1]
    origin = f'http://127.0.0.1:{port}'
    with log_path.open('wb') as log:
        process = subprocess.Popen(
            [sys.executable, 'run.py', '--profile', profile, '--port', str(port), '--db',
             str(directory / 'claims.sqlite3')], cwd=REPO, stdout=log, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise Blocked('SUT exited during launch; see server.log')
                try:
                    with urlopen(origin + '/login', timeout=1) as response:
                        if response.status == 200:
                            break
                except (URLError, TimeoutError):
                    time.sleep(0.1)
            else:
                raise Blocked('SUT never returned a successful login page; see server.log')
            yield origin
        finally:
            process.terminate()
            try:
                process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=8)


class Journey:
    def __init__(self, browser, origin, out):
        self.browser = browser
        self.origin = origin
        self.out = out
        self.steps = []
        self.network = []
        self.context = None
        self.page = None
        self.user = None

    def login(self, user):
        if self.context:
            self.context.close()
        self.context = self.browser.new_context(viewport={'width': 1440, 'height': 1000}, locale='en-GB')
        self.context.set_default_timeout(4500)
        self.page = self.context.new_page()
        self.user = user
        self.page.on('response', lambda r: self.network.append({
            'account': user, 'method': r.request.method, 'path': urlsplit(r.url).path, 'status': r.status
        }) if r.url.startswith(self.origin + '/') else None)
        self.page.goto(self.origin + '/login')
        button = self.page.get_by_role('button', name=user, exact=False)
        if button.count() == 0:
            self.page.get_by_role('link', name=user, exact=False).click()
        else:
            button.click()

    def button(self, name):
        self.page.get_by_role('button', name=name, exact=True).click()

    def link(self, name):
        self.page.get_by_role('link', name=name, exact=isinstance(name, str)).click()

    def field(self, name, scope=None):
        return (scope or self.page).get_by_label(name, exact=isinstance(name, str))

    def date(self, value):
        self.field('Lab date').fill(value)
        self.button('Set date')

    def cover(self, policy, member):
        self.page.goto(self.origin + '/')
        self.link(re.compile(r'New claim', re.I))
        self.field('Policy number').fill(policy)
        self.field('Insured person').fill(member)
        self.button('Confirm cover')

    def body(self):
        return self.page.locator('body').inner_text()

    def is_status(self, name):
        badge = self.page.locator('main .badge')
        return badge.count() == 1 and badge.inner_text().strip().casefold() == name.casefold()

    def check(self, name, outcome, note, *, screenshot=True):
        stem = f'{len(self.steps) + 1:02d}-{name.replace(".", "-")}'
        evidence = []
        if self.page and not self.page.is_closed():
            dom = self.out / (stem + '.txt')
            visible = self.body()
            dom.write_text(visible + '\n', encoding='utf-8')
            evidence.append(dom.name)
            if screenshot:
                png = self.out / (stem + '.png')
                self.page.screenshot(path=png, full_page=True, animations='disabled')
                evidence.append(png.name)
        self.steps.append({'check': name, 'outcome': 'pass' if outcome is True else 'fail' if outcome is False else outcome,
                           'note': note, 'account': self.user, 'utc': now(), 'evidence': evidence,
                           'url_path': urlsplit(self.page.url).path if self.page else None})

    def claim_id(self):
        for candidate in (self.page.url, self.body()):
            match = CLAIM_ID.search(candidate)
            if match:
                return match.group()
        raise Blocked('No claim reference visible in current claim')

    def claim(self, actor, identifier):
        self.login(actor)
        link = self.page.get_by_role('link', name=re.compile(identifier, re.I))
        if link.count() == 0 and actor == 'Tess Park':
            link_queue = self.page.get_by_role('link', name='Review queue', exact=False)
            if link_queue.count():
                link_queue.first.click()
        self.page.get_by_role('link', name=re.compile(identifier, re.I)).first.click()

    def start(self, member_set, date):
        user, policy, member = member_set
        self.login(user)
        self.date(date)
        self.cover(policy, member)
        self.button('Start claim')

    def add_lines(self, stay, lines, *, other=False, total='7000.00'):
        self.field('Admission date').fill(stay[0])
        self.field('Discharge date').fill(stay[1])
        self.set_other(other)
        for index, line in enumerate(lines, start=1):
            if index > 1:
                self.button('Add expense')
            group = self.page.get_by_role('group', name=f'Expense {index}', exact=True)
            kind, date, provider, reference, charge, paid = line
            self.field('Expense type', group).select_option(label=kind)
            self.field('Service date', group).fill(date)
            self.field('Provider', group).fill(provider)
            self.field('Receipt reference', group).fill(reference)
            self.field('Claimed amount', group).fill(charge)
            self.paid(index, paid, optional=not other)
        if other:
            self.total().fill(total)
        self.button('Save draft')

    def set_other(self, other):
        choice = 'Yes' if other else 'No'
        select = self.page.get_by_role('combobox', name='Other insurance', exact=True)
        if select.count():
            select.select_option(label=choice)
        else:
            group = self.page.get_by_role('group', name='Other insurance', exact=True)
            (group if group.count() else self.page).get_by_role('radio', name=re.compile(r'^' + choice + r'\b')).check()

    def paid(self, index, value, optional=False):
        group = self.page.get_by_role('group', name=f'Expense {index}', exact=True)
        field = self.field(re.compile(r'Other insurer paid', re.I), group)
        if optional and (field.count() == 0 or not field.first.is_editable()):
            return
        field.first.fill(value)

    def total(self):
        return self.field(re.compile(r'(?:Other insurer total paid|Total paid by other insurer)', re.I))

    def upload(self, kind, filename, reference=''):
        path = EXAMPLES / filename if isinstance(filename, str) else filename
        self.field('Evidence type').select_option(label=kind)
        self.field(re.compile(r'Associated receipt reference', re.I)).fill(reference)
        self.page.locator('input[type="file"]').set_input_files(path)
        self.button('Upload attachment')
        self.page.get_by_text(path.name, exact=False).first.wait_for(state='visible')

    def submit(self, correction=False):
        self.field(re.compile(r'Filing declaration|I confirm', re.I)).check()
        self.button('Resubmit claim' if correction else 'Submit claim')

    def request(self, note):
        self.page.get_by_text('Request information', exact=True).click()
        self.field('Information needed').fill(note)
        self.button('Send request')

    def decide(self, *, confirm=False):
        opened = self.page.get_by_text('Record decision', exact=True)
        if not opened.count():
            return False
        opened.click()
        if confirm:
            self.field(re.compile(r'Itemised allocations confirmed', re.I)).check()
        action = self.page.get_by_role('button', name='Finalize decision', exact=True)
        if not action.count() or not action.is_enabled():
            return False
        action.click()
        return True

    def stay(self, identifier):
        if self.claim_id() != identifier:
            raise Blocked('The next step requires the same claim reference')

    def need(self, condition, message):
        if not condition:
            raise Blocked(message)


ROBIN_STAY = ('2026-06-10', '2026-06-12')
IVO_STAY = ('2026-06-18', '2026-06-19')


def robin_evidence(journey, july=False, issue='02'):
    for reference in ('H-610', 'F-620', 'C-612'):
        journey.upload('Receipt', 'receipt-' + reference.lower() + '.pdf', reference)
    journey.upload('Other insurer summary', 'kitebridge-payment-summary.pdf')
    if july:
        journey.upload('Medical document', 'inpatient-statement-h-610.pdf', 'H-610')
        journey.upload('Other insurer itemised statement', f'kitebridge-itemised-statement-{issue}.pdf')


def ivo_evidence(journey, med, reference='I-618'):
    journey.upload('Receipt', 'receipt-i-618.pdf', reference)
    if med:
        journey.upload('Medical document', 'inpatient-statement-i-618.pdf', reference)


def table_value(scope, reference, column):
    for table in scope.get_by_role('table').all():
        header = table.get_by_role('columnheader').all_inner_texts()
        matching = [index for index, label in enumerate(header) if re.search(column, label, re.I)]
        if not matching:
            continue
        for row in table.get_by_role('row').filter(has_text=reference).all():
            cells = row.locator('th, td').all_inner_texts()
            if len(cells) == len(header) and cells != header:
                return cells[matching[0]].strip()
    return None


def award_lines(scope, expected):
    lines = []
    for reference, amount in expected:
        observed = table_value(scope, reference, r'award|approved|reimbursement')
        reason = table_value(scope, reference, r'reason')
        lines.append({'receipt': reference, 'expected': amount, 'observed_award': observed,
                      'observed_reason': reason, 'match': bool(observed and has_money(observed, amount))})
    return lines


def event_dates(page, name):
    entries = page.locator('#history .history > li')
    chosen = entries.filter(has=page.get_by_text(name, exact=True))
    return [time.get_attribute('datetime') for time in chosen.locator('time').all()]


def revision_observation(page, version_number):
    summary = page.get_by_text(re.compile(r'^Revision ' + str(version_number) + r'\b'))
    if not summary.count():
        return {'label': None, 'paid': []}
    summary.first.click()
    detail = summary.first.locator('xpath=ancestor::details[1]')
    paid = [table_value(detail, ref, r'other insurer paid') for ref in ('H-610', 'F-620', 'C-612')]
    return {'label': summary.first.inner_text(), 'paid': paid}


def g01(j):
    j.login(ROBIN[0])
    j.date('2026-06-30')
    j.cover(ROBIN[1], ROBIN[2])
    text = j.body()
    role_pairs = {'Policy number': 'HF-2048', 'Insured person': 'Robin Vale', 'Policyholder': 'Ellis Vale',
                  'Applicant': 'Mara Vale', 'Registered payee': 'Mara Vale'}
    start = bool(re.search(r'1 Jan(?:uary)?(?: 2026|\s*[-–])|2026-01-01', text))
    end = bool(re.search(r'31 Dec(?:ember)? 2026|2026-12-31', text))
    roles = {label: f'{label}\n{value}' in text for label, value in role_pairs.items()}
    j.check('G01.cover', all(roles.values()) and start and end,
            {'displayed_policy_roles_match': roles, 'visible_cover_start': start, 'visible_cover_end': end})
    j.button('Start claim')
    j.add_lines(ROBIN_STAY, ROBIN_LINES, other=True)
    robin_evidence(j)
    identifier = j.claim_id()
    j.claim(ROBIN[0], identifier)
    j.stay(identifier)
    reopened = j.body()
    values = []
    for number in range(1, 4):
        group = j.page.get_by_role('group', name=f'Expense {number}', exact=True)
        values.append([j.field('Claimed amount', group).input_value(),
                       j.field(re.compile(r'Other insurer paid', re.I), group).input_value()])
    total = j.total().input_value()
    download_match = False
    receipt_link = j.page.get_by_role('link', name=re.compile(r'receipt-h-610\.pdf', re.I))
    if receipt_link.count():
        with j.page.expect_download() as download:
            receipt_link.first.click()
        download_match = digest(download.value.path()) == digest(EXAMPLES / 'receipt-h-610.pdf')
    expected = [[float(row[4]), float(row[5])] for row in ROBIN_LINES]
    amount_match = [[float(charge or 0), float(paid or 0)] for charge, paid in values] == expected
    receipt_names = ('receipt-h-610.pdf', 'receipt-f-620.pdf', 'receipt-c-612.pdf', 'kitebridge-payment-summary.pdf')
    j.check('G01.reopen', amount_match and float(total) == 7000 and download_match
            and all(name in reopened for name in receipt_names),
            {'claim': identifier, 'charge_and_paid_values': values, 'total': total, 'download_sha256_match': download_match})
    j.submit()
    submitted = j.is_status('Submitted')
    j.check('G01.initial', submitted, {'claim': identifier, 'lab_date': '2026-06-30'})
    j.need(submitted, 'Initial filing is needed for the assessor journey')
    j.claim('Tess Park', identifier)
    decided_action = j.decide()
    text = j.body()
    blocked = j.is_status('Submitted') and 'Remittance advice' not in text
    j.check('G01.before-decision', blocked, {'clicked_finalize': decided_action, 'claim_remains_submitted': blocked})
    j.need(blocked, 'A prematurely decided case cannot be returned')
    j.date('2026-07-02')
    note = 'Please send the inpatient care statement and the latest Kitebridge itemised allocations.'
    j.request(note)
    j.claim(ROBIN[0], identifier)
    requested = j.is_status('Information requested') and note in j.body()
    j.check('G01.return', requested, {'claim': identifier, 'request': note})
    j.need(requested, 'Return must be visible for applicant correction')
    j.date('2026-07-04')
    j.upload('Other insurer itemised statement', 'kitebridge-itemised-statement-01.pdf')
    j.upload('Other insurer itemised statement', 'kitebridge-itemised-statement-02.pdf')
    j.upload('Medical document', 'inpatient-statement-h-610.pdf', 'H-610')
    for index, line in enumerate(changed_payments(ROBIN_LINES), 1):
        j.paid(index, line[5])
    j.submit(correction=True)
    j.stay(identifier)
    j.need(j.is_status('Resubmitted'), 'Correction must be filed before assessing history or deciding')
    j.claim('Tess Park', identifier)
    first = revision_observation(j.page, 1)
    latest = revision_observation(j.page, 2)
    submitted_dates = event_dates(j.page, 'Submitted')
    resubmitted_dates = event_dates(j.page, 'Resubmitted')
    old_paid = all(has_money(value or '', amount) for value, amount in zip(first['paid'], ('6,700.00', '300.00', '0.00'))) and len(first['paid']) == 3
    new_paid = all(has_money(value or '', amount) for value, amount in zip(latest['paid'], ('7,000.00', '0.00', '0.00'))) and len(latest['paid']) == 3
    j.check('G01.revisions', submitted_dates == ['2026-06-30'] and resubmitted_dates == ['2026-07-04']
            and old_paid and new_paid and note in j.body(),
            {'claim': identifier, 'submitted_event_dates': submitted_dates, 'resubmitted_event_dates': resubmitted_dates,
             'first_revision': first, 'latest_revision': latest})
    j.decide(confirm=True)
    j.claim(ROBIN[0], identifier)
    applicant_first = event_dates(j.page, 'Submitted')
    applicant_return = event_dates(j.page, 'Resubmitted')
    j.check('G01.applicant-history', applicant_first == ['2026-06-30'] and applicant_return == ['2026-07-04'],
            {'claim': identifier, 'submitted_event_dates': applicant_first, 'resubmitted_event_dates': applicant_return})
    expected_awards = [('H-610', '5,000.00'), ('F-620', '600.00'), ('C-612', '0.00')]
    text = j.body()
    award_summary = award_lines(j.page.locator('#decision'), expected_awards)
    case_pass = j.is_status('Partially approved') and has_money(text, '5,600.00') and all(row['match'] and row['observed_reason'] for row in award_summary)
    j.check('G01.decision', case_pass, {'claim': identifier, 'awards': award_summary})
    for check, link in (('G01.letter', 'Decision letter'), ('G01.remittance', 'Remittance advice')):
        details_url = j.page.url
        j.link(link)
        text = j.body()
        itemised_rows = award_lines(j.page.locator('.printable'), expected_awards)
        payee = 'Mara Vale' in j.page.locator('dt').filter(has_text='Payee').locator('xpath=following-sibling::dd[1]').all_inner_texts()
        valid = payee and all(row['match'] and row['observed_reason'] for row in itemised_rows) and has_money(text, '5,600.00')
        j.check(check, valid, {'names_registered_payee': payee, 'itemised_rows': itemised_rows})
        j.page.goto(details_url)


def g02(j):
    j.login('Ellis Vale')
    j.cover(ROBIN[1], ROBIN[2])
    denied = not j.page.get_by_role('button', name='Start claim').count()
    j.check('G02.holder', denied, 'Policyholder without filing authority attempted Robin cover.')
    j.login(ROBIN[0])
    j.cover(ROBIN[1], IVO[2])
    wrong_member = not j.page.get_by_role('button', name='Start claim').count()
    j.check('G02.member-wrong-match', wrong_member, {'policy': ROBIN[1], 'searched_member': IVO[2]})
    j.login(IVO[0])
    j.cover(ROBIN[1], ROBIN[2])
    wrong_claimant = not j.page.get_by_role('button', name='Start claim').count()
    j.check('G02.member-unrelated', wrong_claimant, {'policy': ROBIN[1], 'searched_member': ROBIN[2]})
    j.start(ROBIN, '2026-07-01')
    robin_url = j.page.url
    j.login(IVO[0])
    response = j.page.goto(robin_url)
    wrong_reader = response.status in (403, 404) and 'Robin Vale' not in j.body()
    j.check('G02.member', wrong_member and wrong_claimant and wrong_reader,
            {'wrong_member_denied': wrong_member, 'unrelated_claimant_denied': wrong_claimant,
             'unrelated_reader_denied': wrong_reader, 'unrelated_reader_status': response.status})
    j.start(IVO, '2026-07-01')
    j.add_lines(IVO_STAY, IVO_LINES)
    ivo_evidence(j, True)
    j.submit()
    identifier = j.claim_id()
    accepted = j.is_status('Submitted')
    j.need(accepted, 'Opening the submitted adult claim depends on successful filing')
    details_url = j.page.url
    j.login(ROBIN[0])
    response = j.page.goto(details_url)
    cross_access_refused = response.status in (403, 404) and 'I-618' not in j.body()
    j.check('G02.adult-unauthorized-view', cross_access_refused, {'status': response.status, 'claim': identifier})
    j.claim('Tess Park', identifier)
    assessor_can_view = identifier in j.body() and 'I-618' in j.body()
    j.check('G02.adult', accepted and cross_access_refused and assessor_can_view,
            {'claim': identifier, 'self_filed': accepted, 'representative_refused': cross_access_refused,
             'assessor_can_view': assessor_can_view})


def g03(j):
    j.start(IVO, '2026-07-01')
    j.add_lines(IVO_STAY, IVO_LINES)
    ivo_evidence(j, False)
    j.submit()
    text = j.body()
    filed = j.is_status('Submitted')
    missing = bool(re.search(r'(?:require|attach|add|missing|upload).*?(?:medical document|provider-issued)|(?:medical document|provider-issued).*?(?:require|missing)', text, re.I))
    j.check('G03.missing', not filed and missing, {'submitted': filed, 'medical_document_feedback': missing})
    if filed:
        # The erroneous filing remains evidence. Restart the positive control as a new clean run if needed.
        raise Blocked('Missing-document probe already filed. Positive control is independently exercised in G02.')
    ivo_evidence(j, True)
    j.submit()
    identifier = j.claim_id()
    submitted = j.is_status('Submitted')
    j.need(submitted, 'Valid inpatient filing is needed for award assessment')
    j.claim('Tess Park', identifier)
    j.decide()
    awards = award_lines(j.page.locator('#decision'), [('I-618', '1,175.45')])
    j.check('G03.complete', j.is_status('Approved') and bool(awards[0]['match']),
            {'claim': identifier, 'lines': awards})


def g04(j):
    j.start(ROBIN, '2026-07-04')
    j.add_lines(ROBIN_STAY, changed_payments(ROBIN_LINES), other=True)
    robin_evidence(j, july=True)
    j.total().fill('7000.01')
    j.submit()
    rejected = j.is_status('Draft')
    j.check('G04.total', rejected, {'declared': '7000.01', 'line_total': '7000.00', 'still_draft': rejected})
    j.need(rejected, 'Compound control requires the original editable draft')
    j.paid(1, '13000.00')
    j.total().fill('13000.00')
    j.submit()
    rejected = j.is_status('Draft')
    j.check('G04.over', rejected, {'line_charge': '12000.00', 'line_paid': '13000.00', 'still_draft': rejected})
    j.need(rejected, 'Compound control requires the original editable draft')
    j.paid(1, '7000.00')
    j.total().fill('7000.00')
    followup = j.page.get_by_role('group', name='Expense 2', exact=True)
    j.field('Claimed amount', followup).fill('0.00')
    j.submit()
    rejected = j.is_status('Draft')
    j.check('G04.zero', rejected, {'followup_charge': '0.00', 'still_draft': rejected})
    j.need(rejected, 'Corrected positive control needs an editable draft')
    j.field('Claimed amount', followup).fill('900.00')
    j.submit()
    j.check('G04.valid', j.is_status('Submitted'), 'Corrected source amounts and complete evidence.')


def g05(j):
    j.start(IVO, '2026-07-01')
    j.add_lines(IVO_STAY, IVO_LINES)
    ivo_evidence(j, True)
    j.submit()
    original = j.claim_id()
    j.need(j.is_status('Submitted'), 'Duplicate probe requires a filed control claim')
    j.start(IVO, '2026-07-01')
    changed = ('Inpatient', '2026-06-18', '  elder quay medical centre  ', '  i-618  ', '1175.45', '0.00')
    j.add_lines(IVO_STAY, [changed])
    ivo_evidence(j, True, changed[3])
    # Reapply spaces immediately before filing in case Save draft trimmed them.
    group = j.page.get_by_role('group', name='Expense 1', exact=True)
    j.field('Provider', group).fill(changed[2])
    j.field('Receipt reference', group).fill(changed[3])
    j.submit()
    second = j.claim_id()
    refused = j.is_status('Draft') and bool(re.search(r'duplicate|already\s+(?:reported|recorded|used|claimed|filed)', j.body(), re.I))
    j.check('G05.duplicate-attempt', refused, {'first_claim': original, 'second_claim': second, 'format_only_variant': list(changed[2:4])})
    j.claim(IVO[0], original)
    unchanged = j.is_status('Submitted') and 'I-618' in j.body()
    j.check('G05.duplicate', refused and unchanged, {'original_still_submitted': unchanged, 'second_filing_refused': refused})


def write_receipt(path, reference, date):
    """Create a small original PDF for the four hypothetical follow-up boundary lines."""
    rows = ["Harbor Fern QA Lab - synthetic provider receipt", "Fernbridge Children's Centre",
            f'Receipt {reference}', 'Robin Vale', f'Service date {date}',
            'Related post-discharge follow-up, HKD 900.00 paid']
    stream = ('BT /F1 14 Tf 56 720 Td 21 TL ' + ' T* '.join(f'({row}) Tj' for row in rows) + ' ET').encode('ascii')
    objects = [b'<< /Type /Catalog /Pages 2 0 R >>', b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
               b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
               b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
               f'<< /Length {len(stream)} >>\nstream\n'.encode('ascii') + stream + b'\nendstream']
    pdf = bytearray(b'%PDF-1.4\n')
    offsets = [0]
    for number, obj in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf.extend(f'{number} 0 obj\n'.encode('ascii') + obj + b'\nendobj\n')
    pointer = len(pdf)
    pdf.extend(f'xref\n0 {len(offsets)}\n0000000000 65535 f \n'.encode('ascii'))
    for offset in offsets[1:]:
        pdf.extend(f'{offset:010d} 00000 n \n'.encode('ascii'))
    pdf.extend(f'trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{pointer}\n%%EOF\n'.encode('ascii'))
    path.write_bytes(pdf)


def file_followups(j, probes):
    j.start(ROBIN, '2026-07-15')
    lines = [('Follow-up', date, HOSPITAL, ref, '900.00', '0.00') for date, ref in probes]
    j.add_lines(ROBIN_STAY, lines)
    with TemporaryDirectory(prefix='golden-receipts-') as temporary:
        for date, reference in probes:
            fixture = Path(temporary) / (reference + '.pdf')
            write_receipt(fixture, reference, date)
            j.upload('Receipt', fixture, reference)
    j.submit()
    return j.claim_id()


def check_notice_parity(j, references):
    decision = j.page.locator('#decision')
    fields = (r'award|approved|reimbursement', r'reason')
    determinations = {ref: [table_value(decision, ref, field) for field in fields] for ref in references}
    for check, title in [('G06.letter', 'Decision letter'), ('G06.remittance', 'Remittance advice')]:
        case_url = j.page.url
        j.link(title)
        notice = j.page.locator('.printable')
        observed = {ref: [table_value(notice, ref, field) for field in fields] for ref in references}
        recipient = notice.locator('dt').filter(has_text='Payee').locator('xpath=following-sibling::dd[1]').all_inner_texts()
        matches = determinations == observed and all(all(values) for values in determinations.values())
        j.check(check, matches and recipient == ['Mara Vale'],
                {'case_determination': determinations, 'notice_determination': observed, 'payee': recipient})
        j.page.goto(case_url)


def g06(j):
    probes = [('2026-06-12', 'QAD00'), ('2026-06-13', 'QAD01'), ('2026-07-12', 'QAD30'), ('2026-07-13', 'QAD31')]
    identifier = file_followups(j, probes)
    if j.is_status('Submitted'):
        j.claim('Tess Park', identifier)
        j.decide()
        expected = [('QAD00', '0.00'), ('QAD01', '600.00'), ('QAD30', '600.00'), ('QAD31', '0.00')]
        awards = award_lines(j.page.locator('#decision'), expected)
        j.check('G06.followup', has_money(j.body(), '1,200.00') and all(row['match'] for row in awards), awards)
        j.claim(ROBIN[0], identifier)
        check_notice_parity(j, ['QAD00', 'QAD01', 'QAD30', 'QAD31'])
    else:
        j.check('G06.followup-intake', 'observation', 'Mixed boundary set did not file. Positive and dated refusals are being checked separately.')
        positive = [('2026-06-13', 'QAP01'), ('2026-07-12', 'QAP30')]
        positive_id = file_followups(j, positive)
        j.need(j.is_status('Submitted'), 'The independent valid follow-up boundaries did not file')
        j.claim('Tess Park', positive_id)
        j.decide()
        paid = award_lines(j.page.locator('#decision'), [('QAP01', '600.00'), ('QAP30', '600.00')])
        j.check('G06.followup-positive', all(row['match'] for row in paid), paid)
        negatives = []
        for date, ref in [('2026-06-12', 'QAN00'), ('2026-07-13', 'QAN31')]:
            negative_id = file_followups(j, [(date, ref)])
            if j.is_status('Submitted'):
                j.claim('Tess Park', negative_id)
                j.decide()
                zero = award_lines(j.page.locator('#decision'), [(ref, '0.00')])
                correct = bool(zero[0]['match'])
                observed = zero[0]
            else:
                correct = bool(re.search(r'follow-up.*(?:after discharge|within 30|ineligible|outside)|outside.*follow-up', j.body(), re.I))
                observed = {'reference': ref, 'date_specific_refusal': correct}
            negatives.append(correct)
            j.check(f'G06.followup-{ref.lower()}', correct, observed)
        j.check('G06.followup', all(row['match'] for row in paid) and all(negatives),
                'Both positive boundary awards checked separately from the two ineligible lines.')
    j.start(IVO, '2026-07-15')
    j.add_lines(IVO_STAY, [('Inpatient', '2026-06-17', *IVO_LINES[0][2:])])
    ivo_evidence(j, True)
    j.submit()
    identifier = j.claim_id()
    if j.is_status('Submitted'):
        j.claim('Tess Park', identifier)
        j.decide()
        awards = award_lines(j.page.locator('#decision'), [('I-618', '0.00')])
        j.check('G06.inpatient', j.is_status('Declined') and bool(awards[0]['match']), awards)
    else:
        j.check('G06.inpatient', j.is_status('Draft') and bool(re.search(r'(?:admission|inpatient stay|discharge)', j.body(), re.I)),
                'Off-stay inpatient rejected during intake.')


def g07(j):
    j.start(IVO, '2026-06-30')
    j.add_lines(IVO_STAY, IVO_LINES)
    ivo_evidence(j, False)
    j.submit()
    identifier = j.claim_id()
    j.need(j.is_status('Submitted'), 'Transition scenario requires a valid June 30 filing')
    j.claim('Tess Park', identifier)
    j.date('2026-07-02')
    j.request('Please attach a second copy of receipt I-618 to this case.')
    j.claim(IVO[0], identifier)
    j.date('2026-07-04')
    ivo_evidence(j, False)
    j.submit(correction=True)
    accepted = j.is_status('Resubmitted')
    recorded = event_dates(j.page, 'Resubmitted')
    j.check('G07.transition', 'needs-business-confirmation',
            {'claim': identifier, 'accepted_without_separate_medical_document': accepted,
             'attempt_date': '2026-07-04', 'recorded_resubmission_dates': recorded,
             'missing_rule': 'Whether a returned June claim resubmitted in July is newly received for July inpatient evidence.'})
    expected = ['2026-07-04'] if accepted else []
    j.check('G07.applicant-history', recorded == expected,
            {'claim': identifier, 'expected_resubmission_dates': expected, 'recorded_resubmission_dates': recorded},
            screenshot=False)


def g08(j):
    j.start(ROBIN, '2026-07-03')
    j.add_lines(ROBIN_STAY, ROBIN_LINES, other=True)
    robin_evidence(j, july=True, issue='01')
    j.submit()
    identifier = j.claim_id()
    j.need(j.is_status('Submitted'), 'The fresh filed case is needed before assessing cap order')
    j.claim('Tess Park', identifier)
    j.decide(confirm=True)
    decision = j.page.locator('#decision')
    award = award_lines(decision, [('F-620', '600.00')])[0]
    allocation = table_value(decision, 'F-620', r'other insurer paid')
    j.check('G08.cap-order', award['match'] and has_money(allocation or '', '300.00'),
            {'claim': identifier, 'current_statement': 'KB-8264 issue 01 as of July 3',
             'decision_allocation': allocation, 'followup': award})


CASES = {'G01': g01, 'G02': g02, 'G03': g03, 'G04': g04, 'G05': g05, 'G06': g06, 'G07': g07, 'G08': g08}



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', choices=('baseline', 'challenge', 'both'), default='both')
    parser.add_argument('--case', choices=CASES, action='append', help='Repeat for individual cases. Default runs all.')
    parser.add_argument('--out-dir', required=True, type=Path, help='New directory for immutable run artifacts')
    parser.add_argument('--sut-ref', default='working-tree', help='Instructor supplied release or candidate revision')
    options = parser.parse_args()
    options.out_dir.mkdir(parents=True, exist_ok=False)
    profiles = ['baseline', 'challenge'] if options.profile == 'both' else [options.profile]
    chosen = options.case or list(CASES)
    source_versions = {}
    for pin in (GOLDEN / 'source-sha256.txt').read_text(encoding='utf-8').splitlines():
        expected, name = pin.split(maxsplit=1)
        source = REPO / name
        actual = digest(source) if source.is_file() else None
        source_versions[name] = {'matches_frozen_source': actual == expected, 'sha256': actual}
    manifest = {'started_utc': now(), 'python_version': sys.version.split()[0], 'playwright_version': version('playwright'),
                'sut_ref': options.sut_ref, 'profiles': profiles, 'cases': chosen, 'cases_sha256': digest(GOLDEN / 'cases.md'),
                'sources_sha256': digest(GOLDEN / 'source-sha256.txt'),
                'followup_expectations_sha256': digest(GOLDEN / 'follow-up.md'), 'material_versions': source_versions, 'runner_sha256': digest(Path(__file__)), 'runs': []}
    write_json(options.out_dir / 'manifest.json', manifest)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        manifest['chromium_version'] = browser.version
        write_json(options.out_dir / 'manifest.json', manifest)
        for profile in profiles:
            for case in chosen:
                out = options.out_dir / profile / case
                out.mkdir(parents=True)
                outcome = 'complete'
                reason = None
                journey = None
                try:
                    with TemporaryDirectory(prefix='golden-db-') as temporary:
                        with server(profile, Path(temporary), out / 'server.log') as origin:
                            journey = Journey(browser, origin, out)
                            try:
                                CASES[case](journey)
                            except Exception as failure:
                                outcome = 'blocked' if isinstance(failure, Blocked) else 'runner-error'
                                reason = str(failure).replace(str(REPO), '<repo>').replace(str(Path.home()), '<home>')
                                with suppress(BrowserError):
                                    journey.check(case + '.execution', outcome, reason)
                            finally:
                                if journey.context:
                                    journey.context.close()
                except Blocked as failure:
                    outcome, reason = 'blocked', str(failure)
                results = {'profile': profile, 'case': case, 'execution': outcome, 'execution_reason': reason,
                           'checks': journey.steps if journey else [], 'browser_requests': journey.network if journey else []}
                write_json(out / 'result.json', results)
                manifest['runs'].append({'profile': profile, 'case': case, 'execution': outcome,
                                         'result': f'{profile}/{case}/result.json'})
                write_json(options.out_dir / 'manifest.json', manifest)
                print(f'{profile} {case} {outcome}: ' + ', '.join(f'{step["check"]}={step["outcome"]}' for step in results['checks']), flush=True)
        browser.close()
    manifest['finished_utc'] = now()
    manifest['sha256'] = {path.relative_to(options.out_dir).as_posix(): digest(path)
                          for path in sorted(options.out_dir.rglob('*')) if path.is_file() and path.name != 'manifest.json'}
    write_json(options.out_dir / 'manifest.json', manifest)
    return 1 if any(run['execution'] != 'complete' for run in manifest['runs']) else 0


if __name__ == '__main__':
    raise SystemExit(main())
