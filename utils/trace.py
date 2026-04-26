# utils/trace.py

def build_execution_trace(automaton, input_string):
    """Generates a step-by-step trace of state sets for the given input."""
    current = {automaton["start"]}
    # Form of trace: list of (current_states, consumed_symbol_or_None, explanation)
    trace = [(current, None, "Initial Start State")]

    # Handle transitions
    for i, symbol in enumerate(input_string):
        next_states = set()
        for state in current:
            key = (state, symbol)
            if key in automaton["transitions"]:
                dest = automaton["transitions"][key]
                if isinstance(dest, set):
                    next_states |= dest
                else:
                    next_states.add(dest)
        
        current = next_states
        trace.append((current, symbol, f"Read '{symbol}', transitioning to {current}"))

    return trace
