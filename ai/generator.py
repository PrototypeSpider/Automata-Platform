# core/generator.py

def generate_dfa_from_intent(description):
    """
    Translates English language patterns into formal DFA JSON specifications.
    Uses rule-based logic for common academic patterns.
    """
    desc = description.lower()
    
    if "ends with 01" in desc or "ending with 01" in desc:
        return {
            "type": "DFA",
            "states": ["q0", "q1", "q2"],
            "alphabet": ["0", "1"],
            "start": "q0",
            "final": ["q2"],
            "transitions": {
                "q0,0": "q1", "q0,1": "q0",
                "q1,0": "q1", "q1,1": "q2",
                "q2,0": "q1", "q2,1": "q0"
            }
        }
        
    if "even a and b" in desc or "even number of a and b" in desc:
        return {
            "type": "DFA",
            "states": ["q0", "q1", "q2", "q3"],
            "alphabet": ["a", "b"],
            "start": "q0",
            "final": ["q0"],
            "transitions": {
                "q0,a": "q1", "q0,b": "q2",
                "q1,a": "q0", "q1,b": "q3",
                "q2,a": "q3", "q2,b": "q0",
                "q3,a": "q2", "q3,b": "q1"
            }
        }
        
    if "starts with aba" in desc:
        return {
            "type": "DFA",
            "states": ["q0", "q1", "q2", "q3", "dead"],
            "alphabet": ["a", "b"],
            "start": "q0",
            "final": ["q3"],
            "transitions": {
                "q0,a": "q1", "q0,b": "dead",
                "q1,a": "dead", "q1,b": "q2",
                "q2,a": "q3", "q2,b": "dead",
                "q3,a": "q3", "q3,b": "q3",
                "dead,a": "dead", "dead,b": "dead"
            }
        }

    return None

def fallback_ai_parser(intent_str):
    # This remains for flexible regex generation
    prompt = intent_str.lower()
    if "end" in prompt and "with" in prompt:
        suffix = prompt.split("with")[-1].strip()
        return "suffix", f"(a|b|0|1)*{suffix}"
    elif "contain" in prompt:
        sub = prompt.split("contain")[-1].replace("ing", "").strip()
        return "substring", f"(a|b|0|1)*{sub}(a|b|0|1)*"
    return "fallback", "(a|b)*"
