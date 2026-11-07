# Duplicate charge correction

A duplicate charge is the same one-time fee posted twice on one billing line in the same cycle. Compare charge code, amount, and effective date. If two rows match on all three, keep the earlier sequence and mark the later row for removal.

Do not submit a removal when an order is already in flight for that line. Wait until the open order completes, then include the line on the next correction file.

The correction file needs the account id, subscriber id, charge sequence, and a reason code of DUP_CHARGE. Drop any row whose amount is zero. A zero row is not a duplicate; it is a void that billing already reversed.

After submission, check the next cycle extract. The duplicate sequence should be absent. If it remains, raise a defect with the account id, both sequence numbers, and the cycle date. Do not submit the same removal again in the same cycle.
