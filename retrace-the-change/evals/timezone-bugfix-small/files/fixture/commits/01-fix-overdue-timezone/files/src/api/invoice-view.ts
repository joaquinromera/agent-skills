import { isOverdue } from '../invoices/overdue.ts';
import type { Account, Invoice } from '../invoices/types.ts';

export interface InvoiceView {
  number: string;
  amount: string;
  dueDate: string;
  overdue: boolean;
}

/** What the invoice page shows, including the red "overdue" badge. */
export function invoiceView(account: Account, invoice: Invoice, now: Date = new Date()): InvoiceView {
  return {
    number: invoice.number,
    amount: (invoice.amountCents / 100).toFixed(2),
    dueDate: invoice.dueDate,
    overdue: isOverdue(invoice, account.timeZone, now),
  };
}
