"""State maps that preserve finite-automaton structure."""


class AutomatonMorphism:
    """A transition- and acceptance-preserving map between automata."""

    def __init__(self, source, target, state_map):
        """Store a proposed state map for later validation."""
        self.source = source
        self.target = target
        self.state_map = dict(state_map)

    def is_valid(self) -> bool:
        """Return whether the mapping preserves initial, final, and transitions."""
        if self.source.input_symbols != self.target.input_symbols:
            return False
        if set(self.state_map) != set(self.source.states):
            return False
        if not set(self.state_map.values()) <= self.target.states:
            return False
        if self.state_map[self.source.initial_state] != self.target.initial_state:
            return False

        source_finals = self.source.final_states
        target_finals = self.target.final_states
        for state, image in self.state_map.items():
            if (state in source_finals) != (image in target_finals):
                return False

        target_edges = set(self.target._edges())
        return all(
            (self.state_map[source], symbol, self.state_map[target])
            in target_edges
            for source, symbol, target in self.source._edges()
        )

    def apply(self, state):
        """Map one source state to its image."""
        try:
            return self.state_map[state]
        except KeyError as error:
            raise ValueError(f"Unknown source state: {state!r}") from error
