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