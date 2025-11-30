from typing import List


def peukert_time(capacity_ah: float, current_a: float, k: float) -> float:
    if current_a <= 0:
        return 0.0
    return capacity_ah / (current_a ** k)


def ah_count(currents_a: List[float], interval_s: float) -> float:
    if interval_s <= 0:
        return 0.0
    total_coulombs = sum(i for i in currents_a) * interval_s
    return total_coulombs / 3600.0

