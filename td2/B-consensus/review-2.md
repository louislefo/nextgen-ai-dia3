# Review 2 — SQL and trace verification

The TD2 verification audit independently ran the reference, the two model queries and the diagnostic SQL. It reproduced the C09 values and the secondary C10 delta of 439570 cents. It also checked the faulty clauses against the original traces. [Audit finding F5](../../reviews/crosscheck-07.md#f5---positive-pair-bs-section-is-reproducible-end-to-end)

Run `python3 td2/qa/verify-td2.py` from the repository root and look for `sql_evidence` and `sql_verbatim`.
