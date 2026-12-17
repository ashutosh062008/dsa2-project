"""
Generates Deliverable 3 (Case_Study_156_Report.docx, ~5-7 pages) and
Deliverable 4 (Case_Study_156_Presentation.pptx, 4 slides) directly from
the measured benchmark_results.json and generated matplotlib plots.
"""

import json
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pptx import Presentation
from pptx.util import Inches as PptInches, Pt as PptPt
from pptx.dml.color import RGBColor as PptRGB


def build_docx(data: dict) -> None:
    doc = Document()

    # Base style
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    # Title Page / Header
    title = doc.add_heading("Case Study No. 156: Detecting Suspicious Transaction Rings", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    sub = doc.add_paragraph(
        "Data Structures and Algorithms II (B.Tech CSE 2025-29, Semester III, Sprint II)\n"
        "Topic: Directed Graphs & Cycle Detection | Language: Python 3 (Standard Library + Matplotlib)"
    )
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 1. Problem Formalization
    doc.add_heading("1. Problem Formalization & Specification", level=1)
    doc.add_paragraph(
        "A financial monitoring team models transfers between accounts as a directed graph G = (V, E), "
        "where each vertex v in V represents a financial account and each directed edge (u, v) in E "
        "represents one or more transfers from account u to account v. A suspicious transaction ring "
        "corresponds to a directed cycle (v_0, v_1, ..., v_k) with v_k = v_0 and k >= 1."
    )
    doc.add_paragraph(
        "Crucially, a detected cycle is treated strictly as a review signal for compliance analysts, "
        "not as proof of wrongdoing. Legitimate operations such as refunds, escrow returns, or "
        "corporate treasury sweeps can also form directed cycles."
    )

    doc.add_heading("1.1 Inputs, Outputs, Assumptions & Constraints", level=2)
    bullets = [
        "Inputs: An iterable of non-empty string account IDs and an iterable of (source, target) transfer pairs.",
        "Outputs: A structured DetectionResult containing has_review_signal (bool), signal_type, a compliance review message, a witness_cycle (for DFS) or flagged_components (for SCC), and operation counters (nodes_visited, edges_inspected).",
        "Assumptions: Unweighted structural model (amounts and timestamps are abstracted away; parallel edges are deduplicated).",
        "Constraints: Graphs may exceed Python's default recursion limit (1000), requiring iterative traversal. Only the Python 3 standard library is used for algorithms.",
    ]
    for b in bullets:
        doc.add_paragraph(b, style="List Bullet")

    doc.add_heading("1.2 Validation Rules & Correctness Invariants", level=2)
    invariants = [
        "Validation Rule 1 (Non-Empty IDs): Empty or whitespace-only account IDs raise ValueError.",
        "Validation Rule 2 (Edge Arity): Transfer records must be 2-tuples/lists (source, target).",
        "Invariant 1 (3-Color DFS): GRAY vertices always form a simple directed path on the explicit stack; a cycle exists iff an edge (u, v) points to a GRAY vertex.",
        "Invariant 2 (BLACK Pruning): A BLACK vertex has no cycles reachable from it and is never revisited.",
        "Invariant 3 (Tarjan SCC): A vertex u is an SCC root iff lowlink[u] == indices[u] upon finishing its adjacency list.",
    ]
    for inv in invariants:
        doc.add_paragraph(inv, style="List Bullet")

    # 2. Algorithm Design & Comparison
    doc.add_heading("2. Algorithm Design & Theoretical Comparison", level=1)
    doc.add_paragraph(
        "We implemented two iterative O(V + E) algorithms using an adjacency list representation "
        "(Dict[str, List[str]]), which avoids the O(V^2) memory cost of an adjacency matrix on sparse financial graphs:"
    )
    doc.add_paragraph(
        "1. Primary Solution — Iterative 3-Color DFS: Uses an explicit stack of [node, neighbor_index] pairs. "
        "It terminates immediately upon finding the first back-edge (GRAY neighbor) and reconstructs a concrete witness cycle.",
        style="List Bullet",
    )
    doc.add_paragraph(
        "2. Alternative / Baseline — Iterative Tarjan's SCC: Computes all maximal strongly connected components "
        "in a single pass. An SCC is flagged if |SCC| >= 2 or if |SCC| == 1 with a self-loop.",
        style="List Bullet",
    )
    doc.add_paragraph(
        "What each establishes: 3-Color DFS establishes cycle existence and provides one witness cycle, making it ideal "
        "for fast yes/no screening. Tarjan's SCC partitions the entire graph into all mutually reachable rings, "
        "which is better when analysts need a complete map of all rings in a batch."
    )

    # 3. Validation & Edge-Case Testing
    doc.add_heading("3. Validation & Edge-Case Testing", level=1)
    doc.add_paragraph(
        "All 10 unit tests in test_detector.py passed (0.017s). Edge cases verified include: "
        "empty graph, single isolated node, self-transfer (A1 -> A1), two-account cycle (A1 <-> A2), "
        "acyclic diamond DAG, duplicate parallel edges, invalid inputs (ValueError), a 5,000-node cycle "
        "and 5,000-node acyclic chain (confirming no RecursionError), and 50 random graphs cross-checked "
        "against an independent Kahn's topological-sort oracle."
    )

    # 4. Benchmark Environment & Results
    doc.add_heading("4. Benchmark Environment & Measured Results", level=1)
    env = data["environment"]
    doc.add_paragraph(
        f"Environment: {env['os']} ({env['machine']}), Python {env['python_version']}, "
        f"Matplotlib {env['matplotlib_version']}. Fixed random seed: {env['seed']}, Repeats: {env['repeats']} (median reported)."
    )

    table = doc.add_table(rows=1, cols=7)
    table.style = "Light Shading Accent 1"
    headers = ["Workload", "|V|", "|E|", "Algorithm", "Median (ms)", "Peak Mem (KB)", "Edges Inspected"]
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h

    for r in data["results"]:
        row_cells = table.add_row().cells
        row_cells[0].text = str(r["workload"])
        row_cells[1].text = str(r["V"])
        row_cells[2].text = str(r["E"])
        row_cells[3].text = str(r["algorithm"])
        row_cells[4].text = f"{r['median_ms']:.3f}"
        row_cells[5].text = f"{r['peak_kb']:.2f}"
        row_cells[6].text = str(r["edges_inspected"])

    doc.add_paragraph()
    doc.add_picture("runtime_comparison.png", width=Inches(6.2))
    doc.add_paragraph("Figure 1: Median runtime (ms) vs. |V| for Acyclic (worst-case) and Cyclic (early-exit) workloads.")

    doc.add_picture("memory_and_ops.png", width=Inches(6.2))
    doc.add_paragraph("Figure 2: Peak auxiliary memory (KB) on Acyclic DAGs and edges inspected on Cyclic graphs.")

    # 5. Interpretation, Limitations & Recommendation
    doc.add_heading("5. Interpretation, Limitations & Recommendation", level=1)
    doc.add_paragraph(
        "Interpretation: On Acyclic DAGs (worst case), both algorithms scale linearly O(V + E), with Iterative DFS "
        "running ~28% faster than Tarjan's SCC at V=10,000 (5.703 ms vs. 7.906 ms) due to lower per-node bookkeeping. "
        "On Cyclic_Early graphs, Iterative DFS inspects only 4 edges and finishes in 1.381 ms at V=10,000, whereas "
        "Tarjan's SCC always inspects all 20,002 edges (7.751 ms)."
    )
    doc.add_paragraph(
        "Where Preferred Approach Performs Poorly: Iterative DFS loses its early-exit advantage on acyclic graphs "
        "or when a cycle lies in the last connected component. Additionally, because it stops at the first cycle, "
        "it cannot enumerate all rings."
    )
    doc.add_paragraph(
        "Model Limitations & Follow-Up Experiment: Our unweighted model ignores transfer amounts, timestamps, and "
        "directionality over time (e.g., A -> B occurring after B -> A is not a true round-trip). A recommended "
        "follow-up experiment is to add temporal window filtering (edges within delta-t) and minimum amount thresholds."
    )

    doc.save("Case_Study_156_Report.docx")
    print("Saved Case_Study_156_Report.docx")


def build_pptx(data: dict) -> None:
    prs = Presentation()
    prs.slide_width = PptInches(13.333)
    prs.slide_height = PptInches(7.5)
    blank_layout = prs.slide_layouts[6]

    def add_header(slide, title_text: str, subtitle_text: str = "") -> None:
        tb = slide.shapes.add_textbox(PptInches(0.6), PptInches(0.35), PptInches(12.1), PptInches(1.0))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.size = PptPt(28)
        p.font.bold = True
        p.font.color.rgb = PptRGB(20, 55, 100)
        if subtitle_text:
            p2 = tf.add_paragraph()
            p2.text = subtitle_text
            p2.font.size = PptPt(14)
            p2.font.color.rgb = PptRGB(90, 90, 90)

    def add_bullets(slide, items: list, left=0.6, top=1.4, width=12.1, height=5.5, font_size=18) -> None:
        tb = slide.shapes.add_textbox(PptInches(left), PptInches(top), PptInches(width), PptInches(height))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, item in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = f"• {item}"
            p.font.size = PptPt(font_size)
            p.space_after = PptPt(10)

    # Slide 1: Scenario & Problem Formalization
    s1 = prs.slides.add_slide(blank_layout)
    add_header(s1, "Case Study 156: Detecting Suspicious Transaction Rings", "Directed Graphs & Cycle Detection | Python 3")
    add_bullets(s1, [
        "Scenario: Financial monitoring team models account transfers as a directed graph G = (V, E).",
        "Goal: Flag circular transfer patterns (directed cycles) for compliance review.",
        "Key Principle: A detected cycle is a review signal, NOT proof of wrongdoing (e.g., refunds/escrow).",
        "Representation: Sparse adjacency list Dict[str, List[str]] -> O(V + E) space vs. O(V^2) matrix.",
        "Constraint: Iterative traversal (explicit stack) to handle |V| > 1,000 without RecursionError.",
    ])

    # Slide 2: Algorithms & Complexity
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, "Algorithms: Iterative 3-Color DFS vs. Tarjan's SCC", "Both O(V + E) worst-case time and O(V) auxiliary space")
    add_bullets(s2, [
        "Primary (Iterative 3-Color DFS): Uses WHITE / GRAY / BLACK states and an explicit stack.",
        "  - Establishes cycle existence + returns a concrete witness cycle.",
        "  - Early-exits on the first back-edge (GRAY neighbor).",
        "Alternative (Iterative Tarjan's SCC): Single-pass strongly connected components.",
        "  - Flags all components with |SCC| >= 2 or |SCC| == 1 with a self-loop.",
        "  - Always scans the full graph (Theta(V + E)) to map every ring.",
        "Validation: 10/10 unit tests passed, including 5,000-node stress tests & Kahn's oracle.",
    ])

    # Slide 3: Experimental Evidence
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, "Experimental Evidence (Seed = 42, Median of 5 Runs)", "Python 3.14.0 on macOS (arm64)")
    s3.shapes.add_picture("runtime_comparison.png", PptInches(0.6), PptInches(1.4), width=PptInches(12.1))
    tb = s3.shapes.add_textbox(PptInches(0.6), PptInches(6.35), PptInches(12.1), PptInches(0.8))
    p = tb.text_frame.paragraphs[0]
    p.text = (
        "At V=10,000: DFS takes 5.703 ms (Acyclic) and 1.381 ms (Cyclic, 4 edges inspected), "
        "while Tarjan SCC takes 7.906 ms (Acyclic) and 7.751 ms (Cyclic, 20,002 edges inspected)."
    )
    p.font.size = PptPt(15)

    # Slide 4: Recommendation & Limitations
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, "Recommendation, Limitations & Next Steps", "Choosing the right tool for the workload")
    add_bullets(s4, [
        "Use Iterative 3-Color DFS for fast, low-memory yes/no screening and early-exit alerts.",
        "Use Iterative Tarjan's SCC when compliance analysts need all rings in a batch.",
        "Limitation 1: DFS loses early-exit advantage on acyclic graphs or late-component cycles.",
        "Limitation 2: Unweighted graph ignores transfer amounts and timestamps (temporal ordering).",
        "Follow-Up Experiment: Add temporal window filtering (delta-t) and minimum amount thresholds.",
    ])

    prs.save("Case_Study_156_Presentation.pptx")
    print("Saved Case_Study_156_Presentation.pptx")


if __name__ == "__main__":
    with open("benchmark_results.json", "r", encoding="utf-8") as f:
        benchmark_data = json.load(f)
    build_docx(benchmark_data)
    build_pptx(benchmark_data)
