from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
import heapq
from itertools import count
import random

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import min_weight_full_bipartite_matching
from scipy.optimize import linear_sum_assignment


def _validate_byte_values(values, name):
    for value in values:
        if (
            isinstance(value, (bool, np.bool_))
            or not isinstance(value, (int, np.integer))
            or not 0 <= int(value) <= 255
        ):
            raise ValueError(f"{name} must contain integers in [0, 255]")


def _validate_bound(bound):
    if (
        isinstance(bound, (bool, np.bool_))
        or not isinstance(bound, (int, np.integer))
        or not 0 <= int(bound) <= 255
    ):
        raise ValueError("bound must be an integer in [0, 255]")


def _validate_counts(counts, name):
    for value, multiplicity in counts.items():
        _validate_byte_values([value], f"{name} values")
        if (
            isinstance(multiplicity, (bool, np.bool_))
            or not isinstance(multiplicity, (int, np.integer))
            or multiplicity < 0
        ):
            raise ValueError(f"{name} multiplicities must be nonnegative integers")


@dataclass(frozen=True)
class AggregatedSolution:
    flows: dict[tuple[int, int], int]
    cost: int
    feasible: bool


def symbol_counts(message: bytes | str) -> Counter[int]:
    if isinstance(message, str):
        values = message.encode("latin-1")
    elif isinstance(message, bytes):
        values = message
    else:
        raise TypeError("message must be str or bytes")
    return Counter(values)


def codebook_counts(values: list[int] | np.ndarray) -> Counter[int]:
    values = list(values)
    _validate_byte_values(values, "codebook")
    return Counter(int(value) for value in values)


def aggregated_min_cost_assignment(
    demands: Counter[int], capacities: Counter[int], bound: int | None = None
) -> AggregatedSolution:
    _validate_counts(demands, "demand")
    _validate_counts(capacities, "capacity")
    if bound is not None:
        _validate_bound(bound)
    source = "s"
    sink = "t"
    graph: dict[object, list[list[object]]] = defaultdict(list)

    def add_edge(left, right, capacity, cost):
        graph[left].append([right, capacity, cost, len(graph[right])])
        graph[right].append([left, 0, -cost, len(graph[left]) - 1])

    total = sum(demands.values())
    for value, demand in demands.items():
        add_edge(source, ("d", value), demand, 0)
    for value, capacity in capacities.items():
        add_edge(("c", value), sink, capacity, 0)
    for demand_value in demands:
        for cover_value in capacities:
            cost = abs(demand_value - cover_value)
            if bound is None or cost <= bound:
                add_edge(("d", demand_value), ("c", cover_value), demands[demand_value], cost)

    flow, cost = _min_cost_flow(graph, source, sink, total)
    if flow != total:
        return AggregatedSolution({}, cost, False)

    flows: dict[tuple[int, int], int] = {}
    for demand_value in demands:
        node = ("d", demand_value)
        for edge in graph[node]:
            target, remaining, edge_cost, reverse_index = edge
            if not (isinstance(target, tuple) and target[0] == "c"):
                continue
            reverse = graph[target][reverse_index]
            used = int(reverse[1])
            if used:
                flows[(demand_value, int(target[1]))] = used
    return AggregatedSolution(flows, cost, True)


def _min_cost_flow(graph, source, sink, target_flow):
    flow = 0
    cost = 0
    potentials = defaultdict(int)
    while flow < target_flow:
        distances = defaultdict(lambda: float("inf"))
        previous = {}
        distances[source] = 0
        tie = count()
        queue = [(0, next(tie), source)]
        while queue:
            distance, _, node = heapq.heappop(queue)
            if distance != distances[node]:
                continue
            for index, edge in enumerate(graph[node]):
                next_node, capacity, edge_cost, _ = edge
                if capacity <= 0:
                    continue
                reduced = edge_cost + potentials[node] - potentials[next_node]
                candidate = distance + reduced
                if candidate < distances[next_node]:
                    distances[next_node] = candidate
                    previous[next_node] = (node, index)
                    heapq.heappush(queue, (candidate, next(tie), next_node))
        if sink not in previous:
            break
        for node, distance in distances.items():
            if distance < float("inf"):
                potentials[node] += distance
        pushed = target_flow - flow
        node = sink
        while node != source:
            prev_node, edge_index = previous[node]
            pushed = min(pushed, graph[prev_node][edge_index][1])
            node = prev_node
        node = sink
        while node != source:
            prev_node, edge_index = previous[node]
            edge = graph[prev_node][edge_index]
            edge[1] -= pushed
            graph[node][edge[3]][1] += pushed
            cost += pushed * edge[2]
            node = prev_node
        flow += pushed
    return flow, cost


def dense_min_cost(targets: list[int], hashes: list[int], bound: int | None = None) -> int | None:
    _validate_byte_values(targets, "targets")
    _validate_byte_values(hashes, "hashes")
    if bound is not None:
        _validate_bound(bound)
    if len(targets) > len(hashes):
        return None
    costs = np.abs(
        np.asarray(targets, dtype=np.int16)[:, None]
        - np.asarray(hashes, dtype=np.int16)[None, :]
    ).astype(np.float64)
    if bound is not None:
        costs[costs > bound] = np.inf
    try:
        rows, columns = linear_sum_assignment(costs)
    except ValueError:
        return None
    if not np.isfinite(costs[rows, columns]).all():
        return None
    return int(costs[rows, columns].sum())


def bottleneck_radius(demands: Counter[int], capacities: Counter[int]) -> int | None:
    _validate_counts(demands, "demand")
    _validate_counts(capacities, "capacity")
    if sum(demands.values()) > sum(capacities.values()):
        return None
    low, high = 0, 255
    answer = None
    while low <= high:
        mid = (low + high) // 2
        if aggregated_min_cost_assignment(demands, capacities, mid).feasible:
            answer = mid
            high = mid - 1
        else:
            low = mid + 1
    return answer


def random_feasible_assignment(targets: list[int], hashes: list[int], bound: int, seed: int) -> list[int] | None:
    _validate_byte_values(targets, "targets")
    _validate_byte_values(hashes, "hashes")
    _validate_bound(bound)
    rng = random.Random(seed)
    available = list(range(len(hashes)))
    result = []
    for target in targets:
        candidates = [index for index in available if abs(target - hashes[index]) <= bound]
        if not candidates:
            return None
        chosen = rng.choice(candidates)
        available.remove(chosen)
        result.append(chosen)
    return result


def stability_aware_cost(
    target: int,
    cover_hash: int,
    stability: float,
    lam: float,
    residual_scale: float = 255.0,
) -> float:
    _validate_byte_values([target], "target")
    _validate_byte_values([cover_hash], "cover_hash")
    if not np.isfinite(stability) or not 0.0 <= stability <= 1.0:
        raise ValueError("stability must be finite and lie in [0, 1]")
    if not np.isfinite(lam) or not 0.0 <= lam <= 1.0:
        raise ValueError("lam must be finite and lie in [0, 1]")
    if not np.isfinite(residual_scale) or residual_scale <= 0:
        raise ValueError("residual_scale must be positive and finite")
    residual = abs(target - cover_hash) / residual_scale
    return lam * residual + (1.0 - lam) * (1.0 - stability)


def stability_aware_columns(
    targets: list[int],
    hashes: list[int],
    stabilities: list[float],
    bound: int,
    lam: float,
    residual_scale: float = 255.0,
) -> list[int] | None:
    _validate_byte_values(targets, "targets")
    _validate_byte_values(hashes, "hashes")
    _validate_bound(bound)
    if len(hashes) != len(stabilities):
        raise ValueError("hash and stability arrays must have equal length")
    if not np.isfinite(lam) or not 0.0 <= lam <= 1.0:
        raise ValueError("lam must be finite and lie in [0, 1]")
    if not np.isfinite(residual_scale) or residual_scale <= 0:
        raise ValueError("residual_scale must be positive and finite")
    if any(not np.isfinite(value) or not 0.0 <= value <= 1.0 for value in stabilities):
        raise ValueError("stabilities must be finite and lie in [0, 1]")
    if len(targets) > len(hashes):
        return None
    costs = np.empty((len(targets), len(hashes)), dtype=np.float64)
    for row, target in enumerate(targets):
        for column, cover_hash in enumerate(hashes):
            residual = abs(target - cover_hash)
            costs[row, column] = (
                stability_aware_cost(
                    target, cover_hash, stabilities[column], lam, residual_scale
                )
                if residual <= bound
                else np.inf
            )
    try:
        rows, columns = linear_sum_assignment(costs)
    except ValueError:
        return None
    if not np.isfinite(costs[rows, columns]).all():
        return None
    return [int(column) for _, column in sorted(zip(rows, columns))]


def sparse_stability_aware_columns(
    targets: list[int],
    hashes: list[int],
    stabilities: list[float],
    bound: int,
    lam: float,
    residual_scale: float,
) -> list[int] | None:
    """Exact sparse full matching for the bounded interval assignment graph."""
    _validate_byte_values(targets, "targets")
    _validate_byte_values(hashes, "hashes")
    _validate_bound(bound)
    if len(hashes) != len(stabilities):
        raise ValueError("hash and stability arrays must have equal length")
    if not np.isfinite(lam) or not 0.0 <= lam <= 1.0:
        raise ValueError("lam must be finite and lie in [0, 1]")
    if not np.isfinite(residual_scale) or residual_scale <= 0:
        raise ValueError("residual_scale must be positive and finite")
    if any(not np.isfinite(value) or not 0.0 <= value <= 1.0 for value in stabilities):
        raise ValueError("stabilities must be finite and lie in [0, 1]")
    if len(targets) > len(hashes):
        return None
    by_hash: dict[int, list[int]] = defaultdict(list)
    for column, value in enumerate(hashes):
        by_hash[int(value)].append(column)
    row_indices, column_indices, weights = [], [], []
    for row, target in enumerate(targets):
        for value in range(max(0, int(target) - bound), min(255, int(target) + bound) + 1):
            for column in by_hash.get(value, ()):
                residual = abs(int(target) - value)
                cost = (
                    lam * residual / residual_scale
                    + (1.0 - lam) * (1.0 - stabilities[column])
                )
                # SciPy's sparse matching treats implicit zeros as absent edges.
                row_indices.append(row)
                column_indices.append(column)
                weights.append(cost if cost > 0 else np.finfo(np.float64).tiny)
    if not row_indices:
        return None
    graph = coo_matrix(
        (np.asarray(weights), (row_indices, column_indices)),
        shape=(len(targets), len(hashes)),
    ).tocsr()
    try:
        rows, columns = min_weight_full_bipartite_matching(graph)
    except ValueError:
        return None
    if len(rows) != len(targets):
        return None
    return [int(column) for _, column in sorted(zip(rows, columns))]
