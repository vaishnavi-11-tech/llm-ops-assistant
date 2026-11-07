# Skip accounts in collections

A mass change must not include an account that is in collections. Collections owns the balance, and a promo or charge update on that account fails at order time.

Before building the file, join the candidate accounts to the collections indicator. Remove every account where the indicator is Y. Also remove accounts with a bankruptcy hold.

Write the skipped account ids to a side report. The report is for the cycle owner, not for submission. The submission file contains only accounts that passed the skip rules.

If the collections indicator is null, treat it as unknown and skip the account. Unknown is not the same as clear. A later cycle can pick the account up once the indicator is N.
