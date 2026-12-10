"""Right-linear grammars and automaton conversion helpers."""

from dataclasses import dataclass
from typing import Hashable, Mapping, Optional, Tuple


@dataclass(frozen=True)
class RegularProduction:
    """A rule of the form A -> aB, A -> a, A -> B, or A -> epsilon."""

    terminal: Optional[str] = None
    target: Optional[Hashable] = None


@dataclass(frozen=True)
class ParseTree:
    """A node in a regular-grammar derivation tree."""

    label: str
    children: Tuple["ParseTree", ...] = ()
    is_terminal: bool = False

    def yield_word(self) -> str:
        """Return the terminal word represented by this subtree."""
        if self.is_terminal:
            return self.label
        return "".join(child.yield_word() for child in self.children)


class RegularGrammar:
    """A right-linear grammar supporting parsing and automaton conversion."""

    def __init__(
        self,
        nonterminals,
        terminals,
        productions: Mapping[Hashable, object],
        start_symbol: Hashable,
    ):
        """Validate and store a right-linear grammar."""
        self.nonterminals = frozenset(nonterminals)
        self.terminals = frozenset(terminals)
        if start_symbol not in self.nonterminals:
            raise ValueError("The start symbol must be a nonterminal")
        self.start_symbol = start_symbol
        normalized = {}
        for nonterminal in self.nonterminals:
            rules = productions.get(nonterminal, ())
            normalized[nonterminal] = frozenset(
                self._normalize_production(rule) for rule in rules
            )
        for nonterminal, rules in normalized.items():
            for rule in rules:
                if rule.target is not None and rule.target not in self.nonterminals:
                    raise ValueError(
                        f"Unknown target nonterminal: {rule.target!r}"
                    )
                if rule.terminal is not None and rule.terminal not in self.terminals:
                    raise ValueError(f"Unknown terminal: {rule.terminal!r}")
        self.productions = normalized

    @staticmethod
    def _normalize_production(rule):
        """Convert a pair or production into a ``RegularProduction``."""
        if isinstance(rule, RegularProduction):
            return rule
        if isinstance(rule, tuple) and len(rule) == 2:
            return RegularProduction(rule[0], rule[1])
        raise TypeError("Productions must be RegularProduction or pairs")

    def parse(self, word: str) -> Optional[ParseTree]:
        """Return a parse tree for ``word``, or None if the word is rejected."""
        if not isinstance(word, str):
            raise TypeError("word must be a string")

        def parse_from(nonterminal, position, active):
            key = (nonterminal, position)
            if key in active:
                return None
            active = active | {key}
            for rule in self.productions[nonterminal]:
                next_position = position
                children = []
                if rule.terminal is not None:
                    if not word.startswith(rule.terminal, position):
                        continue
                    next_position += len(rule.terminal)
                    children.append(
                        ParseTree(rule.terminal, is_terminal=True)
                    )

                if rule.target is None:
                    if next_position == len(word):
                        return ParseTree(str(nonterminal), tuple(children))
                    continue

                subtree = parse_from(rule.target, next_position, active)
                if subtree is not None:
                    children.append(subtree)
                    return ParseTree(str(nonterminal), tuple(children))
            return None

        return parse_from(self.start_symbol, 0, frozenset())

    def accepts(self, word: str) -> bool:
        """Return whether the grammar generates ``word``."""
        return self.parse(word) is not None

    def leftmost_derivation(self, word: str):
        """Return the sentential forms in a leftmost derivation of ``word``."""
        tree = self.parse(word)
        if tree is None:
            return None
        forms = [str(self.start_symbol)]
        terminals = []
        current = tree
        while not current.is_terminal:
            terminal_children = [
                child for child in current.children if child.is_terminal
            ]
            terminals.extend(child.label for child in terminal_children)
            nonterminal_children = [
                child for child in current.children if not child.is_terminal
            ]
            if nonterminal_children:
                current = nonterminal_children[0]
                forms.append("".join(terminals) + str(current.label))
            else:
                forms.append("".join(terminals))
                break
        return tuple(forms)

    def rightmost_derivation(self, word: str):
        """Return a rightmost derivation (equal to leftmost for this grammar)."""
        return self.leftmost_derivation(word)

    def to_nfa(self):
        """Construct an equivalent ExtendedNFA."""
        from ..nfa import ExtendedNFA

        states = set(self.nonterminals)
        transitions = {state: {} for state in states}
        final_states = set()
        for nonterminal, rules in self.productions.items():
            for rule in rules:
                if rule.terminal is None and rule.target is None:
                    final_states.add(nonterminal)
                    continue
                target = rule.target
                if target is None:
                    target = object()
                    states.add(target)
                    transitions[target] = {}
                    final_states.add(target)
                symbol = rule.terminal or ""
                transitions[nonterminal].setdefault(symbol, set()).add(target)
        return ExtendedNFA(
            states=states,
            input_symbols=self.terminals,
            transitions=transitions,
            initial_state=self.start_symbol,
            final_states=final_states,
        )

    def __repr__(self):
        """Return a concise representation of this grammar."""
        return (
            f"RegularGrammar(start_symbol={self.start_symbol!r}, "
            f"nonterminals={self.nonterminals!r})"
        )


class GrammaireMixin:
    """Conversions entre automates finis et grammaires regulieres."""

    def to_grammar(self) -> RegularGrammar:
        """
        Convertit un DFA ou un NFA en grammaire lineaire a droite.

        Returns
        -------
        RegularGrammar
            Grammaire reguliere equivalente.
        """
        if hasattr(self, "final_state") and not hasattr(self, "final_states"):
            raise TypeError("GNFA transitions are regex-labeled, not grammar rules")

        states = list(self.states)
        names = {
            state: ("S" if state == self.initial_state else f"A{index}")
            for index, state in enumerate(states)
        }
        productions = {names[state]: set() for state in states}
        for source, symbol, target in self._edges():
            productions[names[source]].add(
                RegularProduction(
                    terminal=symbol if symbol in self.input_symbols else None,
                    target=names[target],
                )
            )
        for state in self.final_states:
            productions[names[state]].add(RegularProduction())
        return RegularGrammar(
            nonterminals=set(names.values()),
            terminals=self.input_symbols,
            productions=productions,
            start_symbol=names[self.initial_state],
        )

    def to_regular_grammar(self) -> RegularGrammar:
        """Alias of ``to_grammar``."""
        return self.to_grammar()
