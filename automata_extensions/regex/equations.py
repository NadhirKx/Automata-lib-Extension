"""Solvers for regular-language equations using Arden's lemma."""

from __future__ import annotations

from typing import Hashable, Iterable, Mapping, Tuple

from .regex import (
    RegexExpression,
    _EMPTY,
    _EPSILON,
    _Node,
    _concat,
    _star,
    _union,
)


def arden(coefficient: RegexExpression, remainder: RegexExpression):
    """
    Solve X = coefficient.X union remainder with the least-language solution.

    The result is coefficient-star concatenated with remainder.
    """
    if not isinstance(coefficient, RegexExpression) or not isinstance(
        remainder, RegexExpression
    ):
        raise TypeError("Arden arguments must be RegexExpression instances")
    return RegexExpression._from_node(
        _concat(_star(coefficient._root), remainder._root)
    )


class RegularEquationSystem:
    """Finite system of linear regular-language equations."""

    def __init__(
        self,
        states: Iterable[Hashable],
        coefficients: Mapping[Tuple[Hashable, Hashable], RegexExpression],
        constants: Mapping[Hashable, RegexExpression],
    ):
        """Validate and store the coefficients of a finite equation system."""
        self.states = frozenset(states)
        if not self.states:
            raise ValueError("An equation system needs at least one variable")
        self.coefficients = dict(coefficients)
        self.constants = dict(constants)
        valid_pairs = {
            (source, target)
            for source in self.states
            for target in self.states
        }
        if not self.coefficients.keys() <= valid_pairs:
            raise ValueError("Equation coefficients reference unknown variables")
        if not self.constants.keys() <= self.states:
            raise ValueError("Equation constants reference unknown variables")
        if any(
            not isinstance(value, RegexExpression)
            for value in (*self.coefficients.values(), *self.constants.values())
        ):
            raise TypeError("Equation terms must be RegexExpression instances")

    @classmethod
    def from_dfa(cls, automaton):
        """Create the state-language equations associated with a DFA."""
        coefficients = {}
        constants = {}
        for state in automaton.states:
            constants[state] = (
                RegexExpression._from_node(_EPSILON)
                if state in automaton.final_states
                else RegexExpression._from_node(_EMPTY)
            )
        for source, symbol, target in automaton._edges():
            key = (source, target)
            label = RegexExpression._from_node(_Node("symbol", value=symbol))
            coefficients[key] = coefficients.get(
                key, RegexExpression._from_node(_EMPTY)
            ).union(label)
        return cls(automaton.states, coefficients, constants)

    def solve(self, variable: Hashable):
        """
        Solve for one variable by repeatedly applying Arden elimination.

        Returns
        -------
        RegexExpression
            Expression denoting the language assigned to ``variable``.
        """
        if variable not in self.states:
            raise ValueError(f"Unknown equation variable: {variable!r}")

        remaining = list(self.states)
        coefficients = {
            source: {
                target: self.coefficients.get(
                    (source, target), RegexExpression._from_node(_EMPTY)
                )._root
                for target in self.states
            }
            for source in self.states
        }
        constants = {
            state: self.constants.get(
                state, RegexExpression._from_node(_EMPTY)
            )._root
            for state in self.states
        }

        for eliminated in self.states:
            if eliminated == variable:
                continue
            loop = _star(coefficients[eliminated][eliminated])
            for source in remaining:
                if source == eliminated:
                    continue
                into_eliminated = coefficients[source][eliminated]
                if into_eliminated == _EMPTY:
                    continue
                for target in remaining:
                    if target == eliminated:
                        continue
                    coefficients[source][target] = _union(
                        coefficients[source][target],
                        _concat(
                            into_eliminated,
                            loop,
                            coefficients[eliminated][target],
                        ),
                    )
                constants[source] = _union(
                    constants[source],
                    _concat(into_eliminated, loop, constants[eliminated]),
                )
            for source in remaining:
                coefficients[source].pop(eliminated, None)
            coefficients.pop(eliminated)
            constants.pop(eliminated)
            remaining.remove(eliminated)

        return RegexExpression._from_node(
            _concat(
                _star(coefficients[variable][variable]),
                constants[variable],
            )
        )

    def solve_all(self):
        """Return a solution expression for each variable."""
        return {state: self.solve(state) for state in self.states}
