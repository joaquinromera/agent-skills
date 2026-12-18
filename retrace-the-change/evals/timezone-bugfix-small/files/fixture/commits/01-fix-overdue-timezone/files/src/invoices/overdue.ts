import type { Invoice } from './types.ts';

const DAY_MS = 24 * 60 * 60 * 1000;
// en-CA formats dates as YYYY-MM-DD, so local dates compare correctly as strings.
const ISO_DATE_LOCALE = 'en-CA';

/** The calendar date, "YYYY-MM-DD", that `instant` falls on in `timeZone`. */
export function localDate(instant: Date, timeZone: string): string {
  const format = new Intl.DateTimeFormat(ISO_DATE_LOCALE, { timeZone, year: 'numeric', month: '2-digit', day: '2-digit' });
  return format.format(instant);
}

/** True when the invoice is unpaid and its due date has passed in the account's time zone. */
export function isOverdue(invoice: Invoice, timeZone: string, now: Date = new Date()): boolean {
  if (invoice.paidAt) return false;
  return localDate(now, timeZone) > invoice.dueDate;
}

/** Whole calendar days past the due date in the account's time zone; 0 when not overdue. */
export function daysOverdue(invoice: Invoice, timeZone: string, now: Date = new Date()): number {
  if (!isOverdue(invoice, timeZone, now)) return 0;
  return Math.round((Date.parse(localDate(now, timeZone)) - Date.parse(invoice.dueDate)) / DAY_MS);
}
