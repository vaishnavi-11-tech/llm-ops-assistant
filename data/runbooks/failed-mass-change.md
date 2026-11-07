# Failed mass-change file

A mass-change file fails as a whole when the header count does not match the number of data rows, or when a required column is blank. Fix the file and resubmit. Do not delete the failed request; the failure record is the audit trail.

A row-level failure is different. The file is accepted and specific accounts return an error code. Common codes are ORDER_IN_FLIGHT, COLLECTIONS_HOLD, and UNKNOWN_CHARGE. Remove only those rows, then resubmit the remaining accounts as a new file with a new request id.

Never reuse a request id. A reused id is treated as a duplicate submission and the order system drops it with no error mail.

Attach the error code, request id, and row count to the incident. Confirm the fix by checking that the new request id reaches status COMPLETE.
