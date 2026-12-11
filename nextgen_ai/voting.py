"""Quorum voting for the TD2 and TD3 benchmarks."""

from collections import defaultdict


def vote_k_sur_n(traces_question: list, k: int):
    """TD 2 contract. `traces_question` holds the proposals of the panel for one
    question, as built by `atelier-vote.py`. Each proposal carries `provider`,
    `model_requested`, `value` (integer cents or None) and `verdict`
    (`executed` or `error`). No reference is passed in: the vote decides
    first, the comparison with your reference comes after.

      1. Only executed proposals that carry a value vote. An error or an
         unavailable member stays in n and casts no vote.
      2. k is a strict majority: n // 2 < k <= n, otherwise raise ValueError.
      3. Two proposals with the same (provider, model_requested) are refused
         with a ValueError: a duplicate is not a second vote.
      4. If a value reaches k votes, return
         {"consensus": True, "value": v, "votes": count, "models": [...]}
         where models lists "provider:model_requested" of the agreeing
         members.
      5. Otherwise return {"consensus": False, "value": None,
         "votes": largest count, "models": []}. Never invent a value.

    Seen in lecture 2: models trained on close data are wrong together, so a
    consensus is not a proof of correctness. Keep the panel to distinct model
    families, and look in your traces for a case where several models agree
    on a wrong value.
    """
    n = len(traces_question)
    if not (n // 2 < k <= n):
        raise ValueError(f"k={k} is not a strict majority for n={n} (must satisfy {n // 2} < k <= {n})")

    seen_models = set()
    for p in traces_question:
        provider = p["provider"] if isinstance(p, dict) else getattr(p, "provider", None)
        model = p["model_requested"] if isinstance(p, dict) else getattr(p, "model_requested", None)
        pair = (provider, model)
        if pair in seen_models:
            raise ValueError(f"Duplicate proposal for provider and model: {pair}")
        seen_models.add(pair)

    value_votes = defaultdict(int)
    value_models = defaultdict(list)

    for p in traces_question:
        verdict = p["verdict"] if isinstance(p, dict) else getattr(p, "verdict", None)
        val = p["value"] if isinstance(p, dict) else getattr(p, "value", None)
        provider = p["provider"] if isinstance(p, dict) else getattr(p, "provider", None)
        model = p["model_requested"] if isinstance(p, dict) else getattr(p, "model_requested", None)

        if verdict == "executed" and val is not None:
            model_str = f"{provider}:{model}"
            value_votes[val] += 1
            value_models[val].append(model_str)

    max_votes = max(value_votes.values()) if value_votes else 0

    for val, count in value_votes.items():
        if count >= k:
            return {
                "consensus": True,
                "value": val,
                "votes": count,
                "models": value_models[val],
            }

    return {
        "consensus": False,
        "value": None,
        "votes": max_votes,
        "models": [],
    }
