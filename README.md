# 🔍 Transaction Ring Detector
### Detecting Suspicious Transaction Rings Using Data Structures and Algorithms

## 📌 Project Overview

The **Transaction Ring Detector** is a Python-based project developed to identify suspicious transaction patterns in financial transaction networks using Data Structures and Algorithms (DSA).

In financial systems, multiple accounts may transfer money between each other in circular patterns. These circular transaction structures can be difficult to identify manually.

This project models financial transactions as a **Directed Graph** and applies graph traversal algorithms to detect cycles and strongly connected components (SCCs).

The system identifies potentially suspicious transaction structures and generates signals for further investigation.

**Important:** A detected cycle or strongly connected component is only a review signal. It does not prove fraud or illegal activity.

## 🎯 Project Objectives

- Represent financial transactions using graph data structures.
- Detect circular transaction patterns.
- Identify strongly connected components.
- Apply efficient graph algorithms.
- Compare two different graph-based approaches.
- Generate useful signals for financial transaction analysis.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Programming Language |
| Graph | Transaction Network Representation |
| DFS | Cycle Detection |
| Tarjan's Algorithm | Strongly Connected Components |
| Python Standard Library | Data Structures and Utilities |
| Unittest | Testing |

## 🧠 Algorithms Implemented

### 1. Iterative DFS – 3-Color Cycle Detection

The primary algorithm uses Depth-First Search with three vertex states:

- **WHITE:** Vertex has not been visited.
- **GRAY:** Vertex is currently being explored.
- **BLACK:** Vertex has been completely explored.

When DFS encounters an edge pointing to a GRAY vertex, it detects a back edge, which indicates a directed cycle.

**Why Iterative DFS?**

It uses an explicit stack instead of recursive function calls, helping avoid recursion-depth limitations.

### 2. Iterative Tarjan's Strongly Connected Components (SCC)

Tarjan's algorithm identifies strongly connected components in a directed graph.

An SCC is a group of vertices where every vertex is reachable from every other vertex within the group.

The implementation uses:

- Discovery Index
- Low-Link Values
- Stack
- On-Stack Tracking

A non-trivial SCC can indicate a group of accounts involved in circular transaction relationships.

**Why use this algorithm?**

It provides an alternative graph-analysis approach and helps identify interconnected groups of transaction accounts.

## 🔄 Project Workflow

1. Collect transaction information.
2. Represent transactions as a directed graph.
3. Create an adjacency-list representation.
4. Apply Iterative DFS for cycle detection.
5. Apply Iterative Tarjan's algorithm for SCC detection.
6. Analyze detected cycles and components.
7. Generate suspicious-pattern review signals.
8. Display the analysis results.

## 📊 Graph Representation

The project represents financial accounts as vertices (nodes) and transactions as directed edges.

For example:

```text
Account A → Account B
Account B → Account C
Account C → Account A
```

This structure creates a directed cycle.

The system detects this circular relationship and flags it for further review.

## ⏱️ Time and Space Complexity

For a graph with:

- V = Number of vertices (accounts)
- E = Number of edges (transactions)

| Algorithm | Time Complexity | Space Complexity |
|---|---|---|
| Iterative DFS | O(V + E) | O(V) |
| Iterative Tarjan SCC | O(V + E) | O(V) |

Both algorithms provide linear-time graph analysis.

## 🧪 Testing

The project includes automated tests using Python's built-in `unittest` framework.

Testing covers:

- Directed cycle detection.
- Acyclic graph detection.
- Strongly connected components.
- Disconnected graph structures.
- Graph traversal correctness.
- Algorithm comparison.

Kahn's Topological Sorting algorithm is also used as an independent validation approach for cycle detection.

## 📁 Project Structure

```text
Transaction-Ring-Detector/
│
├── main.py
├── graph.py
├── cycle_detection.py
├── tarjan_scc.py
├── tests/
│   └── test_transaction_ring.py
│
├── README.md
└── requirements.txt
```

*Note: Update the filenames and folders according to your actual repository structure.*

## 🚀 Installation and Execution

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project

```bash
cd Transaction-Ring-Detector
```

### 3. Run the Project

```bash
python3 main.py
```

### 4. Run Unit Tests

```bash
python3 -m unittest discover -s tests
```

No external Python packages are required if the implementation uses only the Python standard library.

## 💡 Key Learning Outcomes

Through this project, we explored:

- Graph Data Structures.
- Directed Graphs.
- Adjacency Lists.
- Depth-First Search.
- Cycle Detection.
- Three-Color DFS Technique.
- Strongly Connected Components.
- Tarjan's Algorithm.
- Iterative Graph Traversal.
- Time and Space Complexity.
- Unit Testing.

## 🔮 Future Enhancements

- Real-time transaction monitoring.
- Integration with financial transaction datasets.
- Interactive graph visualization.
- Account relationship analysis.
- Risk scoring for suspicious transaction patterns.
- Web-based dashboard for graph analysis.

## 👨‍💻 Developer

**Ashutosh Mishra**

B.Tech – Computer Science and Engineering  
ITM Skills University

## 📄 Disclaimer

This project is developed for educational purposes as part of a Data Structures and Algorithms case study.

The detection of a cycle or strongly connected component does not establish fraudulent activity. All detected patterns require further investigation and validation.

---

⭐ If you find this project interesting, consider giving the repository a star!
