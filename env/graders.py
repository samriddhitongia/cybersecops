
def grade(actions, solution, steps, stage):
    score = 0.0
    correct = len(set(actions) & set(solution))
    score += correct / max(1, len(solution))

    # efficiency bonus
    if steps <= len(solution) + 1:
        score += 0.25

    # early containment bonus
    if stage <= 1:
        score += 0.2

    # penalty for spam
    if len(actions) > 8:
        score -= 0.2

    return max(0.0, min(score, 1.0))
