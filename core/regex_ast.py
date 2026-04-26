# core/regex_ast.py

# ── AST Nodes ───────────────────────────────────────────────────────────────
class Node: pass
class Char(Node):
    def __init__(self, v): self.v = v
class Union(Node):
    def __init__(self, l, r): self.l, self.r = l, r
class Concat(Node):
    def __init__(self, l, r): self.l, self.r = l, r
class Star(Node):
    def __init__(self, n): self.n = n

# ── Parser (Recursive Descent) ───────────────────────────────────────────────
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def eat(self):
        t = self.peek()
        self.pos += 1
        return t

    def expr(self):
        """Processes Union (|) - Lowest Precedence"""
        node = self.term()
        while self.peek() == "|":
            self.eat()
            node = Union(node, self.term())
        return node

    def term(self):
        """Processes Concatenation - Middle Precedence"""
        node = self.factor()
        # Peek for char or '(' indicating implicit concatenation
        while self.peek() and self.peek() not in "|)":
            node = Concat(node, self.factor())
        return node

    def factor(self):
        """Processes Kleene Star (*) - Highest Precedence"""
        node = self.base()
        while self.peek() == "*":
            self.eat()
            node = Star(node)
        return node

    def base(self):
        """Processes Parentheses and Literal Characters"""
        token = self.peek()
        if token == "(":
            self.eat()
            node = self.expr()
            if self.peek() == ")":
                self.eat()
            return node
        return Char(self.eat())

def parse_regex(regex_str):
    """Entry point for the AST Parser."""
    # Pre-process: insert dots if we wanted explicit concat, but we handle implicitly
    tokens = list(regex_str.replace(" ", ""))
    return Parser(tokens).expr()

def print_ast(node, depth=0):
    """Helper to visualize the AST in text format."""
    indent = "  " * depth
    if isinstance(node, Char): return f"{indent}Char({node.v})\n"
    if isinstance(node, Star): return f"{indent}Star:\n{print_ast(node.n, depth+1)}"
    if isinstance(node, Union): return f"{indent}Union:\n{print_ast(node.l, depth+1)}{print_ast(node.r, depth+1)}"
    if isinstance(node, Concat): return f"{indent}Concat:\n{print_ast(node.l, depth+1)}{print_ast(node.r, depth+1)}"
    return ""

class RegexDebugger:
    """Mock debugger to maintain compatibility with existing app.py code."""
    def __init__(self, regex):
        self.regex = regex
        self.breakpoints = set()
    def set_break(self, b): self.breakpoints.add(b)
    def run(self):
        res = {}
        if "token" in self.breakpoints: res["token"] = list(self.regex)
        if "ast" in self.breakpoints: res["ast"] = parse_regex(self.regex)
        return res
