# core/pda.py

class PDA:
    def __init__(self):
        self.stack = []

    def simulate_balanced_parens(self, input_string):
        """Simulates a PDA for the language of balanced parentheses L = { ( )^n | n >= 0 }."""
        self.stack = []
        for char in input_string:
            if char == '(':
                self.stack.append('(')
            elif char == ')':
                if not self.stack:
                    return False
                self.stack.pop()
            else:
                # Invalid character for this specific PDA
                return False
        return len(self.stack) == 0

    def get_stack_states(self, input_string):
        """Returns a list of stack states for each step for visualization."""
        states = []
        curr_stack = []
        states.append(list(curr_stack))
        for char in input_string:
            if char == '(':
                curr_stack.append('(')
            elif char == ')':
                if curr_stack: curr_stack.pop()
            states.append(list(curr_stack))
        return states
