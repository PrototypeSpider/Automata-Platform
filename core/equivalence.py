# core/equivalence.py
from collections import deque

def build_product_automaton(dfa1, dfa2):
    """
    Constructs the product automaton to verify equivalence.
    Two DFAs are equivalent if no reachable state (s1, s2) in the product automaton has 
    one state as final and the other as non-final.
    """
    start_state = (dfa1["start"], dfa2["start"])
    queue = deque([start_state])
    visited = {start_state}
    
    product_states = set()
    product_transitions = {}
    mismatch_states = [] # Pairs where (s1 in F1) != (s2 in F2)
    
    alphabet = dfa1["alphabet"].union(dfa2["alphabet"])
    
    while queue:
        s1, s2 = queue.popleft()
        product_states.add((s1, s2))
        
        # Check for Final/Non-Final mismatch
        if (s1 in dfa1["final"]) != (s2 in dfa2["final"]):
            mismatch_states.append((s1, s2))
            
        for sym in alphabet:
            n1 = dfa1["transitions"].get((s1, sym))
            n2 = dfa2["transitions"].get((s2, sym))
            
            # If a transition is missing in one but not the other (not strictly DFA), handle as Sink
            if n1 and n2:
                next_state = (n1, n2)
                product_transitions[((s1, s2), sym)] = next_state
                
                if next_state not in visited:
                    visited.add(next_state)
                    queue.append(next_state)
    
    return {
        "start": start_state,
        "states": product_states,
        "transitions": product_transitions,
        "mismatches": mismatch_states,
        "is_equivalent": len(mismatch_states) == 0
    }

def are_equivalent(dfa1, dfa2):
    res = build_product_automaton(dfa1, dfa2)
    return res["is_equivalent"]
