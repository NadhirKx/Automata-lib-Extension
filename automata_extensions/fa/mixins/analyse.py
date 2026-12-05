from collections import deque
from typing import FrozenSet, Hashable, Tuple


class AnalyseMixin:
    """Algorithmes d'analyse : accessibilite, trim, cycles, SCC..."""

    def _edges(self):
        """Renvoie les transitions sous la forme (p, a, q)."""
        raise NotImplementedError

    def accessible_states(self):
        """
        Calcule les etats accessibles depuis l'etat initial (BFS).

        Returns
        -------
        frozenset
            Etats accessibles.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        succ = {}
        for (p, _, q) in self._edges():
            succ.setdefault(p, []).append(q)
        visited = {self.initial_state}
        file = deque([self.initial_state])
        while file:
            p = file.popleft()
            for q in succ.get(p, []):
                if q not in visited:
                    visited.add(q)
                    file.append(q)
        return frozenset(visited)

    def coaccessible_states(self) -> FrozenSet[Hashable]:
        """
        Calcule les etats depuis lesquels un etat final est atteignable.

        Returns
        -------
        frozenset
            Etats coaccessibles.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        pred = {}
        for p, _, q in self._edges():
            pred.setdefault(q, []).append(p)

        visited = set(self.final_states)
        file = deque(self.final_states)
        while file:
            q = file.popleft()
            for p in pred.get(q, []):
                if p not in visited:
                    visited.add(p)
                    file.append(p)
        return frozenset(visited)

    def useful_states(self) -> FrozenSet[Hashable]:
        """
        Calcule les etats accessibles et coaccessibles.

        Returns
        -------
        frozenset
            Etats utiles.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return self.accessible_states() & self.coaccessible_states()

    def is_empty(self) -> bool:
        """
        Indique si aucun etat final n'est accessible.

        Returns
        -------
        bool
            True si le langage reconnu est vide.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return not self.final_states.intersection(self.accessible_states())

    def is_finite(self) -> bool:
        """
        Indique si le langage reconnu par un DFA ou un NFA est fini.

        Une boucle uniquement composee de transitions epsilon ne rend pas le
        langage infini. Seul un cycle utile contenant une vraie lettre compte.

        Returns
        -------
        bool
            True si le langage reconnu est fini.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        useful = self.useful_states()
        if not useful:
            return True

        components = self._strongly_connected_components(useful)
        component_of = {
            state: component
            for component in components
            for state in component
        }
        for p, symbol, q in self._edges():
            component = component_of.get(p)
            if (
                component is not None
                and component is component_of.get(q)
                and symbol in self.input_symbols
                and (p == q or len(component) > 1)
            ):
                return False
        return True

    def is_trim(self) -> bool:
        """
        Indique si tous les etats sont utiles.

        Returns
        -------
        bool
            True si tous les etats sont accessibles et coaccessibles.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        if self.is_empty():
            return (
                self.states == frozenset({self.initial_state})
                and not self.transitions.get(self.initial_state)
            )
        return self.useful_states() == self.states

    def trim(self):
        """
        Retourne un automate equivalent sans etats inutiles.

        Si le langage est vide, l'etat initial est conserve car automata-lib
        exige qu'un automate possede un etat initial.

        Returns
        -------
        ExtendedFA
            Nouvel automate emonde.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        useful = self.useful_states()
        if not useful:
            return self._induced_subautomaton(
                frozenset({self.initial_state}),
                drop_transitions=True,
            )
        return self._induced_subautomaton(useful)

    def _strongly_connected_components(
        self, states: FrozenSet[Hashable]
    ) -> Tuple[FrozenSet[Hashable], ...]:
        """Calcule les composantes fortement connexes d'un sous-graphe."""
        successors = {state: [] for state in states}
        predecessors = {state: [] for state in states}
        for p, _, q in self._edges():
            if p in states and q in states:
                successors[p].append(q)
                predecessors[q].append(p)

        visited = set()
        order = []
        for start in states:
            if start in visited:
                continue
            stack = [(start, False)]
            while stack:
                state, finished = stack.pop()
                if finished:
                    order.append(state)
                elif state not in visited:
                    visited.add(state)
                    stack.append((state, True))
                    stack.extend(
                        (next_state, False)
                        for next_state in successors[state]
                        if next_state not in visited
                    )

        visited.clear()
        components = []
        for start in reversed(order):
            if start in visited:
                continue
            component = set()
            stack = [start]
            visited.add(start)
            while stack:
                state = stack.pop()
                component.add(state)
                for previous in predecessors[state]:
                    if previous not in visited:
                        visited.add(previous)
                        stack.append(previous)
            components.append(frozenset(component))
        return tuple(components)

    def _induced_subautomaton(self, states: FrozenSet[Hashable]):
        """Construit le sous-automate induit sur ``states``."""
        raise NotImplementedError