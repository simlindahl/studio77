"""Enumerate the score gap after five pictures, six closest questions and a final."""
from collections import defaultdict
from fractions import Fraction


def gaps(picture, closest):
    # Three integer weights denote A alone, both or neither, B alone.
    distribution = {0: Fraction(1)}
    for weights in [picture] * 5 + [closest] * 6:
        updated = defaultdict(Fraction)
        for gap, mass in distribution.items():
            for points, weight in zip((100, 0, -100), weights):
                updated[gap + points] += mass * weight / sum(weights)
        distribution = updated
    assert sum(distribution.values()) == 1
    return distribution


def evaluate(distribution, final, points):
    live = reversal = draw = a_wins = Fraction(0)
    for gap, mass in distribution.items():
        if abs(gap) <= points:
            live += mass
        for swing, weight in zip((points, 0, -points), final):
            probability = mass * weight / sum(final)
            end = gap + swing
            if gap * end < 0:
                reversal += probability
            if end == 0:
                draw += probability
            if end > 0:
                a_wins += probability
    return live, reversal, draw, a_wins


if __name__ == "__main__":
    for case, picture, closest in [
        ("even", (25, 50, 25), (45, 10, 45)),
        ("advantage", (35, 50, 15), (55, 10, 35)),
        ("frequent ties", (15, 70, 15), (30, 40, 30)),
    ]:
        distribution = gaps(picture, closest)
        mirrored = gaps(picture[::-1], closest[::-1])
        for points in (100, 150, 200, 300):
            values = evaluate(distribution, closest, points)
            reverse = evaluate(mirrored, closest[::-1], points)
            assert values[:3] == reverse[:3]
            assert values[3] + reverse[3] + values[2] == 1
            print(case, points, *(f"{value:.2%}" for value in values))
