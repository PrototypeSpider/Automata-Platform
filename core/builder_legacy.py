import json
from collections import deque
try:
    from graphviz import Digraph
except ImportError:
    Digraph = None

# ─────────────────────────────────────────────────────────────────────────────
# 1. JSON LOADER
# ─────────────────────────────────────────────────────────────────────────────

def load_automaton_from_json(path):
    with open(path, "r") as f:
        data = json.load(f)

    automaton = {
        "type": data["type"],
        "states": set(data["states"]),
        "alphabet": set(data["alphabet"]),
        "start": data["start"],
        "final": set(data["final"]),
        "transitions": {}
    }

    # Parse transitions: "state,symbol" : "dest" OR ["dest1", "dest2"]
    for key, value in data["transitions"].items():
        state, symbol = key.split(",")

        if automaton["type"] == "DFA":
            automaton["transitions"][(state, symbol)] = value
        elif automaton["type"] == "NFA":
            automaton["transitions"][(state, symbol)] = set(value)

    return automaton

# ─────────────────────────────────────────────────────────────────────────────
# 2. REGEX TO NFA (THOMPSON'S CONSTRUCTION & AST PARSER)
# ─────────────────────────────────────────────────────────────────────────────

class NFA:
    def __init__(self, start, accept, transitions):
        self.start = start
        self.accept = accept
        self.transitions = transitions  # (state, symbol) -> set(states)

class StateCounter:
    def __init__(self):
        self.count = 0
    def new(self):
        s = f"q{self.count}"
        self.count += 1
        return s

class Thompson:
    def __init__(self):
        self.sc = StateCounter()

    def symbol(self, c):
        s = self.sc.new()
        f = self.sc.new()
        trans = {(s, c): {f}}
        return NFA(s, f, trans)

    def concat(self, nfa1, nfa2):
        trans = {**nfa1.transitions, **nfa2.transitions}
        trans.setdefault((nfa1.accept, 'ε'), set()).add(nfa2.start)
        return NFA(nfa1.start, nfa2.accept, trans)

    def union(self, nfa1, nfa2):
        s = self.sc.new()
        f = self.sc.new()
        trans = {}
        trans[(s, 'ε')] = {nfa1.start, nfa2.start}
        trans[(nfa1.accept, 'ε')] = {f}
        trans[(nfa2.accept, 'ε')] = {f}
        trans.update(nfa1.transitions)
        trans.update(nfa2.transitions)
        return NFA(s, f, trans)

    def star(self, nfa):
        s = self.sc.new()
        f = self.sc.new()
        trans = {}
        trans[(s, 'ε')] = {nfa.start, f}
        trans[(nfa.accept, 'ε')] = {nfa.start, f}
        trans.update(nfa.transitions)
        return NFA(s, f, trans)

# --- AST Nodes ---
class Node: pass
class Symbol(Node):
    def __init__(self, value): self.value = value
class Union(Node):
    def __init__(self, left, right): self.left, self.right = left, right
class Concat(Node):
    def __init__(self, left, right): self.left, self.right = left, right
class Star(Node):
    def __init__(self, node): self.node = node

# --- Recursive Descent Parser ---
class RegexParser:
    def __init__(self, s):
        self.s = s
        self.i = 0

    def parse(self):
        if not self.s: return Symbol('ε')
        node = self.expr()
        if self.peek() is not None:
            raise ValueError(f"Unparsed trailing characters: {self.s[self.i:]}")
        return node

    def expr(self):
        node = self.term()
        while self.peek() == '|':
            self.consume('|')
            node = Union(node, self.term())
        return node

    def term(self):
        nodes = [self.factor()]
        while self.peek() is not None and self.peek() not in '|)':
            nodes.append(self.factor())
        
        node = nodes[0]
        for n in nodes[1:]:
            node = Concat(node, n)
        return node

    def factor(self):
        node = self.base()
        while self.peek() in ['*', '+', '?']:
            op = self.consume()
            if op == '*':
                node = Star(node)
            elif op == '+':
                node = Concat(node, Star(node))
            elif op == '?':
                node = Union(node, Symbol('ε'))
        return node

    def base(self):
        if self.peek() == '(':
            self.consume('(')
            node = self.expr()
            self.consume(')')
            return node
        elif self.peek() == '[':
            self.consume('[')
            chars = []
            while self.peek() != ']':
                chars.append(self.consume())
            self.consume(']')
            if not chars: return Symbol('ε')
            node = Symbol(chars[0])
            for ch in chars[1:]:
                node = Union(node, Symbol(ch))
            return node
        else:
            return Symbol(self.consume())

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else None

    def consume(self, expected=None):
        if expected and self.peek() != expected:
            raise ValueError(f"Expected {expected} but got {self.peek()}")
        c = self.s[self.i]
        self.i += 1
        return c

def ast_to_nfa(node, th):
    if isinstance(node, Symbol):
        return th.symbol(node.value)
    elif isinstance(node, Concat):
        return th.concat(ast_to_nfa(node.left, th), ast_to_nfa(node.right, th))
    elif isinstance(node, Union):
        return th.union(ast_to_nfa(node.left, th), ast_to_nfa(node.right, th))
    elif isinstance(node, Star):
        return th.star(ast_to_nfa(node.node, th))

def regex_to_nfa(regex):
    parser = RegexParser(regex)
    ast = parser.parse()
    th = Thompson()
    return ast_to_nfa(ast, th)

def nfa_to_dict(nfa):
    states = set()
    alphabet = set()
    transitions = {}
    for (state, symbol), dest in nfa.transitions.items():
        states.add(state)
        states |= dest
        if symbol != 'ε':
            alphabet.add(symbol)
        transitions[(state, symbol)] = dest
    states.add(nfa.start)
    states.add(nfa.accept)
    return {
        "type": "NFA",
        "states": states,
        "alphabet": alphabet,
        "start": nfa.start,
        "final": {nfa.accept},
        "transitions": transitions
    }

def build_from_regex(regex):
    nfa = regex_to_nfa(regex)
    return nfa_to_dict(nfa)


# ─────────────────────────────────────────────────────────────────────────────
# 3. NFA TO DFA (SUBSET CONSTRUCTION)
# ─────────────────────────────────────────────────────────────────────────────

def epsilon_closure(states, transitions):
    closure = set(states)
    stack = list(states)
    while stack:
        s = stack.pop()
        if (s, 'ε') in transitions:
            for eps_dest in transitions[(s, 'ε')]:
                if eps_dest not in closure:
                    closure.add(eps_dest)
                    stack.append(eps_dest)
    return closure

def nfa_to_dfa(nfa):
    start = frozenset(epsilon_closure({nfa["start"]}, nfa["transitions"]))
    queue = deque([start])
    visited = {start}
    
    dfa_states = set()
    dfa_transitions = {}
    dfa_final = set()
    
    state_names = {}
    def get_name(fs):
        if fs not in state_names:
            state_names[fs] = "Q" + str(len(state_names))
        return state_names[fs]
    
    while queue:
        current = queue.popleft()
        current_name = get_name(current)
        dfa_states.add(current_name)
        
        if any(s in nfa["final"] for s in current):
            dfa_final.add(current_name)
            
        for symbol in nfa["alphabet"]:
            next_state = set()
            for state in current:
                if (state, symbol) in nfa["transitions"]:
                    next_state |= nfa["transitions"][(state, symbol)]
            
            next_state = frozenset(epsilon_closure(next_state, nfa["transitions"]))
            if next_state:
                if next_state not in visited:
                    visited.add(next_state)
                    queue.append(next_state)
                dfa_transitions[(current_name, symbol)] = get_name(next_state)
                
    return {
        "type": "DFA",
        "states": dfa_states,
        "alphabet": nfa["alphabet"],
        "start": get_name(start),
        "final": dfa_final,
        "transitions": dfa_transitions
    }


# ─────────────────────────────────────────────────────────────────────────────
# 4. DFA MINIMIZATION (HOPCROFT)
# ─────────────────────────────────────────────────────────────────────────────

def minimize_dfa(dfa):
    states = dfa["states"]
    alphabet = dfa["alphabet"]
    start = dfa["start"]
    final = dfa["final"]
    trans = dfa["transitions"]

    P = [set(final), set(states - final)]
    P = [s for s in P if s]
    W = [set(final), set(states - final)]
    W = [s for s in W if s]

    while W:
        A = W.pop()
        for c in alphabet:
            X = set()
            for (s, sym), nxt in trans.items():
                if sym == c and nxt in A:
                    X.add(s)
            
            new_P = []
            for Y in P:
                inter = Y & X
                diff = Y - X
                if inter and diff:
                    new_P.append(inter)
                    new_P.append(diff)
                    if Y in W:
                        W.remove(Y)
                        W.append(inter)
                        W.append(diff)
                    else:
                        W.append(inter if len(inter) <= len(diff) else diff)
                else:
                    new_P.append(Y)
            P = new_P

    new_states = []
    mapping = {}
    for group in P:
        name = "_".join(sorted(group))
        new_states.append(name)
        for s in group:
            mapping[s] = name

    new_trans = {}
    for (s, sym), nxt in trans.items():
        new_trans[(mapping[s], sym)] = mapping[nxt]

    new_final = {mapping[s] for s in final}
    new_start = mapping[start]

    return {
        "type": "DFA",
        "states": set(new_states),
        "alphabet": alphabet,
        "start": new_start,
        "final": new_final,
        "transitions": new_trans
    }


# ─────────────────────────────────────────────────────────────────────────────
# 5. GRAPHVIZ VISUALIZATION
# ─────────────────────────────────────────────────────────────────────────────

def to_graphviz(automaton, filename="automaton"):
    if Digraph is None:
        print("  [Error] Graphviz not installed. Run: pip install graphviz")
        return
        
    dot = Digraph()
    dot.attr(rankdir='LR')

    dot.node("start", shape="none")
    dot.edge("start", automaton["start"])

    for f in automaton["final"]:
        dot.node(f, shape="doublecircle")

    for s in automaton["states"]:
        if s not in automaton["final"] and s != "start":
            dot.node(s, shape="circle")

    for (state, symbol), dest in automaton["transitions"].items():
        if isinstance(dest, set):
            for d in dest:
                dot.edge(state, d, label=symbol)
        else:
            dot.edge(state, dest, label=symbol)

    try:
        dot.render(filename, format="png", cleanup=True)
        print(f"  [Success] Graph saved as {filename}.png")
    except Exception as e:
        print(f"  [Error] Could not render Graphviz: {e}")

# ─────────────────────────────────────────────────────────────────────────────
# 6. FORMAL PROOF CHECKER (AUTOMATA EQUIVALENCE)
# ─────────────────────────────────────────────────────────────────────────────

def are_equivalent(dfa1, dfa2):
    """Checks if DFA1 and DFA2 accept exactly the same language (symmetric difference is empty)"""
    start = (dfa1["start"], dfa2["start"])
    queue = deque([start])
    visited = set([start])

    while queue:
        s1, s2 = queue.popleft()

        # If one accepts and the other rejects, they are not equivalent
        if (s1 in dfa1["final"]) != (s2 in dfa2["final"]):
            return False

        # Assuming both use the same alphabet for cross-comparison
        alphabet = dfa1["alphabet"].union(dfa2["alphabet"])
        for sym in alphabet:
            n1 = dfa1["transitions"].get((s1, sym))
            n2 = dfa2["transitions"].get((s2, sym))

            # If a transition is missing, assume it goes to a dead state (None mapping)
            # Simplistic equivalence checking assumes complete DFAs.
            state = (n1, n2)
            if state not in visited:
                visited.add(state)
                queue.append(state)

    return True

# ─────────────────────────────────────────────────────────────────────────────
# 6. PUSHDOWN AUTOMATA (PDA)
# ─────────────────────────────────────────────────────────────────────────────

class PDA:
    def __init__(self):
        self.stack = []
    
    def simulate_balanced_parens(self, input_string):
        """Simplistic generalized PDA simulator example for matching parens"""
        self.stack = []
        for c in input_string:
            if c == '(':
                self.stack.append('X')
            elif c == ')':
                if not self.stack:
                    return False
                self.stack.pop()
        return len(self.stack) == 0

# ─────────────────────────────────────────────────────────────────────────────
# 7. TURING MACHINE (TM)
# ─────────────────────────────────────────────────────────────────────────────

class TuringMachine:
    def __init__(self, tape, head=0):
        self.tape = list(tape)
        if not self.tape:
            self.tape = ['_']
        self.head = head

    def get_tape_str(self):
        return "".join(self.tape)

    def write_symbol(self, write_sym):
        self.tape[self.head] = write_sym

    def move_head(self, direction):
        if direction == "R":
            self.head += 1
            if self.head >= len(self.tape):
                self.tape.append('_')
        elif direction == "L":
            if self.head == 0:
                self.tape.insert(0, '_')
            else:
                self.head -= 1

    def step(self, write_sym, move):
        self.write_symbol(write_sym)
        self.move_head(move)

    def simulate_unary_increment(self):
        """Hardcoded simple 111 -> 1111 TM rule set"""
        state = 'q0'
        # State machine transition mapping: (state, tape_sym) -> (new_state, write_sym, move_dir)
        transitions = {
            ('q0', '1'): ('q0', '1', 'R'),
            ('q0', '_'): ('qf', '1', 'S'),
        }
        
        while state != 'qf':
            sym = self.tape[self.head]
            if (state, sym) in transitions:
                new_state, write_tgt, direct = transitions[(state, sym)]
                self.step(write_tgt, direct)
                state = new_state
            else:
                break
        return self.get_tape_str()
