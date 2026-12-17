// Case Study No. 156: Interactive Transaction Ring Explorer & Benchmark Viewer

const PRESETS = {
  ring4: [
    ["A1", "A2"],
    ["A2", "A3"],
    ["A3", "A4"],
    ["A4", "A1"],
    ["A2", "A5"],
  ],
  two: [
    ["A1", "A2"],
    ["A2", "A1"],
    ["A2", "A3"],
  ],
  self: [
    ["A1", "A1"],
    ["A1", "A2"],
  ],
  dag: [
    ["A1", "A2"],
    ["A1", "A3"],
    ["A2", "A4"],
    ["A3", "A4"],
    ["A4", "A5"],
  ],
  multi: [
    ["A1", "A2"],
    ["A2", "A1"],
    ["A2", "A3"],
    ["A3", "A4"],
    ["A4", "A5"],
    ["A5", "A3"],
  ],
};

// Measured benchmark data from benchmark_results.json (Seed = 42, Median of 5 runs)
const BENCHMARK_DATA = [
  { workload: "Acyclic_DAG", V: 500, E: 982, algorithm: "Iterative 3-Color DFS", median_ms: 0.221, peak_kb: 35.64, edges_inspected: 982 },
  { workload: "Acyclic_DAG", V: 500, E: 982, algorithm: "Iterative Tarjan SCC", median_ms: 0.346, peak_kb: 36.42, edges_inspected: 982 },
  { workload: "Acyclic_DAG", V: 1000, E: 1990, algorithm: "Iterative 3-Color DFS", median_ms: 0.467, peak_kb: 71.24, edges_inspected: 1990 },
  { workload: "Acyclic_DAG", V: 1000, E: 1990, algorithm: "Iterative Tarjan SCC", median_ms: 0.704, peak_kb: 82.15, edges_inspected: 1990 },
  { workload: "Acyclic_DAG", V: 2500, E: 4990, algorithm: "Iterative 3-Color DFS", median_ms: 1.285, peak_kb: 146.31, edges_inspected: 4990 },
  { workload: "Acyclic_DAG", V: 2500, E: 4990, algorithm: "Iterative Tarjan SCC", median_ms: 1.830, peak_kb: 188.31, edges_inspected: 4990 },
  { workload: "Acyclic_DAG", V: 5000, E: 9988, algorithm: "Iterative 3-Color DFS", median_ms: 2.710, peak_kb: 292.47, edges_inspected: 9988 },
  { workload: "Acyclic_DAG", V: 5000, E: 9988, algorithm: "Iterative Tarjan SCC", median_ms: 3.904, peak_kb: 387.31, edges_inspected: 9988 },
  { workload: "Acyclic_DAG", V: 10000, E: 19979, algorithm: "Iterative 3-Color DFS", median_ms: 5.703, peak_kb: 584.92, edges_inspected: 19979 },
  { workload: "Acyclic_DAG", V: 10000, E: 19979, algorithm: "Iterative Tarjan SCC", median_ms: 7.906, peak_kb: 785.28, edges_inspected: 19979 },
  { workload: "Cyclic_Early", V: 500, E: 1002, algorithm: "Iterative 3-Color DFS", median_ms: 0.047, peak_kb: 19.11, edges_inspected: 4 },
  { workload: "Cyclic_Early", V: 500, E: 1002, algorithm: "Iterative Tarjan SCC", median_ms: 0.325, peak_kb: 80.01, edges_inspected: 1002 },
  { workload: "Cyclic_Early", V: 1000, E: 2002, algorithm: "Iterative 3-Color DFS", median_ms: 0.087, peak_kb: 38.11, edges_inspected: 4 },
  { workload: "Cyclic_Early", V: 1000, E: 2002, algorithm: "Iterative Tarjan SCC", median_ms: 0.687, peak_kb: 168.05, edges_inspected: 2002 },
  { workload: "Cyclic_Early", V: 2500, E: 5003, algorithm: "Iterative 3-Color DFS", median_ms: 0.269, peak_kb: 79.89, edges_inspected: 4 },
  { workload: "Cyclic_Early", V: 2500, E: 5003, algorithm: "Iterative Tarjan SCC", median_ms: 1.850, peak_kb: 379.01, edges_inspected: 5003 },
  { workload: "Cyclic_Early", V: 5000, E: 10003, algorithm: "Iterative 3-Color DFS", median_ms: 0.639, peak_kb: 159.80, edges_inspected: 4 },
  { workload: "Cyclic_Early", V: 5000, E: 10003, algorithm: "Iterative Tarjan SCC", median_ms: 3.730, peak_kb: 627.89, edges_inspected: 10003 },
  { workload: "Cyclic_Early", V: 10000, E: 20002, algorithm: "Iterative 3-Color DFS", median_ms: 1.381, peak_kb: 319.88, edges_inspected: 4 },
  { workload: "Cyclic_Early", V: 10000, E: 20002, algorithm: "Iterative Tarjan SCC", median_ms: 7.751, peak_kb: 1572.96, edges_inspected: 20002 },
];

let edges = [...PRESETS.ring4];
let highlightedNodes = new Set();

const canvas = document.getElementById("graph-canvas");
const ctx = canvas.getContext("2d");
const edgeListEl = document.getElementById("edge-list");
const edgeCountEl = document.getElementById("edge-count");
const resultBox = document.getElementById("result-box");

function buildGraph(edgeArr) {
  const adj = new Map();
  const vertices = new Set();
  const seen = new Set();
  for (const [u, v] of edgeArr) {
    vertices.add(u);
    vertices.add(v);
    if (!adj.has(u)) adj.set(u, []);
    if (!adj.has(v)) adj.set(v, []);
    const key = `${u}->${v}`;
    if (!seen.has(key)) {
      seen.add(key);
      adj.get(u).push(v);
    }
  }
  return { adj, vertices: Array.from(vertices).sort() };
}

function detectCycleDFS(adj, vertices) {
  const WHITE = 0, GRAY = 1, BLACK = 2;
  const color = new Map(vertices.map((v) => [v, WHITE]));
  const parent = new Map();
  let edgesInspected = 0;

  for (const start of vertices) {
    if (color.get(start) !== WHITE) continue;
    color.set(start, GRAY);
    parent.set(start, null);
    const stack = [[start, 0]];

    while (stack.length > 0) {
      const top = stack[stack.length - 1];
      const u = top[0];
      const neighbors = adj.get(u) || [];
      if (top[1] < neighbors.length) {
        const v = neighbors[top[1]++];
        edgesInspected++;
        if (color.get(v) === GRAY) {
          const cycle = [v];
          let curr = u;
          while (curr !== null && curr !== v) {
            cycle.push(curr);
            curr = parent.get(curr);
          }
          cycle.push(v);
          cycle.reverse();
          return { hasSignal: true, cycle, edgesInspected };
        } else if (color.get(v) === WHITE) {
          color.set(v, GRAY);
          parent.set(v, u);
          stack.push([v, 0]);
        }
      } else {
        color.set(u, BLACK);
        stack.pop();
      }
    }
  }
  return { hasSignal: false, cycle: [], edgesInspected };
}

function detectRingsSCC(adj, vertices) {
  let indexCounter = 0;
  const indices = new Map();
  const lowlink = new Map();
  const onStack = new Set();
  const sccStack = [];
  const flagged = [];
  let edgesInspected = 0;

  for (const start of vertices) {
    if (indices.has(start)) continue;
    const callStack = [[start, 0, false, null]];
    while (callStack.length > 0) {
      const frame = callStack[callStack.length - 1];
      const u = frame[0];
      const idx = frame[1];
      if (idx === 0 && !indices.has(u)) {
        indices.set(u, indexCounter);
        lowlink.set(u, indexCounter);
        indexCounter++;
        sccStack.push(u);
        onStack.add(u);
      }
      if (frame[2]) {
        lowlink.set(u, Math.min(lowlink.get(u), lowlink.get(frame[3])));
        frame[2] = false;
        frame[3] = null;
      }
      const neighbors = adj.get(u) || [];
      if (idx < neighbors.length) {
        const v = neighbors[idx];
        frame[1] = idx + 1;
        edgesInspected++;
        if (!indices.has(v)) {
          frame[2] = true;
          frame[3] = v;
          callStack.push([v, 0, false, null]);
        } else if (onStack.has(v)) {
          lowlink.set(u, Math.min(lowlink.get(u), indices.get(v)));
        }
      } else {
        if (lowlink.get(u) === indices.get(u)) {
          const comp = [];
          while (true) {
            const w = sccStack.pop();
            onStack.delete(w);
            comp.push(w);
            if (w === u) break;
          }
          comp.reverse();
          const selfLoop = comp.length === 1 && (adj.get(comp[0]) || []).includes(comp[0]);
          if (comp.length >= 2 || selfLoop) flagged.push(comp);
        }
        callStack.pop();
      }
    }
  }
  return { hasSignal: flagged.length > 0, flagged, edgesInspected };
}

function drawGraph() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const { adj, vertices } = buildGraph(edges);
  if (vertices.length === 0) {
    ctx.fillStyle = "#64748b";
    ctx.font = "15px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText("No accounts in graph. Add a transfer or select a preset.", canvas.width / 2, canvas.height / 2);
    return;
  }

  const cx = canvas.width / 2;
  const cy = canvas.height / 2;
  const r = Math.min(cx, cy) - 65;
  const pos = new Map();
  vertices.forEach((v, i) => {
    const angle = (2 * Math.PI * i) / vertices.length - Math.PI / 2;
    pos.set(v, { x: cx + r * Math.cos(angle), y: cy + r * Math.sin(angle) });
  });

  // Draw edges
  ctx.strokeStyle = "#94a3b8";
  ctx.fillStyle = "#94a3b8";
  ctx.lineWidth = 2;
  for (const [u, neighbors] of adj.entries()) {
    for (const v of neighbors) {
      const p1 = pos.get(u);
      const p2 = pos.get(v);
      if (u === v) {
        ctx.beginPath();
        ctx.arc(p1.x + 18, p1.y - 18, 16, 0, 2 * Math.PI);
        ctx.stroke();
      } else {
        const dx = p2.x - p1.x;
        const dy = p2.y - p1.y;
        const len = Math.hypot(dx, dy);
        const ux = dx / len;
        const uy = dy / len;
        const sx = p1.x + ux * 22;
        const sy = p1.y + uy * 22;
        const ex = p2.x - ux * 24;
        const ey = p2.y - uy * 24;

        ctx.beginPath();
        ctx.moveTo(sx, sy);
        ctx.lineTo(ex, ey);
        ctx.stroke();

        // Arrowhead
        const headLen = 9;
        const ang = Math.atan2(ey - sy, ex - sx);
        ctx.beginPath();
        ctx.moveTo(ex, ey);
        ctx.lineTo(ex - headLen * Math.cos(ang - Math.PI / 6), ey - headLen * Math.sin(ang - Math.PI / 6));
        ctx.lineTo(ex - headLen * Math.cos(ang + Math.PI / 6), ey - headLen * Math.sin(ang + Math.PI / 6));
        ctx.closePath();
        ctx.fill();
      }
    }
  }

  // Draw nodes
  for (const v of vertices) {
    const { x, y } = pos.get(v);
    const isFlagged = highlightedNodes.has(v);
    ctx.beginPath();
    ctx.arc(x, y, 22, 0, 2 * Math.PI);
    ctx.fillStyle = isFlagged ? "#f59e0b" : "#0f294a";
    ctx.fill();
    ctx.lineWidth = 2.5;
    ctx.strokeStyle = isFlagged ? "#b45309" : "#ffffff";
    ctx.stroke();

    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 12px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(v, x, y);
  }
}

function renderEdgeList() {
  edgeListEl.innerHTML = "";
  edgeCountEl.textContent = edges.length;
  edges.forEach(([u, v]) => {
    const li = document.createElement("li");
    li.textContent = `${u} → ${v}`;
    edgeListEl.appendChild(li);
  });
  drawGraph();
}

// Event Listeners
document.querySelectorAll(".preset-btns .chip").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".preset-btns .chip").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    edges = [...PRESETS[btn.dataset.preset]];
    highlightedNodes.clear();
    resultBox.className = "result-box neutral";
    resultBox.innerHTML = "<strong>Ready:</strong> Select an algorithm to inspect the transaction graph.";
    renderEdgeList();
  });
});

document.getElementById("edge-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const src = document.getElementById("src-input").value.trim();
  const dst = document.getElementById("dst-input").value.trim();
  if (src && dst) {
    edges.push([src, dst]);
    document.getElementById("src-input").value = "";
    document.getElementById("dst-input").value = "";
    highlightedNodes.clear();
    renderEdgeList();
  }
});

document.getElementById("clear-btn").addEventListener("click", () => {
  edges = [];
  highlightedNodes.clear();
  resultBox.className = "result-box neutral";
  resultBox.innerHTML = "<strong>Cleared:</strong> Add transfers or choose a preset.";
  renderEdgeList();
});

document.getElementById("run-dfs").addEventListener("click", () => {
  const { adj, vertices } = buildGraph(edges);
  const res = detectCycleDFS(adj, vertices);
  highlightedNodes = new Set(res.cycle);
  drawGraph();
  if (res.hasSignal) {
    resultBox.className = "result-box warn";
    resultBox.innerHTML = `<strong>Review Signal (Iterative DFS):</strong> Circular pattern detected: <code>${res.cycle.join(" → ")}</code> (${res.edgesInspected} edges inspected). <em>Not proof of wrongdoing.</em>`;
  } else {
    resultBox.className = "result-box ok";
    resultBox.innerHTML = `<strong>Clean (Iterative DFS):</strong> No circular transfer patterns detected (${res.edgesInspected} edges inspected).`;
  }
});

document.getElementById("run-scc").addEventListener("click", () => {
  const { adj, vertices } = buildGraph(edges);
  const res = detectRingsSCC(adj, vertices);
  highlightedNodes = new Set(res.flagged.flat());
  drawGraph();
  if (res.hasSignal) {
    const ringsStr = res.flagged.map((c) => `[${c.join(", ")}]`).join(" · ");
    resultBox.className = "result-box warn";
    resultBox.innerHTML = `<strong>Review Signal (Tarjan SCC):</strong> ${res.flagged.length} ring(s) flagged: <code>${ringsStr}</code> (${res.edgesInspected} edges inspected). <em>Not proof of wrongdoing.</em>`;
  } else {
    resultBox.className = "result-box ok";
    resultBox.innerHTML = `<strong>Clean (Tarjan SCC):</strong> No non-trivial strongly connected rings detected (${res.edgesInspected} edges inspected).`;
  }
});

// Benchmark table rendering
function renderBenchTable(workload) {
  const tbody = document.querySelector("#bench-table tbody");
  tbody.innerHTML = "";
  BENCHMARK_DATA.filter((r) => r.workload === workload).forEach((r) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${r.V.toLocaleString()}</td>
      <td>${r.E.toLocaleString()}</td>
      <td>${r.algorithm}</td>
      <td><strong>${r.median_ms.toFixed(3)}</strong></td>
      <td>${r.peak_kb.toFixed(2)}</td>
      <td>${r.edges_inspected.toLocaleString()}</td>
    `;
    tbody.appendChild(tr);
  });
}

document.querySelectorAll(".toggle-bar .chip").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".toggle-bar .chip").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    renderBenchTable(btn.dataset.workload);
  });
});

// Initialize
renderEdgeList();
renderBenchTable("Acyclic_DAG");
