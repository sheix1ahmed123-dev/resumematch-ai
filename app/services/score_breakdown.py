from decimal import Decimal, ROUND_HALF_UP

from app.config import SCORE_WEIGHTS


def build_score_breakdown(
    mode: str,
    tfidf: float | None,
    semantic: float | None,
    skills: float | None,
) -> dict:
    if mode not in {"full", "lightweight"}:
        raise ValueError("Unknown scoring mode.")
    if mode == "lightweight" and semantic is not None:
        raise ValueError("Lightweight mode expects no semantic value.")

    values = {"tfidf": tfidf, "semantic": semantic, "skills": skills}
    weights = {name: Decimal(str(weight)) for name, weight in SCORE_WEIGHTS.items()}
    active_weight = sum(weights[name] for name, value in values.items() if value is not None)

    components = {}
    total_points = Decimal("0")
    for name, value in values.items():
        if value is None:
            status = "disabled" if name == "semantic" and mode == "lightweight" else "unavailable"
            components[name] = {
                "value": None, "weight": 0.0, "points": 0.0, "status": status
            }
            continue

        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be between zero and one.")

        weight = weights[name] / active_weight
        # Round each displayed contribution first so its sum reproduces the score.
        points = (Decimal(str(value)) * weight * 100).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        total_points += points
        components[name] = {
            "value": value,
            "weight": float(weight),
            "points": float(points),
            "status": "used",
        }

    return {
        "mode": mode,
        "score": float(total_points) if active_weight else None,
        "components": components,
    }
