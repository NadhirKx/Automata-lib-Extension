"""Small immutable regular-expression AST with Brzozowski derivatives."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import FrozenSet, Optional, Tuple


@dataclass(frozen=True)
class _Node:
    kind: str
    value: str = ""
    children: Tuple["_Node", ...] = ()


_EMPTY = _Node("empty")
_EPSILON = _Node("epsilon")


def _union(*nodes: _Node) -> _Node:
    flattened = []
    for node in nodes:
        if node == _EMPTY:
            continue
        flattened.extend(node.children if node.kind == "union" else (node,))
    unique = tuple(sorted(set(flattened), key=repr))
    if not unique:
        return _EMPTY
    if len(unique) == 1:
        return unique[0]
    return _Node("union", children=unique)


def _concat(*nodes: _Node) -> _Node:
    flattened = []
    for node in nodes:
        if node == _EMPTY:
            return _EMPTY
        flattened.extend(node.children if node.kind == "concat" else (node,))
    flattened = [node for node in flattened if node != _EPSILON]
    if not flattened:
        return _EPSILON
    if len(flattened) == 1:
        return flattened[0]
    return _Node("concat", children=tuple(flattened))


def _star(node: _Node) -> _Node:
    if node in (_EMPTY, _EPSILON):
        return _EPSILON
    if node.kind == "star":
        return node
    return _Node("star", children=(node,))


class _Parser:
    def __init__(self, expression: str):
        """Initialize a parser at the start of an expression."""
        self.expression = expression
        self.position = 0

    def parse(self) -> _Node:
        """Parse the complete input into a regular-expression node."""
        if not self.expression:
            return _EPSILON
        result = self._union()
        if self.position != len(self.expression):
            raise ValueError(
                f"Unexpected character at position {self.position}: "
                f"{self.expression[self.position]!r}"
            )
        return result

    def _union(self) -> _Node:
        """Parse one or more concatenations joined by union operators."""
        alternatives = [self._concatenation()]
        while self._peek() == "|":
            self.position += 1
            if self._peek() in (None, ")", "|"):
                raise ValueError("A union operator must have operands")
            alternatives.append(self._concatenation())
        return _union(*alternatives)

    def _concatenation(self) -> _Node:
        """Parse the implicit concatenation of postfix expressions."""
        parts = []
        while self._peek() not in (None, ")", "|"):
            parts.append(self._postfix())
        if not parts:
            raise ValueError("Empty subexpressions are not supported")
        return _concat(*parts)

    def _postfix(self) -> _Node:
        """Parse an atom followed by zero or more postfix operators."""
        node = self._atom()
        while self._peek() in ("*", "+", "?"):
            operator = self.expression[self.position]
            self.position += 1
            if operator == "*":
                node = _star(node)
            elif operator == "+":
                node = _concat(node, _star(node))
            else:
                node = _union(_EPSILON, node)
        return node

    def _atom(self) -> _Node:
        """Parse a parenthesized expression, constant, or symbol."""
        character = self._peek()
        if character is None:
            raise ValueError("Expected a regular-expression symbol")
        if character == "(":
            self.position += 1
            node = self._union()
            if self._peek() != ")":
                raise ValueError("Unclosed parenthesis")
            self.position += 1
            return node
        if character in (")", "|", "*", "+", "?"):
            raise ValueError(
                f"Unexpected operator at position {self.position}: {character!r}"
            )
        escaped = False
        if character == "\\":
            escaped = True
            self.position += 1
            if self.position == len(self.expression):
                raise ValueError("A trailing backslash must escape a symbol")
            character = self.expression[self.position]
        self.position += 1
        if not escaped and character == "∅":
            return _EMPTY
        if not escaped and character == "ε":
            return _EPSILON
        return _Node("symbol", value=character)

    def _peek(self) -> Optional[str]:
        """Return the current character, or ``None`` at end of input."""
        if self.position == len(self.expression):
            return None
        return self.expression[self.position]


def _symbols(node: _Node) -> FrozenSet[str]:
    if node.kind == "symbol":
        return frozenset({node.value})
    return frozenset(
        symbol
        for child in node.children
        for symbol in _symbols(child)
    )


def _nullable(node: _Node) -> bool:
    if node.kind == "epsilon" or node.kind == "star":
        return True
    if node.kind == "union":
        return any(_nullable(child) for child in node.children)
    if node.kind == "concat":
        return all(_nullable(child) for child in node.children)
    return False


def _derivative(node: _Node, symbol: str) -> _Node:
    if node.kind in ("empty", "epsilon"):
        return _EMPTY
    if node.kind == "symbol":
        return _EPSILON if node.value == symbol else _EMPTY
    if node.kind == "union":
        return _union(*(_derivative(child, symbol) for child in node.children))
    if node.kind == "star":
        child = node.children[0]
        return _concat(_derivative(child, symbol), _star(child))
    if node.kind == "concat":
        terms = []
        for index, child in enumerate(node.children):
            terms.append(
                _concat(
                    _derivative(child, symbol),
                    *node.children[index + 1:],
                )
            )
            if not _nullable(child):
                break
        return _union(*terms)
    raise ValueError(f"Unsupported regular-expression node: {node.kind}")


def _format(node: _Node, parent_precedence: int = 0) -> str:
    precedence = {
        "union": 1,
        "concat": 2,
        "star": 3,
        "symbol": 4,
        "epsilon": 4,
        "empty": 4,
    }[node.kind]
    if node.kind == "empty":
        result = "∅"
    elif node.kind == "epsilon":
        result = "ε"
    elif node.kind == "symbol":
        result = (
            "\\" + node.value
            if node.value in {"|", "*", "+", "?", "(", ")", "\\", "∅", "ε"}
            else node.value
        )
    elif node.kind == "union":
        result = "|".join(_format(child, precedence) for child in node.children)
    elif node.kind == "concat":
        result = "".join(_format(child, precedence) for child in node.children)
    else:
        result = _format(node.children[0], precedence) + "*"
    if precedence < parent_precedence:
        return f"({result})"
    return result


class RegexExpression:
    """Immutable regular expression supporting union, concatenation and star."""

    def __init__(self, expression: str = ""):
        """Parse and store an immutable regular expression."""
        if not isinstance(expression, str):
            raise TypeError("expression must be a string")
        self._root = _Parser(expression).parse()

    @classmethod
    def _from_node(cls, node: _Node) -> "RegexExpression":
        """Create an expression directly from an existing AST node."""
        result = cls.__new__(cls)
        result._root = node
        return result

    @property
    def input_symbols(self) -> FrozenSet[str]:
        """Return the alphabet used by this expression."""
        return _symbols(self._root)

    def nullable(self) -> bool:
        """Return whether the expression accepts the empty word."""
        return _nullable(self._root)

    def derivative(self, symbol: str) -> "RegexExpression":
        """Return the Brzozowski derivative with respect to one symbol."""
        if len(symbol) != 1:
            raise ValueError("A derivative symbol must contain exactly one character")
        return self._from_node(_derivative(self._root, symbol))

    def simplify(self) -> "RegexExpression":
        """Return a simplified expression using basic algebraic identities."""
        return self._from_node(self._root)

    def union(self, other: "RegexExpression") -> "RegexExpression":
        """Return the union of two expressions."""
        self._validate_other(other)
        return self._from_node(_union(self._root, other._root))

    def concatenate(self, other: "RegexExpression") -> "RegexExpression":
        """Return the concatenation of two expressions."""
        self._validate_other(other)
        return self._from_node(_concat(self._root, other._root))

    def star(self) -> "RegexExpression":
        """Return the Kleene closure of the expression."""
        return self._from_node(_star(self._root))

    def to_nfa(self):
        """Construct an equivalent ExtendedNFA using Thompson constructions."""
        from ..fa import ExtendedNFA

        return self._build_nfa(self._root, ExtendedNFA)

    def _build_nfa(self, node: _Node, nfa_class):
        """Build the Thompson NFA corresponding to one AST subtree."""
        if node.kind == "empty":
            return nfa_class(
                states={"q"},
                input_symbols=self.input_symbols,
                transitions={"q": {}},
                initial_state="q",
                final_states=set(),
            )
        if node.kind == "epsilon":
            return nfa_class(
                states={"q"},
                input_symbols=self.input_symbols,
                transitions={"q": {}},
                initial_state="q",
                final_states={"q"},
            )
        if node.kind == "symbol":
            return nfa_class(
                states={"start", "end"},
                input_symbols=self.input_symbols,
                transitions={"start": {node.value: {"end"}}, "end": {}},
                initial_state="start",
                final_states={"end"},
            )
        if node.kind == "union":
            result = self._build_nfa(node.children[0], nfa_class)
            for child in node.children[1:]:
                result = result.union(self._build_nfa(child, nfa_class))
            return result
        if node.kind == "concat":
            result = self._build_nfa(node.children[0], nfa_class)
            for child in node.children[1:]:
                result = result.concatenate(self._build_nfa(child, nfa_class))
            return result
        return self._build_nfa(node.children[0], nfa_class).kleene_star()

    def to_dfa(self):
        """Construct a deterministic automaton equivalent to this expression."""
        from ..fa import ExtendedDFA

        return ExtendedDFA.from_nfa(self.to_nfa())

    def derivative_automaton(self):
        """Build the DFA whose states are reachable Brzozowski derivatives."""
        from ..fa import ExtendedDFA

        initial = self.simplify()
        states = {initial}
        transitions = {}
        queue = deque([initial])
        alphabet = self.input_symbols
        while queue:
            expression = queue.popleft()
            transitions[expression] = {}
            for symbol in alphabet:
                derivative = expression.derivative(symbol).simplify()
                transitions[expression][symbol] = derivative
                if derivative not in states:
                    states.add(derivative)
                    queue.append(derivative)
        return ExtendedDFA(
            states=states,
            input_symbols=alphabet,
            transitions=transitions,
            initial_state=initial,
            final_states={
                expression for expression in states if expression.nullable()
            },
        )

    def _validate_other(self, other):
        """Require another expression for binary regular operations."""
        if not isinstance(other, RegexExpression):
            raise TypeError("other must be a RegexExpression")

    def __str__(self) -> str:
        """Format the expression using the parser's regular-expression syntax."""
        return _format(self._root)

    def __repr__(self) -> str:
        """Return a constructor-like representation."""
        return f"RegexExpression({str(self)!r})"

    def __hash__(self) -> int:
        """Hash the immutable expression tree."""
        return hash(self._root)

    def __eq__(self, other) -> bool:
        """Compare expressions by their normalized syntax trees."""
        return isinstance(other, RegexExpression) and self._root == other._root

    def __or__(self, other: "RegexExpression") -> "RegexExpression":
        """Return the union of this expression and ``other``."""
        return self.union(other)

    def __add__(self, other: "RegexExpression") -> "RegexExpression":
        """Return the concatenation of this expression and ``other``."""
        return self.concatenate(other)

    def __mul__(self, other: "RegexExpression") -> "RegexExpression":
        """Return the concatenation of this expression and ``other``."""
        return self.concatenate(other)


ExtendedRegex = RegexExpression
