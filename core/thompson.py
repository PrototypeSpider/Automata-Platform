# core/thompson.py
from collections import defaultdict
from core.regex_ast import Char, Star, Union, Concat, parse_regex

class ENFA:
    def __init__(self):
        self.start = None
        self.accept = None
        self.transitions = defaultdict(set)
        self.states = set()

state_id = 0
def new_state():
    global state_id
    s = f"q{state_id}"
    state_id += 1
    return s

def build_thompson(node):
    """Recursive function to build ε-NFA from AST Node."""
    if isinstance(node, Char):
        s, f = new_state(), new_state()
        nfa = ENFA()
        nfa.start, nfa.accept = s, f
        nfa.transitions[(s, node.v)].add(f)
        nfa.states.update({s, f})
        return nfa

    if isinstance(node, Concat):
        left = build_thompson(node.l)
        right = build_thompson(node.r)
        # Thompson Concat: Merge accept(left) with start(right) via epsilon
        left.transitions[(left.accept, "ε")].add(right.start)
        nfa = ENFA()
        nfa.start, nfa.accept = left.start, right.accept
        nfa.transitions.update(left.transitions)
        nfa.transitions.update(right.transitions)
        nfa.states = left.states | right.states
        return nfa

    if isinstance(node, Union):
        left = build_thompson(node.l)
        right = build_thompson(node.r)
        s, f = new_state(), new_state()
        nfa = ENFA()
        nfa.start, nfa.accept = s, f
        # New start to both starts
        nfa.transitions[(s, "ε")].update([left.start, right.start])
        # Both accepts to new accept
        nfa.transitions[(left.accept, "ε")].add(f)
        nfa.transitions[(right.accept, "ε")].add(f)
        nfa.transitions.update(left.transitions)
        nfa.transitions.update(right.transitions)
        nfa.states = left.states | right.states | {s, f}
        return nfa

    if isinstance(node, Star):
        a = build_thompson(node.n)
        s, f = new_state(), new_state()
        nfa = ENFA()
        nfa.start, nfa.accept = s, f
        # New start to old start and new accept
        nfa.transitions[(s, "ε")].update([a.start, f])
        # Old accept to old start and new accept
        nfa.transitions[(a.accept, "ε")].update([a.start, f])
        nfa.transitions.update(a.transitions)
        nfa.states = a.states | {s, f}
        return nfa

def regex_to_nfa(regex_str):
    """Bridge function mapping regex string to ENFA object."""
    global state_id
    state_id = 0 # Reset for new NFA
    ast = parse_regex(regex_str)
    return build_thompson(ast)

def nfa_to_dict(enfa):
    """Converts internal ENFA object to standard Automaton JSON format."""
    alphabet = set()
    trans_json = {}
    for (s, sym), targets in enfa.transitions.items():
        if sym != "ε": alphabet.add(sym)
        trans_json[f"{s},{sym}"] = list(targets)
    
    return {
        "type": "NFA",
        "states": list(enfa.states),
        "alphabet": list(alphabet),
        "start": enfa.start,
        "final": [enfa.accept],
        "transitions": enfa.transitions # Keep tuples for core engine use
    }
