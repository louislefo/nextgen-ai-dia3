# A. Quorum voting

Run the same votes against the TD1 traces with a fixed 2-of-3 panel and with all five models. The [voting implementation](../../nextgen_ai/voting.py) keeps unavailable members in the panel and abstains when no value reaches the threshold.

- [Voting tests](voting-tests-en.csv) and [20-question comparison](step1-report-section.md).
- [Review of the voting engine](review-1.md) and [review of the comparison matrix](review-2.md).

From the repository root, run the synthetic workshop and then reproduce the matrix.

```sh
python3 td2/atelier-vote.py
python3 td2/qa/verify-td2.py --matrix
```
