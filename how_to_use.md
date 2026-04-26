# 📖 How to Use the Automata IDE

Welcome to your new Formal Systems workspace. This guide covers the core modules and how to navigate them effectively.

## 1. ▶️ Universal Simulator
- **Loading Data**: You can paste JSON directly in the text area, or use the **Quick Load** buttons on the Dashboard to load classic problems (e.g., "Ends with 01").
- **Execution**: Enter a binary or symbol string in the input box and click **Compile & Run**.
- **Debugging**: Use the **Execution Step Slider** at the bottom. As you move the slider, notice the **Active States** highlight in red on the graph and the **AI Reasoning** panel explaining the logic.

## 2. 🐞 Regex AST Debugger
- Enter any regular expression (e.g., `(a|b)*aba`).
- Select **Breakpoints**: 
  - `token`: View the raw character stream.
  - `ast`: View the structured tree representing operator precedence.
  - `nfa`: View the resulting Thompson ε-NFA states.
- Click **Start Debugger** to see the compiler-level breakdown.

## 3. 🔁 Regex Pipeline (Side-by-Side)
- Enter a regex and click **Compile**.
- The IDE will generate the ε-NFA and the converted Subset-DFA side-by-side. 
- You can compare the complexity (state counts) and visualize the transformation instantly.

## 4. 🔥 DFA Minimization
- Paste a DFA (e.g., from the pipeline or a sample).
- Click **Run Minimization Trace**.
- Use the **Partition Step Slider**. This shows you how the algorithm groups states into equivalence classes until the partitions are stable.

## 5. ⚖️ Equivalence Proof
- Enter two different Regex strings or Machine specs.
- Click **Check Equivalence**.
- If they are different, use the **View Product Automaton Graph** expander to see exactly where the machines "disagree" on acceptance.

## 💾 Saving Your Work
- Go to the **Storage & Formatting** module.
- Click **Download machine.json** to save your current work for later use.
- You can upload this file back into any module to resume your research.
