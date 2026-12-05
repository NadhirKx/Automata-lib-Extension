from automata.fa.dfa import DFA

from .base import ExtendedFA


class ExtendedDFA(ExtendedFA, DFA):
    """DFA enrichi des algorithmes de ExtendedFA."""

    def _edges(self):
        """Renvoie les transitions (p, a, q) du DFA."""
        for p, trans in self.transitions.items():
            for a, q in trans.items():
                yield (p, a, q)

    def _induced_subautomaton(self, states, drop_transitions=False):
        """Construit le sous-DFA induit sur ``states``."""
        transitions = {
            state: {
                symbol: target
                for symbol, target in self.transitions.get(state, {}).items()
                if target in states
            } if not drop_transitions else {}
            for state in states
        }
        return self.__class__(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=self.final_states & states,
            allow_partial=self.allow_partial,
        )

    def is_complete(self) -> bool:
        """
        Indique si chaque etat possede une transition pour chaque symbole.

        Returns
        -------
        bool
            True si le DFA est complet.

        Complexity
        ----------
        O(|Q| * |Sigma|)
        """
        return all(
            symbol in self.transitions[state]
            for state in self.states
            for symbol in self.input_symbols
        )

    def complete(self):
        """
        Retourne un DFA complet, sans modifier l'automate courant.

        Returns
        -------
        ExtendedDFA
            Copie complete de l'automate.

        Complexity
        ----------
        O(|Q| * |Sigma|)
        """
        return self.to_complete()