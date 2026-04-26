# core/turing_machine.py

class TuringMachine:
    def __init__(self, initial_tape="", blank="_"):
        self.tape = list(initial_tape) if initial_tape else [blank]
        self.head = 0
        self.blank = blank
        self.state = "q_start"

    def step(self, transition_map):
        """
        Processes one step of a Universal TM.
        transition_map: {(state, char): (next_state, write_char, direction)}
        direction: 'L' or 'R'
        """
        curr_char = self.tape[self.head]
        key = (self.state, curr_char)
        
        if key in transition_map:
            next_state, write_char, direction = transition_map[key]
            self.tape[self.head] = write_char
            self.state = next_state
            
            if direction == 'R':
                self.head += 1
                if self.head == len(self.tape):
                    self.tape.append(self.blank)
            elif direction == 'L':
                if self.head == 0:
                    self.tape.insert(0, self.blank)
                else:
                    self.head -= 1
            return True
        return False

    def simulate_unary_increment(self):
        """Default example: Increments a unary number (111 -> 1111)."""
        # Transitions for unary increment
        # 1. Move to end of string
        # 2. Convert first blank to '1'
        # 3. Halt
        transitions = {
            ("q_start", "1"): ("q_start", "1", 'R'),
            ("q_start", "_"): ("q_halt", "1", 'R')
        }
        while self.state != "q_halt":
            if not self.step(transitions): break
        return "".join(self.tape).replace(self.blank, "")
