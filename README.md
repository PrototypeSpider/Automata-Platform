# 🤖 Automata-Platform: Professional formal CS Workbench

A high-fidelity **Theory of Computation (TOC)** Integrated Development Environment. This platform provides a complete compiler pipeline for Regular Languages, from high-level regex parsing to minimized, equivalent DFAs.

## 🌟 Key Theoretical Engines

### 1. ⚙️ Compiler Pipeline
- **Regex Parser**: A recursive-descent AST generator with proper operator precedence (`|` < `concat` < `*`).
- **Thompson Construction**: A production-grade ε-NFA generator using the "Fragment" method.
- **Powerset Construction**: Converts non-deterministic ε-NFAs into optimal DFAs.

### 2. 🧪 Formal Verification
- **DFA Equivalence**: Uses **Product Automaton** construction to formally prove if two machines (or regex) define the same language. 
- **Partition Refinement**: Implements the Hopcroft algorithm for DFA minimization with animated step-by-step visualization.

### 3. 🎬 Interactive Visualization
- **Plotly Engine**: High-performance graph rendering with active state highlighting.
- **Trace Debugger**: A "Time-Travel" slider allowing you to scrub through machine execution backwards and forwards.
- **AI Tutor**: Real-time natural language explanations for every state transition and acceptance logic.

## 📂 Project Structure
- `core/`: Formal engines (Thompson, AST, Subset, Equivalence, Minimize).
- `ai/`: Intent parsing and tutoring reasoning.
- `ui/`: Visualization components and Plotly wrappers.
- `utils/`: JSON schema validation and execution traces.
- `data/`: Sample datasets for academic problems.

## 🛠️ Quick Start
1. **Requirements**: `pip install streamlit networkx plotly matplotlib`
2. **Launch**: `streamlit run app.py`

---
*Developed for research and educational excellence in Formal Languages.*
