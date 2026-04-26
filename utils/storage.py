# utils/storage.py
import json

def save_automaton_to_file(obj, filepath):
    """Saves automaton object to a JSON file."""
    with open(filepath, "w") as f:
        json.dump(obj, f, indent=4)

def load_automaton_from_file(file_obj):
    """Loads automaton object from a Streamlit-uploaded file object."""
    return json.load(file_obj)
