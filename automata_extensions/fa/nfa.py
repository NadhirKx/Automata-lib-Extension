from collections.abc import Hashable

from automata.fa.nfa import NFA

from .base import ExtendedFA


class ExtendedNFA(ExtendedFA, NFA):
    """NFA enrichi des algorithmes de ExtendedFA."""

    def _edges(self):
        """Renvoie les transitions (p, a, q), y compris epsilon."""
        for state, transitions in self.transitions.items():
            for symbol, destinations in transitions.items():
                for destination in destinations:
                    yield state, symbol, destination

    def _induced_subautomaton(self, states, drop_transitions=False):
        """Construit le sous-NFA induit sur ``states``."""
        transitions = {
            state: {
                symbol: destinations & states
                for symbol, destinations in self.transitions.get(state, {}).items()
                if destinations & states
            } if not drop_transitions else {}
            for state in states
        }
        return self.__class__(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=self.final_states & states,
        )

    def is_deterministic(self) -> bool:
        """
        Indique si chaque etat a au plus une transition par lettre et sans epsilon.

        Returns
        -------
        bool
            True si les transitions du NFA sont deterministes.

        Complexity
        ----------
        O(|E|)
        """
        return all(
            symbol != "" and len(destinations) <= 1
            for transitions in self.transitions.values()
            for symbol, destinations in transitions.items()
        )

    def epsilon_closure(self, states):
        """
        Calcule la fermeture epsilon d'un etat ou d'un ensemble d'etats.

        Parameters
        ----------
        states
            Un etat ou un ensemble d'etats de depart.

        Returns
        -------
        frozenset
            Etats atteignables avec zero ou plusieurs transitions epsilon.

        Complexity
        ----------
        O(|Q| + |E_epsilon|)
        """
        if isinstance(states, Hashable) and states in self.states:
            initial = {states}
        else:
            initial = set(states)
        if not initial <= self.states:
            raise ValueError("All states must belong to the automaton")

        closure = set(initial)
        stack = list(initial)
        while stack:
            state = stack.pop()
            for target in self.transitions[state].get("", frozenset()):
                if target not in closure:
                    closure.add(target)
                    stack.append(target)
        return frozenset(closure)

    def trace_input(self, input_str):
        """
        Retourne l'ensemble des etats actifs apres chaque symbole du mot.

        Returns
        -------
        tuple
            Fermeture initiale puis ensemble actif apres chaque lettre.

        Complexity
        ----------
        O(|w| * |E|)
        """
        current = self.epsilon_closure({self.initial_state})
        trace = [current]
        for symbol in input_str:
            if symbol not in self.input_symbols:
                raise ValueError(f"Unknown input symbol: {symbol!r}")
            destinations = {
                target
                for state in current
                for target in self.transitions[state].get(symbol, frozenset())
            }
            current = self.epsilon_closure(destinations)
            trace.append(current)
        return tuple(trace)

    def determinize(self):
        """
        Construit le DFA des sous-ensembles, sans minimisation automatique.

        Returns
        -------
        ExtendedDFA
            DFA equivalent au NFA.

        Complexity
        ----------
        O(2^|Q| * |Sigma|)
        """
        from .dfa import ExtendedDFA

        return ExtendedDFA.from_nfa(self, minify=False)

    def to_dfa(self):
        """Alias explicite de ``determinize``."""
        return self.determinize()

    def concatenate(self, other):
        """Retourne la concatenation de deux langages reconnus par des NFA."""
        return super().concatenate(other)

    def concat(self, other):
        """Alias de ``concatenate``."""
        return self.concatenate(other)

    def union(self, other):
        """Retourne l'union des langages reconnus par deux NFA."""
        return super().union(other)

    def intersection(self, other):
        """Retourne l'intersection des langages reconnus par deux NFA."""
        return super().intersection(other)

    def difference(self, other):
        """Retourne la difference de deux langages NFA sur un alphabet commun."""
        left = self.determinize()
        right = other.determinize()
        return left.difference(right).to_nfa()

    def kleene_star(self):
        """Retourne l'automate reconnaissant zero ou plusieurs repetitions."""
        return super().kleene_star()

    def star(self):
        """Alias de ``kleene_star``."""
        return self.kleene_star()

    def left_quotient(self, prefix):
        """
        Calcule le quotient gauche par un mot ou par un langage NFA.

        Pour une chaine, renvoie {v | prefix.v appartient a L}. Si ``prefix``
        est un NFA, utilise le quotient de langages fourni par automata-lib.
        """
        if not isinstance(prefix, str):
            return super().left_quotient(prefix)
        active = self.epsilon_closure({self.initial_state})
        for symbol in prefix:
            if symbol not in self.input_symbols:
                raise ValueError(f"Unknown input symbol: {symbol!r}")
            active = self.epsilon_closure({
                target
                for state in active
                for target in self.transitions[state].get(symbol, frozenset())
            })

        initial = object()
        transitions = {
            state: {
                symbol: set(destinations)
                for symbol, destinations in state_transitions.items()
            }
            for state, state_transitions in self.transitions.items()
        }
        transitions[initial] = {"": set(active)}
        return self.__class__(
            states=set(self.states) | {initial},
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=initial,
            final_states=self.final_states,
        )

    def right_quotient(self, suffix):
        """
        Calcule le quotient droit par un mot ou par un langage NFA.

        Pour une chaine, renvoie {u | u.suffix appartient a L}. Si ``suffix``
        est un NFA, utilise le quotient de langages fourni par automata-lib.
        """
        if not isinstance(suffix, str):
            return super().right_quotient(suffix)
        final_states = set()
        for start in self.states:
            active = self.epsilon_closure({start})
            for symbol in suffix:
                if symbol not in self.input_symbols:
                    raise ValueError(f"Unknown input symbol: {symbol!r}")
                active = self.epsilon_closure({
                    target
                    for state in active
                    for target in self.transitions[state].get(symbol, frozenset())
                })
            if active & self.final_states:
                final_states.add(start)
        return self.__class__(
            states=self.states,
            input_symbols=self.input_symbols,
            transitions=self.transitions,
            initial_state=self.initial_state,
            final_states=final_states,
        )

    def remove_epsilon(self):
        """
        Retourne un NFA equivalent sans transitions epsilon.

        Returns
        -------
        ExtendedNFA
            Copie sans transitions epsilon.

        Complexity
        ----------
        O(|Q| * (|Q| + |E|))
        """
        closures = {
            state: self.epsilon_closure({state}) for state in self.states
        }
        transitions = {state: {} for state in self.states}
        for state in self.states:
            for symbol in self.input_symbols:
                destinations = {
                    target
                    for closure_state in closures[state]
                    for target in self.transitions[closure_state].get(
                        symbol, frozenset()
                    )
                }
                expanded = {
                    target
                    for destination in destinations
                    for target in closures[destination]
                }
                if expanded:
                    transitions[state][symbol] = expanded

        final_states = {
            state
            for state in self.states
            if closures[state] & self.final_states
        }
        return self.__class__(
            states=self.states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=final_states,
        )

    def is_universal(self) -> bool:
        """
        Indique si le NFA reconnait tous les mots sur son alphabet.

        Returns
        -------
        bool
            True si le langage est universel.

        Complexity
        ----------
        O(2^|Q| * |Sigma|)
        """
        return self.determinize().complement().is_empty()