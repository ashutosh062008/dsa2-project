# Algorithm Design Document — Case Study No. 156: Detecting Suspicious Transaction Rings

## 1. Problem Definition
A financial monitoring team models transfers between accounts as a directed graph $G = (V, E)$, where:
- Each vertex $v \in V$ represents a financial account.
- Each directed edge $(u, v) \in E$ represents one or more transfers from account $u$ to account $v$.

A **suspicious transaction ring** corresponds to a directed cycle in $G$: a sequence of accounts $(v_0, v_1, \dots, v_k)$ with $k \ge 1$, $(v_i, v_{i+1}) \in E$ for all $0 \le i < k$, and $v_k = v_0$.
- If $k = 1$, $(v_0, v_0)$ is a **self-transfer**.
- If $k = 2$, $(v_0, v_1, v_0)$ is a **two-account cycle**.

**Important Modeling Note:** A detected cycle is treated strictly as a **review signal** for compliance analysts, not as proof of wrongdoing (legitimate business operations such as refunds, escrow returns, or treasury sweeps can also form cycles).

---

## 2. Input / Output Specification, Assumptions, and Constraints

### Inputs
- `accounts`: An iterable of unique, non-empty string account IDs.
- `transfers`: An iterable of `(source, target)` pairs, where each element is a non-empty string account ID.

### Outputs
A structured `DetectionResult` containing:
- `has_review_signal` (`bool`): `True` if at least one directed cycle exists, `False` otherwise.
- `signal_type` (`str`): `"CYCLE_DETECTED"`, `"NO_CYCLE"`, `"SCC_RINGS_DETECTED"`, or `"NO_RINGS"`.
- `message` (`str`): Human-readable compliance review message.
- `witness_cycle` (`Optional[List[str]]`): For DFS, a concrete cycle `[v_0, v_1, ..., v_0]`.
- `flagged_components` (`Optional[List[List[str]]]`): For SCC, all non-trivial strongly connected components (size $\ge 2$ or size $1$ with a self-loop).
- `nodes_visited`, `edges_inspected` (`int`): Operation counters for empirical analysis.

### Assumptions & Constraints
1. **Unweighted Structural Model:** Transfer amounts, timestamps, and frequencies are abstracted away; parallel edges $(u, v)$ are deduplicated during graph construction.
2. **Large Graph Support:** $|V|$ may exceed Python's default recursion limit ($1000$), so all graph traversals must be **iterative** (no recursion).
3. **Standard Library Only:** Core algorithms use only the Python 3 standard library.

---

## 3. Validation Rules and Correctness Invariants

### Validation Rules
1. **Non-Empty Account IDs:** Every account ID in `accounts` and `transfers` must be a non-empty, non-whitespace string; otherwise `ValueError` is raised.
2. **Valid Edge Arity:** Every transfer record must be a 2-tuple/list `(source, target)`; malformed records raise `ValueError`.
3. **Implicit Vertex Registration:** Any valid account appearing in `transfers` is automatically added to $V$ if not already in `accounts`.

### Correctness Invariants
1. **3-Color DFS Invariant:** At every step, `GRAY` vertices form a single simple directed path from the current root to the top of the explicit stack. A directed cycle exists if and only if an edge $(u, v)$ is encountered where `color[v] == GRAY` (a back-edge).
2. **BLACK-Node Pruning Invariant:** Once a vertex $u$ is marked `BLACK`, all vertices reachable from $u$ have been completely explored without finding a cycle; therefore, $u$ never needs to be revisited.
3. **Tarjan SCC Invariant:** A vertex $u$ is the root of an SCC if and only if `lowlink[u] == indices[u]` upon finishing $u$'s adjacency list, and all members of that SCC sit contiguously above $u$ on `scc_stack`.

---

## 4. Pseudocode

### Primary Approach: Iterative 3-Color DFS
```text
function DETECT_CYCLE_DFS_ITERATIVE(adj, V):
    color[v] <- WHITE for all v in V
    parent <- empty map

    for start in sorted(V):
        if color[start] != WHITE: continue
        color[start] <- GRAY
        parent[start] <- NULL
        stack <- [(start, 0)]

        while stack is not empty:
            (u, idx) <- top(stack)
            if idx < length(adj[u]):
                stack.top.idx <- idx + 1
                v <- adj[u][idx]
                if color[v] == GRAY:
                    return RECONSTRUCT_CYCLE(parent, u, v)
                else if color[v] == WHITE:
                    color[v] <- GRAY
                    parent[v] <- u
                    stack.push((v, 0))
            else:
                color[u] <- BLACK
                stack.pop()

    return NO_CYCLE
```

### Alternative / Baseline: Iterative Tarjan's SCC
```text
function DETECT_RINGS_SCC_ITERATIVE(adj, V):
    index_counter <- 0
    indices, lowlink <- empty maps
    scc_stack <- empty stack; on_stack <- empty set
    flagged <- empty list

    for start in sorted(V):
        if start in indices: continue
        call_stack <- [(start, 0, False, NULL)]
        while call_stack is not empty:
            (u, idx, returning, child) <- top(call_stack)
            if idx == 0 and u not in indices:
                indices[u] <- lowlink[u] <- index_counter++
                scc_stack.push(u); on_stack.add(u)
            if returning:
                lowlink[u] <- min(lowlink[u], lowlink[child])
                call_stack.top.returning <- False
            if idx < length(adj[u]):
                v <- adj[u][idx]
                call_stack.top.idx <- idx + 1
                if v not in indices:
                    call_stack.top.(returning, child) <- (True, v)
                    call_stack.push((v, 0, False, NULL))
                else if v in on_stack:
                    lowlink[u] <- min(lowlink[u], indices[v])
            else:
                if lowlink[u] == indices[u]:
                    pop vertices from scc_stack until u into component
                    if |component| >= 2 or (|component| == 1 and u in adj[u]):
                        flagged.append(component)
                call_stack.pop()
    return flagged
```

---

## 5. Complexity Analysis & Data-Structure Justification

| Metric | Iterative 3-Color DFS | Iterative Tarjan's SCC |
| :--- | :--- | :--- |
| **Time Complexity (Worst-Case)** | $O(V + E)$ | $O(V + E)$ |
| **Time Complexity (Early Cycle)** | $O(1)$ to $O(V + E)$ (early exit) | $\Theta(V + E)$ (always scans full graph) |
| **Auxiliary Space** | $O(V)$ (`color`, `parent`, `stack`) | $O(V)$ (`indices`, `lowlink`, `scc_stack`, `call_stack`, `on_stack`) |

**Data-Structure Justification:**
- **Adjacency List (`Dict[str, List[str]]`)** over Adjacency Matrix: Financial transaction graphs are sparse ($|E| \ll |V|^2$). An adjacency matrix would require $O(V^2)$ memory (e.g., $\sim 100\text{ MB}$ for $V = 10{,}000$), whereas an adjacency list requires only $O(V + E)$ space.
- **Explicit Stack** over Recursion: Prevents `RecursionError` on deep chains or large cycles ($|V| > 1000$).
