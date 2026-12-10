from collections import deque
from typing import FrozenSet, Hashable, Optional, Tuple


class AnalyseMixin:
    """Algorithmes d'analyse : accessibilite, trim, cycles, SCC..."""

    def _edges(self):
        """Renvoie les transitions sous la forme (p, a, q)."""
        raise NotImplementedError

    def bfs(self, start_state: Optional[Hashable] = None) -> Tuple[Hashable, ...]:
        """
        Parcourt l'automate en largeur depuis un etat.

        Parameters
        ----------
        start_state
            Etat de depart. Par defaut, l'etat initial.

        Returns
        -------
        tuple
            Etats visites dans l'ordre du parcours.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        start = self.initial_state if start_state is None else start_state
        if start not in self.states:
            raise ValueError(f"Unknown state: {start!r}")

        successors = {}
        for source, _, target in self._edges():
            successors.setdefault(source, []).append(target)

        visited = {start}
        order = []
        queue = deque([start])
        while queue:
            state = queue.popleft()
            order.append(state)
            for target in successors.get(state, ()):
                if target not in visited:
                    visited.add(target)
                    queue.append(target)
        return tuple(order)

    def dfs_iterative(
        self, start_state: Optional[Hashable] = None
    ) -> Tuple[Hashable, ...]:
        """
        Parcourt l'automate en profondeur avec une pile explicite.

        Parameters
        ----------
        start_state
            Etat de depart. Par defaut, l'etat initial.

        Returns
        -------
        tuple
            Etats visites dans l'ordre du parcours.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        start = self.initial_state if start_state is None else start_state
        if start not in self.states:
            raise ValueError(f"Unknown state: {start!r}")

        successors = {}
        for source, _, target in self._edges():
            successors.setdefault(source, []).append(target)

        visited = set()
        order = []
        stack = [start]
        while stack:
            state = stack.pop()
            if state in visited:
                continue
            visited.add(state)
            order.append(state)
            stack.extend(
                target
                for target in reversed(successors.get(state, ()))
                if target not in visited
            )
        return tuple(order)

    def dfs_recursive(
        self, start_state: Optional[Hashable] = None
    ) -> Tuple[Hashable, ...]:
        """
        Parcourt l'automate en profondeur de maniere recursive.

        Parameters
        ----------
        start_state
            Etat de depart. Par defaut, l'etat initial.

        Returns
        -------
        tuple
            Etats visites dans l'ordre du parcours.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        start = self.initial_state if start_state is None else start_state
        if start not in self.states:
            raise ValueError(f"Unknown state: {start!r}")

        successors = {}
        for source, _, target in self._edges():
            successors.setdefault(source, []).append(target)

        visited = set()
        order = []

        def visit(state):
            visited.add(state)
            order.append(state)
            for target in successors.get(state, ()):
                if target not in visited:
                    visit(target)

        visit(start)
        return tuple(order)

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

    def is_accessible(self, state: Hashable) -> bool:
        """
        Indique si un etat est accessible depuis l'etat initial.

        Returns
        -------
        bool
            True si l'etat est accessible.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return state in self.accessible_states()

    def reachable_states(self, state: Hashable) -> FrozenSet[Hashable]:
        """
        Calcule les etats atteignables depuis un etat donne.

        Parameters
        ----------
        state
            Etat de depart.

        Returns
        -------
        frozenset
            Etats atteignables, etat de depart inclus.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return frozenset(self.bfs(state))

    def predecessors(self, state: Hashable) -> FrozenSet[Hashable]:
        """
        Calcule tous les etats pouvant atteindre l'etat donne.

        Parameters
        ----------
        state : Hashable
            Etat cible.

        Returns
        -------
        frozenset
            Predecesseurs transitifs, y compris ``state`` s'il appartient a un
            cycle.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        if state not in self.states:
            raise ValueError(f"Unknown state: {state!r}")
        predecessors = {}
        for source, _, target in self._edges():
            predecessors.setdefault(target, []).append(source)

        visited = set()
        queue = deque(predecessors.get(state, ()))
        while queue:
            source = queue.popleft()
            if source in visited:
                continue
            visited.add(source)
            queue.extend(predecessors.get(source, ()))
        return frozenset(visited)

    def direct_predecessors(self, state: Hashable) -> FrozenSet[Hashable]:
        """
        Calcule les etats ayant une transition directe vers ``state``.

        Returns
        -------
        frozenset
            Predecesseurs a une transition.

        Complexity
        ----------
        O(|E|)
        """
        if state not in self.states:
            raise ValueError(f"Unknown state: {state!r}")
        return frozenset(
            source for source, _, target in self._edges() if target == state
        )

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

    def is_coaccessible(self, state: Hashable) -> bool:
        """
        Indique si un etat peut atteindre un etat final.

        Returns
        -------
        bool
            True si l'etat est coaccessible.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return state in self.coaccessible_states()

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

    def strongly_connected_components(self):
        """
        Calcule les composantes fortement connexes du graphe de transitions.

        Returns
        -------
        tuple
            Composantes sous forme de frozenset d'etats.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return self._strongly_connected_components(self.states)

    def has_cycle(self) -> bool:
        """
        Indique si le graphe de transitions contient un cycle.

        Returns
        -------
        bool
            True si un cycle est present.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return self._has_cycle_in(self.states)

    def has_cycle_from(self, state: Hashable) -> bool:
        """
        Indique si un cycle est atteignable depuis un etat donne.

        Parameters
        ----------
        state
            Etat de depart.

        Returns
        -------
        bool
            True si le sous-graphe atteignable contient un cycle.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        reachable = self.reachable_states(state)
        return self._has_cycle_in(reachable)

    def _has_cycle_in(self, states):
        """Return whether the induced transition graph contains a cycle."""
        components = self._strongly_connected_components(states)
        self_loops = {
            source
            for source, _, target in self._edges()
            if source == target and source in states
        }
        return any(
            len(component) > 1 or bool(component & self_loops)
            for component in components
        )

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

    def induced_subautomaton(self, states: FrozenSet[Hashable]):
        """
        Retourne le sous-automate induit par les etats fournis.

        L'etat initial doit etre conserve pour obtenir un automate valide.

        Parameters
        ----------
        states
            Etats a conserver.

        Returns
        -------
        ExtendedFA
            Nouvel automate induit.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        selected = frozenset(states)
        if not selected <= self.states:
            raise ValueError("The selected states must belong to the automaton")
        if self.initial_state not in selected:
            raise ValueError("The induced automaton must contain the initial state")
        return self._induced_subautomaton(selected)

    def morphism_to(self, target, state_map):
        """Create a candidate state morphism into another finite automaton."""
        from ..morphisms import AutomatonMorphism

        return AutomatonMorphism(self, target, state_map)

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