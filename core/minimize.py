def minimize_dfa_trace(dfa):
    """Refines partitions step-by-step (Hopcroft) and returns a trace of partition sets."""
    states = set(dfa["states"])
    final = set(dfa["final"])
    non_final = states - final

    partitions = [final, non_final]
    partitions = [p for p in partitions if p]
    trace = [ [list(p) for p in partitions] ]

    changed = True
    while changed:
        changed = False
        new_partitions = []
        for group in partitions:
            split_map = {}
            for state in group:
                signature = []
                for sym in sorted(list(dfa["alphabet"])):
                    nxt = dfa["transitions"].get((state, sym))
                    # Find which partition index nxt belongs to
                    found_idx = -1
                    for i, g in enumerate(partitions):
                        if nxt in g:
                            found_idx = i
                            break
                    signature.append(found_idx)
                
                signature = tuple(signature)
                if signature not in split_map:
                    split_map[signature] = set()
                split_map[signature].add(state)
            
            if len(split_map) > 1:
                changed = True
            new_partitions.extend(split_map.values())
        
        if not changed: break
        partitions = new_partitions
        trace.append([list(p) for p in partitions])
        
    return trace

def minimize_dfa(dfa):
    # Reuse trace to find final result
    trace = minimize_dfa_trace(dfa)
    final_partitions = trace[-1]
    
    mapping = {}
    new_states = []
    for group in final_partitions:
        name = "_".join(sorted(group))
        new_states.append(name)
        for s in group:
            mapping[s] = name
            
    new_trans = {}
    for (s, sym), nxt in dfa["transitions"].items():
        new_trans[(mapping[s], sym)] = mapping[nxt]
        
    return {
        "type": "DFA",
        "states": set(new_states),
        "alphabet": dfa["alphabet"],
        "start": mapping[dfa["start"]],
        "final": {mapping[s] for s in dfa["final"]},
        "transitions": new_trans
    }
