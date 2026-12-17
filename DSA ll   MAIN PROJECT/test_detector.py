"""
Reproducible test suite for Case Study No. 156: Detecting Suspicious Transaction Rings.
Uses Python's built-in unittest framework and an independent topological-sort (Kahn's)
oracle to cross-check cycle existence on small and random graphs.
"""

import random
import unittest
from collections import deque
from typing import Dict, List, Set

from transaction_ring_detector import (
    detect_cycle_dfs_iterative,
    detect_rings_scc_iterative,
    validate_and_build_graph,
)


def kahn_has_cycle_oracle(adj: Dict[str, List[str]], vertices: Set[str]) -> bool:
    """
    Independent oracle using Kahn's topological sort algorithm.
    A directed graph contains at least one cycle if and only if
    Kahn's algorithm visits fewer than |V| vertices.
    """
    in_degree: Dict[str, int] = {v: 0 for v in vertices}
    for u in vertices:
        for v in adj.get(u, []):
            in_degree[v] += 1

    queue = deque([v for v, deg in in_degree.items() if deg == 0])
    visited_count = 0

    while queue:
        u = queue.popleft()
        visited_count += 1
        for v in adj.get(u, []):
            in_degree[v] -= 1
            if in_degree[v] == 0:
                queue.append(v)

    return visited_count < len(vertices)


class TestTransactionRingDetector(unittest.TestCase):
    def assert_valid_cycle(self, adj: Dict[str, List[str]], cycle: List[str]) -> None:
        self.assertIsNotNone(cycle)
        self.assertGreaterEqual(len(cycle), 2)
        self.assertEqual(cycle[0], cycle[-1], "Cycle must start and end at the same account.")
        for i in range(len(cycle) - 1):
            u, v = cycle[i], cycle[i + 1]
            self.assertIn(v, adj.get(u, []), f"Edge {u} -> {v} missing in graph.")

    def test_minimal_empty_graph(self) -> None:
        adj, verts = validate_and_build_graph([], [])
        res_dfs = detect_cycle_dfs_iterative(adj, verts)
        res_scc = detect_rings_scc_iterative(adj, verts)
        self.assertFalse(res_dfs.has_review_signal)
        self.assertFalse(res_scc.has_review_signal)

    def test_minimal_single_node_no_edges(self) -> None:
        adj, verts = validate_and_build_graph(["A1"], [])
        res_dfs = detect_cycle_dfs_iterative(adj, verts)
        res_scc = detect_rings_scc_iterative(adj, verts)
        self.assertFalse(res_dfs.has_review_signal)
        self.assertFalse(res_scc.has_review_signal)

    def test_self_transfer_cycle(self) -> None:
        adj, verts = validate_and_build_graph(["A1"], [("A1", "A1")])
        res_dfs = detect_cycle_dfs_iterative(adj, verts)
        res_scc = detect_rings_scc_iterative(adj, verts)
        self.assertTrue(res_dfs.has_review_signal)
        self.assert_valid_cycle(adj, res_dfs.witness_cycle)
        self.assertEqual(res_dfs.witness_cycle, ["A1", "A1"])
        self.assertTrue(res_scc.has_review_signal)
        self.assertEqual(res_scc.flagged_components, [["A1"]])
        self.assertIn("not proof of wrongdoing", res_dfs.message.lower())

    def test_two_account_cycle(self) -> None:
        adj, verts = validate_and_build_graph(["A1", "A2"], [("A1", "A2"), ("A2", "A1")])
        res_dfs = detect_cycle_dfs_iterative(adj, verts)
        res_scc = detect_rings_scc_iterative(adj, verts)
        self.assertTrue(res_dfs.has_review_signal)
        self.assert_valid_cycle(adj, res_dfs.witness_cycle)
        self.assertTrue(res_scc.has_review_signal)
        self.assertEqual(len(res_scc.flagged_components), 1)
        self.assertEqual(set(res_scc.flagged_components[0]), {"A1", "A2"})

    def test_acyclic_chain_and_diamond(self) -> None:
        transfers = [("A1", "A2"), ("A1", "A3"), ("A2", "A4"), ("A3", "A4"), ("A4", "A5")]
        adj, verts = validate_and_build_graph([], transfers)
        res_dfs = detect_cycle_dfs_iterative(adj, verts)
        res_scc = detect_rings_scc_iterative(adj, verts)
        self.assertFalse(res_dfs.has_review_signal)
        self.assertFalse(res_scc.has_review_signal)
        self.assertFalse(kahn_has_cycle_oracle(adj, verts))

    def test_duplicate_parallel_edges(self) -> None:
        transfers = [("A1", "A2"), ("A1", "A2"), ("A2", "A3"), ("A2", "A3")]
        adj, verts = validate_and_build_graph([], transfers)
        self.assertEqual(adj["A1"], ["A2"])
        res_dfs = detect_cycle_dfs_iterative(adj, verts)
        self.assertFalse(res_dfs.has_review_signal)

    def test_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            validate_and_build_graph([""], [])
        with self.assertRaises(ValueError):
            validate_and_build_graph(["A1"], [("A1", "")])
        with self.assertRaises(ValueError):
            validate_and_build_graph(["A1"], [("A1",)])  # type: ignore[list-item]

    def test_large_cycle_no_recursion_error(self) -> None:
        n = 5000  # Exceeds Python's default recursion limit of 1000
        nodes = [f"ACC_{i}" for i in range(n)]
        transfers = [(nodes[i], nodes[(i + 1) % n]) for i in range(n)]
        adj, verts = validate_and_build_graph(nodes, transfers)

        res_dfs = detect_cycle_dfs_iterative(adj, verts)
        res_scc = detect_rings_scc_iterative(adj, verts)
        self.assertTrue(res_dfs.has_review_signal)
        self.assert_valid_cycle(adj, res_dfs.witness_cycle)
        self.assertEqual(len(res_dfs.witness_cycle) - 1, n)
        self.assertTrue(res_scc.has_review_signal)
        self.assertEqual(len(res_scc.flagged_components[0]), n)

    def test_large_acyclic_chain_no_recursion_error(self) -> None:
        n = 5000
        nodes = [f"ACC_{i}" for i in range(n)]
        transfers = [(nodes[i], nodes[i + 1]) for i in range(n - 1)]
        adj, verts = validate_and_build_graph(nodes, transfers)

        res_dfs = detect_cycle_dfs_iterative(adj, verts)
        res_scc = detect_rings_scc_iterative(adj, verts)
        self.assertFalse(res_dfs.has_review_signal)
        self.assertFalse(res_scc.has_review_signal)

    def test_oracle_agreement_random_small_graphs(self) -> None:
        rng = random.Random(42)
        for trial in range(50):
            n = rng.randint(5, 25)
            nodes = [f"N{i}" for i in range(n)]
            m = rng.randint(0, n * 3)
            transfers = [(rng.choice(nodes), rng.choice(nodes)) for _ in range(m)]
            adj, verts = validate_and_build_graph(nodes, transfers)

            oracle_cycle = kahn_has_cycle_oracle(adj, verts)
            res_dfs = detect_cycle_dfs_iterative(adj, verts)
            res_scc = detect_rings_scc_iterative(adj, verts)

            self.assertEqual(res_dfs.has_review_signal, oracle_cycle, f"DFS mismatch on trial {trial}")
            self.assertEqual(res_scc.has_review_signal, oracle_cycle, f"SCC mismatch on trial {trial}")
            if res_dfs.has_review_signal:
                self.assert_valid_cycle(adj, res_dfs.witness_cycle)


if __name__ == "__main__":
    unittest.main(verbosity=2)
