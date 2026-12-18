# #88 Customers in Argentina get "overdue" reminders on the day the invoice is due

**Labels:** bug, billing

Since reminders moved to the evening batch (2.3.0), customers in Buenos Aires get
"Invoice A-123 is 0 day(s) overdue" at around 9 pm on the due date, and the
invoice page shows the red overdue badge from that time too. Support has had a
dozen complaints this week.

Expected: an invoice only becomes overdue once its due date has passed in the
customer's own time zone.
