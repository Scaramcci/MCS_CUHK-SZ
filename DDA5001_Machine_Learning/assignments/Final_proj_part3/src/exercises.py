"""Complete the two analysis functions. Each receives already validated input."""


def group_signal(groups):
    """Count all_correct, all_wrong and mixed groups for each training step.

    groups maps (step, question_id) to the binary correctness rewards for that group.
    Return a dict keyed by step. Each value has the three count fields above,
    including zero counts. Count each group once.
    """
    counts = {}
    for (step, _), rewards in groups.items():
        row = counts.setdefault(step, {"all_correct": 0, "all_wrong": 0, "mixed": 0})
        if all(rewards):
            row["all_correct"] += 1
        elif any(rewards):
            row["mixed"] += 1
        else:
            row["all_wrong"] += 1
    return counts


def coverage_transitions(base, grpo):
    """Count retained, gained, lost and neither at the observed eight-draw budget.

    Both inputs map the same question IDs to counts of passing draws. Return
    a dict with all four fields. Also return gained_ids and lost_ids as sorted
    lists to help locate the corresponding rollouts.
    """
    before = {qid for qid, count in base.items() if count > 0}
    after = {qid for qid, count in grpo.items() if count > 0}
    gained = sorted(after - before)
    lost = sorted(before - after)
    return {
        "retained": len(before & after),
        "gained": len(gained),
        "lost": len(lost),
        "neither": len(base) - len(before | after),
        "gained_ids": gained,
        "lost_ids": lost,
    }
