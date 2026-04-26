SYSTEM_PROMPT = """
You are an expert Formal Languages and Automata Theory Assistant.
Convert the following English description into a valid DFA JSON specification.

Rules:
- Must exclusively output JSON.
- JSON must contain strictly: "type" (DFA), "states" (list), "alphabet" (list), "start" (string), "final" (list), "transitions" (dictionary of "state,symbol": "dest").
- It must be deterministic (every state must have a transition for every symbol in the alphabet).
- No markdown formatting or extra explanation.
"""

def get_generation_prompt(description: str) -> str:
    return f"{SYSTEM_PROMPT}\nDescription: {description}"
