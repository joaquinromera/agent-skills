export interface Account {
  id: string;
  name: string;
  /** IANA time zone the account is billed in, e.g. "America/Argentina/Buenos_Aires". */
  timeZone: string;
}

export interface Invoice {
  number: string;
  accountId: string;
  amountCents: number;
  /** Calendar date the invoice is due, "YYYY-MM-DD", in the account's time zone. */
  dueDate: string;
  paidAt?: Date;
}
