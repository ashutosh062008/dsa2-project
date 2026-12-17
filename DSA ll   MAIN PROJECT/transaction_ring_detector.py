"""
Case Study No. 156: Detecting Suspicious Transaction Rings
Algorithmic module using only the Python 3 standard library.

Implements:
1. Primary Approach: Iterative DFS 3-color (WHITE/GRAY/BLACK) cycle detection.
2. Alternative / Baseline: Iterative Tarjan's Strongly Connected Components (SCC).

Note: A detected cycle or non-trivial SCC is treated strictly as a
"review signal" for further investigation, NOT as proof of wrongdoing.
"""

from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Set, Tuple


# Color states for 3-color DFS
WHITE = 0  # Unvisited
GRAY = 1   # Currently on the active DFS path (recursion/explicit stack)
BLACK = 2  # Completely explored; no cycles reachable from this node


@dataclass(frozen=True)
class DetectionResult:
    """Structured output for cycle / ring detection."""
    has_review_signal: bool
    signal_type: str
    message: str
    witness_cycle: Optional[List[str]] = None
    flagged_components: Optional[List[List[str]]] = None
    nodes_visited: int = 0
    edges_inspected: int = 0


def validate_and_build_graph(
    accounts: Iterable[str],
    transfers: Iterable[Tuple[str, str]],
) -> Tuple[Dict[str, List[str]], Set[str]]:
    """
    Validate raw account and transfer inputs and build an adjacency list.

    Validation rules:
    - Account IDs must be non-empty strings.
    - Each transfer must be a (source, target) pair of non-empty strings.
    - Any account referenced in a transfer is automatically registered in the
      vertex set if not already present in `accounts`.
    - Duplicate parallel edges (u -> v appearing multiple times) are preserved
      in the adjacency list or deduplicated? We deduplicate parallel edges for
      structural cycle detection while keeping self-loops (u -> u).
    """
    adj: Dict[str, List[str]] = defaultdict(list)
    seen_edges: Set[Tuple[str, str]] = set()
    vertices: Set[str] = set()

    for acc in accounts:
        if not isinstance(acc, str) or not acc.strip():
            raise ValueError(f"Invalid account ID: {acc!r}. Must be a non-empty string.")
        vertices.add(acc)
        if acc not in adj:
            adj[acc] = []

    for edge in transfers:
        if not isinstance(edge, (tuple, list)) or len(edge) != 2:
            raise ValueError(f"Invalid transfer record: {edge!r}. Expected (source, target).")
        src, dst = edge
        if not isinstance(src, str) or not src.strip():
            raise ValueError(f"Invalid source account in transfer: {src!r}.")
        if not isinstance(dst, str) or not dst.strip():
            raise ValueError(f"Invalid target account in transfer: {dst!r}.")

        vertices.add(src)
        vertices.add(dst)
        if src not in adj:
            adj[src] = []
        if dst not in adj:
            adj[dst] = []

        if (src, dst) not in seen_edges:
            seen_edges.add((src, dst))
            adj[src].append(dst)

    return dict(adj), vertices


def detect_cycle_dfs_iterative(
    adj: Dict[str, List[str]],
    vertices: Optional[Set[str]] = None,
) -> DetectionResult:
    """
    Primary Solution: Iterative 3-color DFS cycle detection.

    Uses an explicit stack of (node, neighbor_index) pairs to avoid Python's
    recursion limit on large or deep graphs.

    Returns a DetectionResult with a witness cycle if any directed cycle
    exists, or a clean status if the graph is a DAG.
    """
    if vertices is None:
        vertices = set(adj.keys())
        for neighbors in adj.values():
            vertices.update(neighbors)

    color: Dict[str, int] = {v: WHITE for v in vertices}
    parent: Dict[str, Optional[str]] = {}
    nodes_visited = 0
    edges_inspected = 0

    for start in sorted(vertices):
        if color[start] != WHITE:
            continue

        color[start] = GRAY
        parent[start] = None
        nodes_visited += 1
        # Stack holds [node, next_neighbor_index]
        stack: List[List[object]] = [[start, 0]]

        while stack:
            u, idx = stack[-1]
            neighbors = adj.get(u, [])

            if idx < len(neighbors):
                stack[-1][1] = idx + 1
                v = neighbors[idx]
                edges_inspected += 1

                if color[v] == GRAY:
                    # Back-edge u -> v found: reconstruct witness cycle
                    cycle = [v]
                    curr: Optional[str] = u
                    while curr is not None and curr != v:
                        cycle.append(curr)
                        curr = parent.get(curr)
                    cycle.append(v)
                    cycle.reverse()
                    return DetectionResult(
                        has_review_signal=True,
                        signal_type="CYCLE_DETECTED",
                        message=(
                            f"Review signal: circular transfer pattern detected "
                            f"involving {len(cycle) - 1} account(s). "
                            f"Requires manual compliance review (not proof of wrongdoing)."
                        ),
                        witness_cycle=cycle,
                        nodes_visited=nodes_visited,
                        edges_inspected=edges_inspected,
                    )
                elif color[v] == WHITE:
                    color[v] = GRAY
                    parent[v] = u
                    nodes_visited += 1
                    stack.append([v, 0])
            else:
                color[u] = BLACK
                stack.pop()

    return DetectionResult(
        has_review_signal=False,
        signal_type="NO_CYCLE",
        message="No circular transfer patterns detected (acyclic transaction graph).",
        witness_cycle=None,
        nodes_visited=nodes_visited,
        edges_inspected=edges_inspected,
    )


def detect_rings_scc_iterative(
    adj: Dict[str, List[str]],
    vertices: Optional[Set[str]] = None,
) -> DetectionResult:
    """
    Alternative / Baseline: Iterative Tarjan's Strongly Connected Components (SCC).

    Finds all maximal strongly connected components in O(V + E) time.
    An SCC is flagged as a review signal if:
      - |SCC| >= 2 (mutual reachability among multiple accounts), OR
      - |SCC| == 1 and the single account has a self-loop (u -> u).
    """
    if vertices is None:
        vertices = set(adj.keys())
        for neighbors in adj.values():
            vertices.update(neighbors)

    index_counter = 0
    indices: Dict[str, int] = {}
    lowlink: Dict[str, int] = {}
    on_stack: Set[str] = set()
    scc_stack: List[str] = []
    flagged_sccs: List[List[str]] = []

    nodes_visited = 0
    edges_inspected = 0

    for start in sorted(vertices):
        if start in indices:
            continue

        # Explicit DFS call stack: [node, neighbor_idx, is_returning_from_child, child_node]
        call_stack: List[List[object]] = [[start, 0, False, None]]

        while call_stack:
            u, idx, returning, child = call_stack[-1]

            if idx == 0 and u not in indices:
                indices[u] = index_counter
                lowlink[u] = index_counter
                index_counter += 1
                scc_stack.append(u)
                on_stack.add(u)
                nodes_visited += 1

            if returning:
                lowlink[u] = min(lowlink[u], lowlink[child])
                call_stack[-1][2] = False
                call_stack[-1][3] = None

            neighbors = adj.get(u, [])
            if idx < len(neighbors):
                v = neighbors[idx]
                call_stack[-1][1] = idx + 1
                edges_inspected += 1

                if v not in indices:
                    call_stack[-1][2] = True
                    call_stack[-1][3] = v
                    call_stack.append([v, 0, False, None])
                elif v in on_stack:
                    lowlink[u] = min(lowlink[u], indices[v])
            else:
                if lowlink[u] == indices[u]:
                    component: List[str] = []
                    while True:
                        w = scc_stack.pop()
                        on_stack.remove(w)
                        component.append(w)
                        if w == u:
                            break
                    component.reverse()

                    has_self_loop = len(component) == 1 and component[0] in adj.get(component[0], [])
                    if len(component) >= 2 or has_self_loop:
                        flagged_sccs.append(component)

                call_stack.pop()

    if flagged_sccs:
        total_accounts = sum(len(c) for c in flagged_sccs)
        return DetectionResult(
            has_review_signal=True,
            signal_type="SCC_RINGS_DETECTED",
            message=(
                f"Review signal: {len(flagged_sccs)} strongly connected ring(s) "
                f"involving {total_accounts} account(s) detected. "
                f"Requires manual compliance review (not proof of wrongdoing)."
            ),
            flagged_components=flagged_sccs,
            nodes_visited=nodes_visited,
            edges_inspected=edges_inspected,
        )

    return DetectionResult(
        has_review_signal=False,
        signal_type="NO_RINGS",
        message="No circular transfer rings detected (all SCCs are trivial without self-loops).",
        flagged_components=[],
        nodes_visited=nodes_visited,
        edges_inspected=edges_inspected,
    )
