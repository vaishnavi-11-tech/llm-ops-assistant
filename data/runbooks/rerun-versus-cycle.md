# Rerun versus main cycle

The main cycle is the scheduled bill run for the calendar period. A rerun is a second execution after the main cycle, used only for accounts that failed or were excluded.

Do not mix main-cycle accounts and rerun accounts in one mass-change file. The order system rejects a file that contains both populations.

A rerun file uses the same column layout as the main-cycle file and a rerun flag of Y. Submit it only after the main-cycle file for that period is complete. Submitting early creates two open orders for the same line.

If a rerun account still fails, stop automation for that account and raise a defect. Manual retries after the second failure hide the defect from the next cycle.
