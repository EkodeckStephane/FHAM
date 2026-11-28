"""Exhaustive small-instance audit for FHAM feasibility and 1-D L1 assignment.

This is a research audit script, not part of the production solver. It compares
the interval Hall criterion, ordered dynamic programming, the current aggregated
min-cost flow, and a brute-force oracle on a finite exhaustive domain.
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations_with_replacement, permutations
from pathlib import Path
import csv
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.fham.assignment import aggregated_min_cost_assignment  # noqa: E402


def multisets(alphabet: range, max_size: int):
    for size in range(max_size + 1):
        yield from combinations_with_replacement(alphabet, size)


def brute(targets: tuple[int, ...], hashes: tuple[int, ...], bound: int):
    if len(targets) > len(hashes):
        return None
    best = None
    for selected in permutations(hashes, len(targets)):
        residuals = [abs(a - b) for a, b in zip(targets, selected)]
        if all(value <= bound for value in residuals):
            cost = sum(residuals)
            best = cost if best is None else min(best, cost)
    return best


def ordered_dp(targets: tuple[int, ...], hashes: tuple[int, ...], bound: int):
    """Minimum cost among monotone injections; None means infeasible."""
    x = tuple(sorted(targets))
    y = tuple(sorted(hashes))
    n, m = len(x), len(y)
    inf = 10**12
    previous = [0] * (m + 1)  # zero demands use zero cost, ignoring any supply
    for i in range(1, n + 1):
        current = [inf] * (m + 1)
        for j in range(1, m + 1):
            current[j] = current[j - 1]  # leave y[j-1] unused
            cost = abs(x[i - 1] - y[j - 1])
            if cost <= bound and previous[j - 1] < inf:
                current[j] = min(current[j], previous[j - 1] + cost)
        previous = current
    return None if previous[m] >= inf else previous[m]


def interval_hall(targets: tuple[int, ...], hashes: tuple[int, ...], bound: int, K: int):
    d, c = Counter(targets), Counter(hashes)
    for u in range(K):
        for v in range(u, K):
            demand = sum(d[a] for a in range(u, v + 1))
            supply = sum(c[b] for b in range(max(0, u - bound), min(K - 1, v + bound) + 1))
            if demand > supply:
                return False
    return True


def interval_shortage(targets: tuple[int, ...], hashes: tuple[int, ...], bound: int, K: int):
    d, c = Counter(targets), Counter(hashes)
    return max(
        [0]
        + [
            sum(d[a] for a in range(u, v + 1))
            - sum(c[b] for b in range(max(0, u - bound), min(K - 1, v + bound) + 1))
            for u in range(K)
            for v in range(u, K)
        ]
    )


def maximum_cardinality(targets: tuple[int, ...], hashes: tuple[int, ...], bound: int):
    """Brute-force maximum matching cardinality, including unmatched demands."""
    best = 0

    def visit(i: int, used: frozenset[int], matched: int):
        nonlocal best
        if i == len(targets):
            best = max(best, matched)
            return
        if matched + len(targets) - i <= best:
            return
        visit(i + 1, used, matched)
        for j, value in enumerate(hashes):
            if j not in used and abs(targets[i] - value) <= bound:
                visit(i + 1, used | {j}, matched + 1)

    visit(0, frozenset(), 0)
    return best


def main() -> None:
    alphabet = range(4)
    demand_sets = list(multisets(alphabet, 3))
    cover_sets = list(multisets(alphabet, 4))
    checked = 0
    nonzero_deficiency = 0
    shortage_deficiency_mismatches = 0
    for targets in demand_sets:
        for hashes in cover_sets:
            for bound in range(4):
                oracle = brute(targets, hashes, bound)
                dp = ordered_dp(targets, hashes, bound)
                hall = interval_hall(targets, hashes, bound, 4)
                shortage = interval_shortage(targets, hashes, bound, 4)
                deficiency = len(targets) - maximum_cardinality(targets, hashes, bound)
                flow = aggregated_min_cost_assignment(Counter(targets), Counter(hashes), bound)
                if (oracle is None) != (dp is None):
                    raise AssertionError(("dp_feasibility", targets, hashes, bound, oracle, dp))
                if oracle != dp:
                    raise AssertionError(("dp_cost", targets, hashes, bound, oracle, dp))
                if (oracle is not None) != hall:
                    raise AssertionError(("hall", targets, hashes, bound, oracle, hall))
                if (shortage == 0) != hall:
                    raise AssertionError(("interval_shortage_zero", targets, hashes, bound, shortage, hall))
                if shortage > 0:
                    nonzero_deficiency += 1
                if shortage != deficiency:
                    shortage_deficiency_mismatches += 1
                if (oracle is not None) != flow.feasible:
                    raise AssertionError(("flow_feasibility", targets, hashes, bound, oracle, flow))
                if oracle is not None and oracle != flow.cost:
                    raise AssertionError(("flow_cost", targets, hashes, bound, oracle, flow.cost))
                checked += 1

    example_shortage = interval_shortage((0, 255), (1, 254), 0, 256)
    example_unmatched = 2 - maximum_cardinality((0, 255), (1, 254), 0)
    if (example_shortage, example_unmatched) != (1, 2):
        raise AssertionError(("disjoint_deficit_example", example_shortage, example_unmatched))

    output = ROOT / "reports/phase3_assignment_equivalence_audit_2026-11-27.csv"
    with output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["check", "result", "domain"])
        writer.writeheader()
        writer.writerows(
            [
                {"check": "brute_force_vs_ordered_dp", "result": "PASS", "domain": f"{checked} instances; target multisets size<=3, supply multisets size<=4 over 0..3; B=0..3"},
                {"check": "brute_force_vs_interval_Hall", "result": "PASS", "domain": f"same {checked} instances; all intervals checked"},
                {"check": "interval_shortage_zero_iff_feasible", "result": "PASS", "domain": f"same {checked} instances; positive interval shortage occurred in {nonzero_deficiency} infeasible instances"},
                {"check": "interval_shortage_vs_total_unmatched", "result": "PASS", "domain": f"counterexample B=0, demands (0,255), supplies (1,254): H_B={example_shortage}, total unmatched={example_unmatched}; {shortage_deficiency_mismatches} mismatches also observed in the exhaustive tiny domain"},
                {"check": "brute_force_vs_aggregated_min_cost_flow", "result": "PASS", "domain": f"same {checked} instances; feasibility and optimal cost"},
            ]
        )
    print(f"instances={checked} result=PASS output={output.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
