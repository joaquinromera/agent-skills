import type { Invoice } from './types.ts';

const DAY_MS = 24 * 60 * 60 * 1000;

/** True when the invoice is unpaid and its due date has passed. */
export function isOverdue(invoice: Invoice, now: Date = new Date()): boolean {
  if (invoice.paidAt) return false;
  const due = new Date(invoice.dueDate);
  return now.getTime() > due.getTime() + DAY_MS - 1;
}

/** Whole days since the due date; 0 when the invoice isn't overdue. */
export function daysOverdue(invoice: Invoice, now: Date = new Date()): number {
  if (!isOverdue(invoice, now)) return 0;
  const due = new Date(invoice.dueDate);
  return Math.floor((now.getTime() - due.getTime()) / DAY_MS);
}
