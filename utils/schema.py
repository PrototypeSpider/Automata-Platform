# utils/schema.py
AUTOMATON_SCHEMA = {
    "type": "object",
    "required": ["type", "states", "alphabet", "start", "final", "transitions"],
    "properties": {
        "type": {"type": "string"},
        "states": {"type": "array"},
        "alphabet": {"type": "array"},
        "start": {"type": "string"},
        "final": {"type": "array"},
        "transitions": {"type": "object"}
    }
}

def validate_automaton(data):
    """Basic validation for the automaton JSON structure."""
    required = ["type", "states", "alphabet", "start", "final", "transitions"]
    for key in required:
        if key not in data:
            return False, f"Missing required key: {key}"
    
    # Check if transitions keys are strings in "state,symbol" format
    for key in data["transitions"]:
        if "," not in key:
            return False, f"Transition key '{key}' must be in 'state,symbol' format."
            
    return True, "Valid automaton schema."
