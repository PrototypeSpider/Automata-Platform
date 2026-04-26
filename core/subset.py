
from collections import deque

def epsilon_closure(states, transitions):
    closure = set(states)
    stack = list(states)
    while stack:
        s = stack.pop()
        if (s, 'ε') in transitions:
            for eps_dest in transitions[(s, 'ε')]:
                if eps_dest not in closure:
                    closure.add(eps_dest); stack.append(eps_dest)
    return closure

def nfa_to_dfa(nfa):
    start = frozenset(epsilon_closure({nfa["start"]}, nfa["transitions"]))
    queue = deque([start]); visited = {start}
    dfa_states = set(); dfa_transitions = {}; dfa_final = set()
    state_names = {}
    def get_name(fs):
        if fs not in state_names: state_names[fs] = "Q" + str(len(state_names))
        return state_names[fs]
    
    while queue:
        current = queue.popleft()
        current_name = get_name(current)
        dfa_states.add(current_name)
        if any(s in nfa["final"] for s in current): dfa_final.add(current_name)
        for symbol in nfa["alphabet"]:
            next_state = set()
            for state in current:
                if (state, symbol) in nfa["transitions"]:
                    next_state |= nfa["transitions"][(state, symbol)]
            next_state = frozenset(epsilon_closure(next_state, nfa["transitions"]))
            if next_state:
                if next_state not in visited:
                    visited.add(next_state); queue.append(next_state)
                dfa_transitions[(current_name, symbol)] = get_name(next_state)
    return {"type": "DFA", "states": dfa_states, "alphabet": nfa["alphabet"], "start": get_name(start), "final": dfa_final, "transitions": dfa_transitions}
