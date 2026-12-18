import { test } from 'node:test';
import assert from 'node:assert/strict';
import { daysOverdue, isOverdue } from '../src/invoices/overdue.ts';

const invoice = { number: 'A-1', accountId: 'acc-1', amountCents: 10_000, dueDate: '2026-10-31' };

test('not overdue on the due date', () => {
  assert.equal(isOverdue(invoice, new Date('2026-10-31T12:00:00Z')), false);
});

test('overdue the day after', () => {
  assert.equal(isOverdue(invoice, new Date('2026-11-01T12:00:00Z')), true);
});

test('paid invoices are never overdue', () => {
  const paid = { ...invoice, paidAt: new Date('2026-10-30T00:00:00Z') };
  assert.equal(isOverdue(paid, new Date('2026-12-01T00:00:00Z')), false);
});

test('counts whole days overdue', () => {
  assert.equal(daysOverdue(invoice, new Date('2026-11-03T12:00:00Z')), 3);
});
