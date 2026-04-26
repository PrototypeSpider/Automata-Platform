import io
import sys
import time
import json
import streamlit as st

try:
    import networkx as nx
    import plotly.graph_objects as go
    HAS_NX = True
except ImportError:
    HAS_NX = False

# ── Modular Imports ───────────────────────────────────────────────────────────
from core.automata import simulate_dfa, simulate_nfa
from core.thompson import regex_to_nfa, nfa_to_dict
from core.subset import nfa_to_dfa
from core.minimize import minimize_dfa, minimize_dfa_trace
from core.equivalence import are_equivalent, build_product_automaton
from core.regex_ast import RegexDebugger, print_ast
from core.pda import PDA 
from core.turing_machine import TuringMachine

# ── Utility Imports ─────────────────────────────────────────────────────────
from utils.schema import validate_automaton
from utils.storage import load_automaton_from_file, save_automaton_to_file
from utils.trace import build_execution_trace

# ── AI Tutor Imports ────────────────────────────────────────────────────────
from ai.tutor import explain_transition, explain_acceptance

# ─────────────────────────────────────────────────────────────────────────────
# Page config & Styles
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Automata IDE", page_icon="🤖", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono&family=Syne:wght@700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Syne', sans-serif; }
    .main-title { font-weight: 800; font-size: 2.5rem; background: linear-gradient(135deg, #4fc3f7, #f06292); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .mono { font-family: 'JetBrains Mono', monospace; background: #111; padding: 10px; border-radius: 5px; color: #4fc3f7; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar Routing ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("<h1 class='main-title'>Automata IDE</h1>", unsafe_allow_html=True)
    st.info("Formal Systems Simulator & Compiler")
    menu = st.radio("Navigation", [
        "Dashboard",
        "Storage & Formatting",
        "DFA/NFA Simulator", 
        "Regex Debugger (AST)",
        "Regex Pipeline (NFA-DFA)",
        "DFA Minimization (Steps)",
        "Turing Machine Lab",
        "PDA Simulator",
        "Equivalence Proof"
    ])

# ── Helper: Graph Drawing ─────────────────────────────────────────────────────
def draw_interactive_graph(automaton, active_states=None):
    if not HAS_NX: return st.warning("NetworkX/Plotly not found")
    if active_states is None: active_states = set()
    
    G = nx.MultiDiGraph()
    for (s, sym), d in automaton["transitions"].items():
        if isinstance(d, set):
            for dd in d: G.add_edge(s, dd, label=sym)
        else: G.add_edge(s, d, label=sym)
    
    pos = nx.spring_layout(G, k=1.2)
    edge_x, edge_y = [], []
    for u, v in G.edges():
        x0, y0 = pos[u]; x1, y1 = pos[v]
        edge_x.extend([x0, x1, None]); edge_y.extend([y0, y1, None])

    node_x, node_y, colors = [], [], []
    for node in G.nodes():
        x, y = pos[node]; node_x.append(x); node_y.append(y)
        if node in active_states: colors.append("#ff4b4b")
        elif node in automaton.get("final", []): colors.append("#2e7d32")
        else: colors.append("#444")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=edge_x, y=edge_y, line=dict(width=1, color='#888'), mode='lines'))
    fig.add_trace(go.Scatter(x=node_x, y=node_y, mode='markers+text', text=list(G.nodes()), 
                             marker=dict(size=40, color=colors, line=dict(width=2, color='white')),
                             textfont=dict(color="white")))
    fig.update_layout(showlegend=False, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                      xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                      yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
    st.plotly_chart(fig, use_container_width=True)

# ── Routes ────────────────────────────────────────────────────────────────────

if menu == "Dashboard":
    st.markdown("# 🚀 Welcome to the Automata IDE")
    st.write("This platform is a unified formal systems environment for studying Theory of Computation.")
    cols = st.columns(3)
    cols[0].metric("Core Engine", "V2.0 (Modular)")
    cols[1].metric("Pipeline", "Regex -> ε-NFA -> DFA")
    cols[2].metric("Formalism", "TM/PDA Supported")
    
    st.divider()
    st.markdown("### 📚 Quick Samples")
    if st.button("Load Strings ending in 01"):
        with open("data/sample_dfa.json", "r") as f:
            st.session_state.current_automaton = json.load(f)
        st.success("Sample Loaded!")

elif menu == "Storage & Formatting":
    st.header("💾 Automata Storage & Storage")
    st.markdown("Load automata from files or save current work to JSON.")
    
    file = st.file_uploader("Upload Automaton JSON")
    if file:
        try:
            data = load_automaton_from_file(file)
            ok, msg = validate_automaton(data)
            if ok:
                st.success("✅ Successfully validated and loaded Automaton.")
                st.session_state.current_automaton = data
                st.json(data)
            else:
                st.error(f"❌ Schema Error: {msg}")
        except Exception as e:
            st.error(f"Failed to parse file: {e}")
            
    if "current_automaton" in st.session_state:
        if st.button("Download current session JSON"):
             json_str = json.dumps(st.session_state.current_automaton, indent=4)
             st.download_button("Download machine.json", json_str, file_name="machine.json", mime="application/json")
    
    st.divider()
    st.markdown("### 🧠 AI Intent Generator")
    intent = st.text_input("Describe the language (e.g. 'even number of a and b')", "")
    if st.button("Express Generate"):
        from ai.generator import generate_dfa_from_intent
        res = generate_dfa_from_intent(intent)
        if res:
            st.session_state.current_automaton = res
            st.success("Generated Pattern Matching DFA!")
        else:
            st.warning("Pattern not found in rule-base. Try a regex instead.")

elif menu == "DFA/NFA Simulator":
    st.header("▶️ Universal Automata Simulator")
    
    # Check session state for loaded automaton
    default_val = '{"type":"DFA", "states":["q0","q1"], "alphabet":["0","1"], "start":"q0", "final":["q1"], "transitions":{"q0,0":"q0", "q0,1":"q1", "q1,0":"q1", "q1,1":"q0"}}'
    if "current_automaton" in st.session_state:
        # Convert internal set types back to list for text area
        exportable = st.session_state.current_automaton.copy()
        if isinstance(exportable.get("states"), set): exportable["states"] = list(exportable["states"])
        if isinstance(exportable.get("alphabet"), set): exportable["alphabet"] = list(exportable["alphabet"])
        if isinstance(exportable.get("final"), set): exportable["final"] = list(exportable["final"])
        default_val = json.dumps(exportable, indent=4)

    raw_json = st.text_area("Paste Automaton JSON", default_val, height=200)
    input_str = st.text_input("Input String", "1010")
    
    if st.button("Compile & Run Trace"):
        try:
            a = json.loads(raw_json)
            # Reformat transitions from "q0,0" keys to (q0, 0) tuples
            formatted_trans = {}
            for k, v in a["transitions"].items():
                s, sym = k.split(",")
                formatted_trans[(s, sym)] = set(v) if a["type"] == "NFA" else v
            a["transitions"] = formatted_trans
            a["final"] = set(a["final"])
            a["states"] = set(a["states"])
            a["alphabet"] = set(a["alphabet"])
            
            trace = build_execution_trace(a, input_str)
            st.session_state.sim_trace = trace
            st.session_state.sim_automaton = a
            
        except Exception as e: st.error(f"Error: {e}")

    if "sim_trace" in st.session_state:
        st.divider()
        st.markdown("### 🧭 Time-Travel Step Debugger")
        trace = st.session_state.sim_trace
        a = st.session_state.sim_automaton
        
        step_idx = st.slider("Execution Step", 0, len(trace)-1, 0)
        curr_step_states, curr_sym, explanation = trace[step_idx]
        
        col1, col2 = st.columns([1, 2])
        with col1:
            st.write(f"**Step:** {step_idx}")
            st.write(f"**Reading Symbol:** `{curr_sym if curr_sym else 'START'}`")
            st.write(f"**Active States:** `{curr_step_states}`")
            if curr_step_states & a.get("final", set()):
                st.success("State: ACCEPTING")
            else:
                st.warning("State: REJECTING/PROCESSING")
        with col2:
            st.info(f"**AI Reasoning:**\n{explain_transition(trace[step_idx-1][0] if step_idx > 0 else 'START', curr_sym, curr_step_states)}")
            draw_interactive_graph(a, active_states=curr_step_states)

elif menu == "Regex Debugger (AST)":
    st.header("🐞 Regex AST Debugger")
    regex = st.text_input("Regex", "(a|b)*aba")
    bp = st.multiselect("Breakpoints (Stages)", ["token", "ast", "nfa"], default=["token", "ast"])
    
    if st.button("Start Debugger"):
        dbg = RegexDebugger(regex)
        for b in bp: dbg.set_break(b)
        res = dbg.run()
        
        if "token" in res:
            st.markdown("### 1. Token Stream")
            st.write(res["token"])
        if "ast" in res:
            st.markdown("### 2. Abstract Syntax Tree")
            st.code(print_ast(res["ast"]), language="python")
        if "nfa" in res:
            st.markdown("### 3. Generated ε-NFA")
            nfa_obj = regex_to_nfa(regex)
            st.json(nfa_to_dict(nfa_obj))

elif menu == "Regex Pipeline (NFA-DFA)":
    st.header("🔁 Compiler Pipeline: Regex → DFA")
    regex = st.text_input("Enter Regex", "a(b|c)*")
    if st.button("Compile"):
        nfa_obj = regex_to_nfa(regex)
        nfa = nfa_to_dict(nfa_obj)
        dfa = nfa_to_dfa(nfa)
        
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("ε-NFA")
            st.write(f"States: {len(nfa['states'])}")
            draw_interactive_graph(nfa)
        with col2:
            st.subheader("Subset DFA")
            st.write(f"States: {len(dfa['states'])}")
            draw_interactive_graph(dfa)

elif menu == "DFA Minimization (Steps)":
    st.header("🔥 Partition Refinement Minimizer")
    raw_dfa = st.text_area("Paste DFA JSON", '{"type":"DFA", "states":["q0","q1","q2"], "alphabet":["a","b"], "start":"q0", "final":["q2"], "transitions":{"q0,a":"q1", "q0,b":"q0", "q1,a":"q1", "q1,b":"q2", "q2,a":"q1", "q2,b":"q0"}}')
    if st.button("Run Minmization Trace"):
        a = json.loads(raw_dfa)
        # Format tuples
        trans = {}
        for k, v in a["transitions"].items():
            s, sym = k.split(",")
            trans[(s, sym)] = v
        a["transitions"] = trans
        a["states"] = set(a["states"]); a["alphabet"] = set(a["alphabet"]); a["final"] = set(a["final"])
        
        trace = minimize_dfa_trace(a)
        st.write(f"Refinement Steps: {len(trace)}")
        step = st.select_slider("Partition Step", options=range(len(trace)))
        st.markdown(f"### Partitions at step {step}")
        for idx, group in enumerate(trace[step]):
            st.info(f"Group {idx}: `{group}`")

elif menu == "Turing Machine Lab":
    st.header("🤖 Universal Turing Machine")
    tape_in = st.text_input("Initial Tape", "111")
    if st.button("Execute Increment"):
        tm = TuringMachine(tape_in)
        res = tm.simulate_unary_increment()
        st.success(f"Result: {res}")

elif menu == "PDA Simulator":
    st.header("📚 PDA Stack Simulator")
    st.markdown("Recognizing context-free languages like `( )^n`.")
    pda_in = st.text_input("Enter Parentheses", "(())")
    if st.button("Run PDA Trace"):
        pda = PDA()
        trace = pda.get_stack_states(pda_in)
        if pda.simulate_balanced_parens(pda_in): 
            st.success("✅ String Accepted by Stack-Logic")
        else: 
            st.error("❌ String Rejected (Stack Mismatch)")
        
        st.divider()
        st.write("### 🪜 Stack Progression")
        stack_step = st.select_slider("Stack Step", options=range(len(trace)))
        st.write(f"Stack Contents: `{trace[stack_step]}`")

elif menu == "Equivalence Proof":
    st.header("⚖️ Formal Equivalence Proof")
    st.markdown("Proves if two DFA/NFAs accept the same language using Product Automaton construction.")
    
    colA, colB = st.columns(2)
    r1 = colA.text_input("Regex 1 / Machine 1", "(a|b)*")
    r2 = colB.text_input("Regex 2 / Machine 2", "(b|a)*")
    
    if st.button("Check Equivalence"):
        # Compile machines
        d1 = nfa_to_dfa(nfa_to_dict(regex_to_nfa(r1)))
        d2 = nfa_to_dfa(nfa_to_dict(regex_to_nfa(r2)))
        
        # Build product
        prod = build_product_automaton(d1, d2)
        
        if prod["is_equivalent"]:
            st.success("✅ Formal Proof: Both are EQUIVALENT")
        else:
            st.error(f"❌ NOT EQUIVALENT. Found {len(prod['mismatches'])} mismatch states.")
            st.write(f"First Mismatch: `{prod['mismatches'][0]}`")
            
        with st.expander("🔬 View Product Automaton Graph", expanded=True):
            st.write(f"Product States: {len(prod['states'])}")
            
            # Format product for drawing (tuples back to keys)
            prod_automaton = {
                "states": [str(s) for s in prod["states"]],
                "alphabet": d1["alphabet"],
                "start": str(prod["start"]),
                "final": [str(s) for s in prod["mismatches"]], # Highlight mismatches as target states
                "transitions": {f"{str(s)},{sym}": str(d) for (s, sym), d in prod["transitions"].items()}
            }
            draw_interactive_graph(prod_automaton, active_states={str(s) for s in prod["mismatches"]})