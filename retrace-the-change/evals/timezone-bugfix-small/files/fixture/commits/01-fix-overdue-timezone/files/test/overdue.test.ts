import { test } from 'node:test';
import assert from 'node:assert/strict';
import { daysOverdue, isOverdue } from '../src/invoices/overdue.ts';

const invoice = { number: 'A-1', accountId: 'acc-1', amountCents: 10_000, dueDate: '2026-10-31' };
const UTC = 'UTC';
const BUENOS_AIRES = 'America/Argentina/Buenos_Aires';
const TOKYO = 'Asia/Tokyo';

test('not overdue on the due date', () => {
  assert.equal(isOverdue(invoice, UTC, new Date('2026-10-31T12:00:00Z')), false);
});

test('overdue the day after', () => {
  assert.equal(isOverdue(invoice, UTC, new Date('2026-11-01T12:00:00Z')), true);
});

test('paid invoices are never overdue', () => {
  const paid = { ...invoice, paidAt: new Date('2026-10-30T00:00:00Z') };
  assert.equal(isOverdue(paid, UTC, new Date('2026-12-01T00:00:00Z')), false);
});

test('counts whole days overdue', () => {
  assert.equal(daysOverdue(invoice, UTC, new Date('2026-11-03T12:00:00Z')), 3);
});

test('still due at 9:30 pm on the due date in Buenos Aires', () => {
  // 00:30 UTC on Nov 1 is 21:30 on Oct 31 in Buenos Aires (UTC-3).
  assert.equal(isOverdue(invoice, BUENOS_AIRES, new Date('2026-11-01T00:30:00Z')), false);
});

test('overdue after midnight in Tokyo while it is still the due date in UTC', () => {
  // 15:30 UTC on Oct 31 is 00:30 on Nov 1 in Tokyo (UTC+9).
  assert.equal(isOverdue(invoice, TOKYO, new Date('2026-10-31T15:30:00Z')), true);
});
