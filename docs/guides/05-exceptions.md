# 5. Exceptions

An exception records that a control is knowingly not met, who at the client owns that
decision and when it must be looked at again. It never changes a status and never
raises the score; it is printed in the reports so that the gap is on record.

Open a client and its tab **Exceptions**.

![The exceptions register at 1440 px](../images/exceptions-1440.png)

## Read the register

- The verdict band: how many exceptions are open and overdue, how many are closed, and
  the next review date.
- **Reviews in the coming year** (shown while the register has an open exception): the year ahead as one line, today at its left end,
  each open exception due within the year a mark at its review date and those past
  their date stacked before today. An exception due more than a year away has no mark:
  the words beside the line count it as "later and not drawn". The words and the
  register under the line carry the same dates.
- The table lists the exceptions, open first, the earliest review date at the top:
  the control, the owner, the reason, the compensating control, the review date with
  how many days are left or late, and the state (**Open**, **Overdue** after the review
  date, **Closed**). Below 1280 px each exception is a card.

## Add an exception

1. In **Add an exception**, choose the **Control**.
2. Type the **Owner** (the person at the client who accepted the gap) and the **Review
   date** (after it the exception shows as overdue). The review date is today or a
   later day, at most 1830 days away (five years of 366 days): a date in the past is
   refused with "The review date is in the past. Choose today or a later day.", and a
   later one with "The review date is more than five years away."
3. Write the **Reason**, and the **Compensating control** if the client does something
   instead (leave it empty otherwise).
4. Press **Add the exception**. The page reloads with a message and the new row; the
   control page shows the exception from now on.

## Close an exception

Press **Close this exception** on its row. With script, the browser asks first ("Close
the exception for ...? It stays in the register as closed and no longer shows beside
the control."), and **Cancel** closes nothing; without script the exception closes at
once. Once closed, the row stays in the register as closed, and
the audit trail of the client records who closed it and when.

Next: [6. Reports and exports](06-reports-and-exports.md).
