"""Deterministic Kahn's BFS topological sort with cycle detection and fallback."""

from collections import defaultdict
from collections.abc import Mapping, Sequence
import heapq
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class TaskNodeInput(BaseModel):
    """Minimal task node descriptor for topological ordering."""

    model_config = ConfigDict(from_attributes=True)

    id: str | UUID
    slug: str = ""
    recommended_semester_min: int = 1
    priority_score: float = 0.0


class SkillNodeInput(BaseModel):
    """Minimal skill node descriptor for topological ordering."""

    model_config = ConfigDict(from_attributes=True)

    id: str | UUID
    slug: str = ""
    recommended_semester_min: int = 1
    priority_score: float = 0.0


class DagSortResult(BaseModel):
    """Result of topological sorting with deterministic cycle fallback metadata."""

    ordered_ids: list[str | UUID]
    cycle_broken: bool = False
    cycle_nodes: list[str | UUID] = []
    broken_edges: list[tuple[str | UUID, str | UUID]] = []


def _coerce_node(item: TaskNodeInput | SkillNodeInput | Mapping[str, Any]) -> TaskNodeInput:
    if isinstance(item, TaskNodeInput):
        return item
    return TaskNodeInput.model_validate(item)


def _find_cycle_participants(
    remaining_keys: set[str],
    dependents: dict[str, list[str]],
    prereqs: dict[str, set[str]],
) -> set[str]:
    """Return subset of remaining nodes involved in or downstream-blocked by cycles.

    Iteratively peels off sink nodes (no outgoing edges within remaining) and source
    nodes (handled before stall); remaining nodes with cyclic dependencies stay.
    """
    active = set(remaining_keys)
    out_deg: dict[str, int] = {
        k: sum(1 for dep in dependents.get(k, []) if dep in active) for k in active
    }
    sinks = [k for k, deg in out_deg.items() if deg == 0]
    while sinks:
        node = sinks.pop()
        if node not in active:
            continue
        active.remove(node)
        for p in prereqs.get(node, set()):
            if p in active:
                out_deg[p] -= 1
                if out_deg[p] == 0:
                    sinks.append(p)
    return active


def _kahn_topological_sort(
    nodes: Sequence[TaskNodeInput | SkillNodeInput | Mapping[str, Any]],
    prerequisites: Sequence[tuple[str | UUID, str | UUID]],
) -> DagSortResult:
    """Run Kahn's BFS using min-heap tie-breaking `(recommended_semester_min, -priority_score, slug)`.

    Prerequisite edges are `(node_id, prerequisite_id)` meaning `prerequisite_id`
    must appear before `node_id`. Self-loops and cycles trigger `cycle_broken=True`
    and deterministic edge breaking so sorting always terminates cleanly.
    """
    node_by_key: dict[str, TaskNodeInput] = {}
    for raw in nodes:
        node = _coerce_node(raw)
        key = str(node.id)
        if key not in node_by_key:
            node_by_key[key] = node

    if not node_by_key:
        return DagSortResult(ordered_ids=[], cycle_broken=False, cycle_nodes=[], broken_edges=[])

    prereqs_of: dict[str, set[str]] = defaultdict(set)
    dependents_of: dict[str, list[str]] = defaultdict(list)
    broken_edges: list[tuple[str | UUID, str | UUID]] = []
    cycle_broken = False
    cycle_participant_keys: set[str] = set()

    seen_edges: set[tuple[str, str]] = set()
    for node_id, prereq_id in prerequisites:
        n_key, p_key = str(node_id), str(prereq_id)
        if n_key not in node_by_key or p_key not in node_by_key:
            continue
        if n_key == p_key:
            cycle_broken = True
            cycle_participant_keys.add(n_key)
            broken_edges.append((node_by_key[n_key].id, node_by_key[p_key].id))
            continue
        if (n_key, p_key) in seen_edges:
            continue
        seen_edges.add((n_key, p_key))
        prereqs_of[n_key].add(p_key)
        dependents_of[p_key].append(n_key)

    in_degree: dict[str, int] = {k: len(prereqs_of[k]) for k in node_by_key}

    def _priority_key(key: str) -> tuple[int, float, str, str]:
        node = node_by_key[key]
        return (node.recommended_semester_min, -float(node.priority_score), node.slug, key)

    heap: list[tuple[int, float, str, str]] = [
        _priority_key(k) for k, deg in in_degree.items() if deg == 0
    ]
    heapq.heapify(heap)

    ordered_keys: list[str] = []
    visited: set[str] = set()

    while len(ordered_keys) < len(node_by_key):
        if not heap:
            # Cycle detected among remaining nodes: identify cycle participants once,
            # then deterministically break incoming edges of the lowest-in-degree /
            # highest-priority remaining node to resume Kahn's BFS.
            cycle_broken = True
            remaining = {k for k in node_by_key if k not in visited}
            if not cycle_participant_keys:
                cycle_participant_keys = _find_cycle_participants(
                    remaining, dependents_of, prereqs_of
                )
            else:
                cycle_participant_keys |= _find_cycle_participants(
                    remaining, dependents_of, prereqs_of
                )

            pick_key = min(
                remaining,
                key=lambda k: (
                    in_degree[k],
                    node_by_key[k].recommended_semester_min,
                    -float(node_by_key[k].priority_score),
                    node_by_key[k].slug,
                    k,
                ),
            )
            for p_key in sorted(prereqs_of[pick_key]):
                if p_key not in visited:
                    broken_edges.append((node_by_key[pick_key].id, node_by_key[p_key].id))
            in_degree[pick_key] = 0
            heapq.heappush(heap, _priority_key(pick_key))

        _, _, _, current_key = heapq.heappop(heap)
        if current_key in visited:
            continue
        visited.add(current_key)
        ordered_keys.append(current_key)

        for dep_key in dependents_of.get(current_key, []):
            if dep_key in visited:
                continue
            in_degree[dep_key] = max(0, in_degree[dep_key] - 1)
            if in_degree[dep_key] == 0:
                heapq.heappush(heap, _priority_key(dep_key))

    cycle_nodes_sorted = [
        node_by_key[k].id for k in sorted(cycle_participant_keys, key=lambda key: _priority_key(key))
    ]
    return DagSortResult(
        ordered_ids=[node_by_key[k].id for k in ordered_keys],
        cycle_broken=cycle_broken,
        cycle_nodes=cycle_nodes_sorted,
        broken_edges=broken_edges,
    )


def topological_sort_tasks(
    tasks: Sequence[TaskNodeInput | Mapping[str, Any]],
    prerequisites: Sequence[tuple[str | UUID, str | UUID]],
) -> DagSortResult:
    """Topologically sort task nodes using Kahn's BFS with deterministic tie-breaking."""
    return _kahn_topological_sort(tasks, prerequisites)


def topological_sort_skills(
    skills: Sequence[SkillNodeInput | Mapping[str, Any]],
    prerequisites: Sequence[tuple[str | UUID, str | UUID]],
) -> DagSortResult:
    """Topologically sort skill nodes using Kahn's BFS with deterministic tie-breaking."""
    return _kahn_topological_sort(skills, prerequisites)
