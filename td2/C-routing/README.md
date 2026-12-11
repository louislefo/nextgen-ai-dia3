# C. Routing policy

The routing rule selects an eligible model for each question family using observed results, availability, budget and the consequences of publishing an error.

- [Written policy and eligibility table](step3-report-section.md) and [routing implementation](../routing.py).
- Simulator decisions [before adaptation](simulator-before.jsonl) and [after adaptation](simulator-after.jsonl).
- [Review of the routing policy](review-1.md) and [verification of the simulator](review-2.md).

From the repository root, run the simulator and rebuild the eligibility table.

```sh
python3 td2/atelier-routage.py
python3 td2/atelier-routage.py --rates
```
