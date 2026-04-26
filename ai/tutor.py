# ai/tutor.py

def explain_transition(state, symbol, next_state):
    """Generates a formal natural language explanation for a specific state transition."""
    return (
        f"The automaton is currently in state '{state}'. "
        f"It reads the input symbol '{symbol}'. "
        f"According to the defined transition function δ({state}, {symbol}), the automaton moves to state '{next_state}'. "
        f"This step updates the machine's internal memory as it attempts to recognize the target pattern."
    )

def explain_acceptance(final_states, is_accepted):
    """Explains why the machine accepted or rejected the string."""
    if is_accepted:
        return f"The machine reached a final active state set that intersects with {final_states}, thus the language is ACCEPTED."
    else:
        return "The machine finished execution in a non-accepting state configuraton, thus the string is REJECTED."
