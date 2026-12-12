"""Question-type distribution computed from dataset proportions (never by the LLM)."""
from app.schemas.quiz import ALL_TYPES


def calculate_distribution(total: int, proportions: dict[str, float]) -> dict[str, int]:
    """Largest-remainder rounding. Every type gets at least one question.
    Counts always sum to `total`. Requires total >= number of types."""
    if total < len(ALL_TYPES):
        raise ValueError(f"Need at least {len(ALL_TYPES)} questions.")
    weights = {t: max(float(proportions.get(t, 0)), 0.0) for t in ALL_TYPES}
    if sum(weights.values()) <= 0:
        raise ValueError("Proportions must be positive.")
    norm = sum(weights.values())

    counts = {t: 1 for t in ALL_TYPES}  # guarantee representation
    remaining = total - len(ALL_TYPES)
    exact = {t: weights[t] / norm * remaining for t in ALL_TYPES}
    for t in ALL_TYPES:
        counts[t] += int(exact[t])
    leftover = total - sum(counts.values())
    order = sorted(ALL_TYPES, key=lambda t: (-(exact[t] - int(exact[t])), ALL_TYPES.index(t)))
    for t in order[:leftover]:
        counts[t] += 1
    return counts
