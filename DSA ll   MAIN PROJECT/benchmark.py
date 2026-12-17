"""
Reproducible benchmark and plotting script for Case Study No. 156:
Detecting Suspicious Transaction Rings.

Measures runtime (median of 5 runs), peak auxiliary memory (tracemalloc),
and operation counts (nodes visited, edges inspected) across multiple
graph sizes and workload types.
"""

import csv
import json
import os
import platform
import random
import statistics
import sys
import time
import tracemalloc
from typing import Dict, List, Set, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from transaction_ring_detector import (
    detect_cycle_dfs_iterative,
    detect_rings_scc_iterative,
    validate_and_build_graph,
)


SEED = 42
REPEATS = 5
SIZES = [500, 1000, 2500, 5000, 10000]


def generate_acyclic_graph(n: int, avg_degree: int = 2, seed: int = SEED) -> Tuple[Dict[str, List[str]], Set[str]]:
    """Generate a reproducible DAG by only adding edges i -> j where i < j."""
    rng = random.Random(seed + n)
    nodes = [f"A{i:05d}" for i in range(n)]
    transfers: List[Tuple[str, str]] = []
    target_edges = n * avg_degree
    for _ in range(target_edges):
        i = rng.randrange(0, n - 1)
        j = rng.randrange(i + 1, n)
        transfers.append((nodes[i], nodes[j]))
    return validate_and_build_graph(nodes, transfers)


def generate_cyclic_graph(n: int, avg_degree: int = 2, seed: int = SEED) -> Tuple[Dict[str, List[str]], Set[str]]:
    """Generate a reproducible directed graph with a planted 4-node cycle near the start."""
    rng = random.Random(seed + n + 1000)
    nodes = [f"A{i:05d}" for i in range(n)]
    transfers: List[Tuple[str, str]] = [
        (nodes[0], nodes[1]),
        (nodes[1], nodes[2]),
        (nodes[2], nodes[3]),
        (nodes[3], nodes[0]),
    ]
    target_edges = n * avg_degree
    for _ in range(target_edges):
        i = rng.randrange(0, n)
        j = rng.randrange(0, n)
        transfers.append((nodes[i], nodes[j]))
    return validate_and_build_graph(nodes, transfers)


def measure_algorithm(func, adj: Dict[str, List[str]], verts: Set[str], repeats: int = REPEATS) -> Dict[str, float]:
    """Run `func` `repeats` times and record median/mean time, peak memory, and op counts."""
    times_ms: List[float] = []
    last_res = None

    for _ in range(repeats):
        t0 = time.perf_counter()
        last_res = func(adj, verts)
        t1 = time.perf_counter()
        times_ms.append((t1 - t0) * 1000.0)

    tracemalloc.start()
    func(adj, verts)
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "median_ms": round(statistics.median(times_ms), 3),
        "mean_ms": round(statistics.mean(times_ms), 3),
        "peak_kb": round(peak_bytes / 1024.0, 2),
        "nodes_visited": last_res.nodes_visited,
        "edges_inspected": last_res.edges_inspected,
        "has_signal": last_res.has_review_signal,
    }


def main() -> None:
    env_info = {
        "os": f"{platform.system()} {platform.release()}",
        "machine": platform.machine(),
        "python_version": sys.version.split()[0],
        "matplotlib_version": matplotlib.__version__,
        "seed": SEED,
        "repeats": REPEATS,
    }
    print("Environment:", json.dumps(env_info, indent=2))

    rows: List[Dict[str, object]] = []

    for workload, gen_fn in [("Acyclic_DAG", generate_acyclic_graph), ("Cyclic_Early", generate_cyclic_graph)]:
        for n in SIZES:
            adj, verts = gen_fn(n)
            edge_count = sum(len(v) for v in adj.values())

            dfs_stats = measure_algorithm(detect_cycle_dfs_iterative, adj, verts)
            scc_stats = measure_algorithm(detect_rings_scc_iterative, adj, verts)

            assert dfs_stats["has_signal"] == scc_stats["has_signal"], f"Mismatch at {workload} n={n}"

            for alg_name, stats in [("Iterative_DFS", dfs_stats), ("Iterative_Tarjan_SCC", scc_stats)]:
                row = {
                    "workload": workload,
                    "V": n,
                    "E": edge_count,
                    "algorithm": alg_name,
                    "median_ms": stats["median_ms"],
                    "mean_ms": stats["mean_ms"],
                    "peak_kb": stats["peak_kb"],
                    "nodes_visited": stats["nodes_visited"],
                    "edges_inspected": stats["edges_inspected"],
                    "correct_signal": stats["has_signal"],
                }
                rows.append(row)
                print(
                    f"{workload:12s} | V={n:5d} E={edge_count:5d} | {alg_name:20s} | "
                    f"med={stats['median_ms']:6.3f} ms | mem={stats['peak_kb']:7.2f} KB | "
                    f"edges_insp={stats['edges_inspected']:5d}"
                )

    with open("benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump({"environment": env_info, "results": rows}, f, indent=2)

    with open("benchmark_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # Plot 1: Runtime Comparison
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), dpi=150)
    for ax, workload, title in [
        (axes[0], "Acyclic_DAG", "Acyclic Graph (Worst-Case Full Scan)"),
        (axes[1], "Cyclic_Early", "Cyclic Graph (Early-Exit vs Full SCC)"),
    ]:
        for alg, label, marker in [
            ("Iterative_DFS", "Iterative 3-Color DFS", "o"),
            ("Iterative_Tarjan_SCC", "Iterative Tarjan SCC", "s"),
        ]:
            sub = [r for r in rows if r["workload"] == workload and r["algorithm"] == alg]
            ax.plot([r["V"] for r in sub], [r["median_ms"] for r in sub], marker=marker, linewidth=2, label=label)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("Number of Accounts (|V|)")
        ax.set_ylabel("Median Runtime (ms)")
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend()

    plt.tight_layout()
    plt.savefig("runtime_comparison.png", dpi=150)
    plt.close()

    # Plot 2: Peak Memory & Edges Inspected (Acyclic)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), dpi=150)
    sub_dfs = [r for r in rows if r["workload"] == "Acyclic_DAG" and r["algorithm"] == "Iterative_DFS"]
    sub_scc = [r for r in rows if r["workload"] == "Acyclic_DAG" and r["algorithm"] == "Iterative_Tarjan_SCC"]

    axes[0].plot([r["V"] for r in sub_dfs], [r["peak_kb"] for r in sub_dfs], marker="o", linewidth=2, label="Iterative 3-Color DFS")
    axes[0].plot([r["V"] for r in sub_scc], [r["peak_kb"] for r in sub_scc], marker="s", linewidth=2, label="Iterative Tarjan SCC")
    axes[0].set_title("Peak Auxiliary Memory (Acyclic DAG)", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("Number of Accounts (|V|)")
    axes[0].set_ylabel("Peak Memory (KB)")
    axes[0].grid(True, linestyle="--", alpha=0.5)
    axes[0].legend()

    sub_dfs_c = [r for r in rows if r["workload"] == "Cyclic_Early" and r["algorithm"] == "Iterative_DFS"]
    sub_scc_c = [r for r in rows if r["workload"] == "Cyclic_Early" and r["algorithm"] == "Iterative_Tarjan_SCC"]
    axes[1].plot([r["V"] for r in sub_dfs_c], [r["edges_inspected"] for r in sub_dfs_c], marker="o", linewidth=2, label="Iterative 3-Color DFS")
    axes[1].plot([r["V"] for r in sub_scc_c], [r["edges_inspected"] for r in sub_scc_c], marker="s", linewidth=2, label="Iterative Tarjan SCC")
    axes[1].set_title("Edges Inspected (Cyclic Graph)", fontsize=11, fontweight="bold")
    axes[1].set_xlabel("Number of Accounts (|V|)")
    axes[1].set_ylabel("Edges Inspected")
    axes[1].grid(True, linestyle="--", alpha=0.5)
    axes[1].legend()

    plt.tight_layout()
    plt.savefig("memory_and_ops.png", dpi=150)
    plt.close()
    print("Saved benchmark_results.json, benchmark_results.csv, runtime_comparison.png, memory_and_ops.png")


if __name__ == "__main__":
    main()
