# B. Wrong consensus

On C09, two models agreed on zero revenue. The SQL diagnosis traces that value to the age filters and reconciles the gap to the reference value of 487980 cents.

- [Diagnosis](step2-report-section.md), [SQL evidence](step2-wrong-consensus.sql) and [hand count against the vote](step2-crosscheck.md).
- [Peer review of the diagnosis](review-1.md) and [automated SQL verification](review-2.md).

From the repository root, run `python3 td2/qa/verify-td2.py` to replay the SQL evidence and compare the recorded clauses to the model traces.
