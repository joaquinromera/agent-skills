import { daysOverdue, isOverdue } from './overdue.ts';
import type { Account, Invoice } from './types.ts';

/** One reminder line per overdue invoice of the account, for the evening batch. */
export function remindersFor(account: Account, invoices: Invoice[], now: Date = new Date()): string[] {
  return invoices
    .filter((invoice) => invoice.accountId === account.id && isOverdue(invoice, account.timeZone, now))
    .map((invoice) => `Invoice ${invoice.number} is ${daysOverdue(invoice, account.timeZone, now)} day(s) overdue`);
}
