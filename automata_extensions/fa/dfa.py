from collections import deque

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
            allow_partial=True,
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

    def trace_input(self, input_str):
        """
        Retourne les etats traverses pendant la lecture d'un mot.

        Returns
        -------
        tuple
            Etat initial puis etat atteint apres chaque symbole.

        Complexity
        ----------
        O(|w|)
        """
        state = self.initial_state
        trace = [state]
        for symbol in input_str:
            if symbol not in self.input_symbols:
                raise ValueError(f"Unknown input symbol: {symbol!r}")
            try:
                state = self.transitions[state][symbol]
            except KeyError as error:
                raise ValueError(
                    f"No transition from state {state!r} on {symbol!r}"
                ) from error
            trace.append(state)
        return tuple(trace)

    def is_deterministic(self) -> bool:
        """
        Indique si l'automate est un DFA.

        Returns
        -------
        bool
            Toujours True pour une instance de ExtendedDFA.

        Complexity
        ----------
        O(1)
        """
        return True

    def is_universal(self) -> bool:
        """
        Indique si le DFA reconnait tous les mots sur son alphabet.

        Returns
        -------
        bool
            True si le complement a un langage vide.

        Complexity
        ----------
        O(|Q| * |Sigma|)
        """
        return self.complement().is_empty()

    def product(self, other):
        """
        Construit le produit accessible reconnaissant l'intersection.

        Parameters
        ----------
        other
            DFA de meme alphabet.

        Returns
        -------
        ExtendedDFA
            Produit des deux automates.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|)
        """
        return self._product(other, lambda left, right: left and right)

    def _product(self, other, accepting):
        """Build the reachable product using the supplied final-state rule."""
        if self.input_symbols != other.input_symbols:
            raise ValueError("Automata must have the same input alphabet")

        left = self.complete()
        right = other.complete()
        initial = (left.initial_state, right.initial_state)
        states = {initial}
        transitions = {}
        queue = deque([initial])
        while queue:
            pair = queue.popleft()
            transitions[pair] = {}
            for symbol in self.input_symbols:
                target = (
                    left.transitions[pair[0]][symbol],
                    right.transitions[pair[1]][symbol],
                )
                transitions[pair][symbol] = target
                if target not in states:
                    states.add(target)
                    queue.append(target)
        finals = {
            pair for pair in states
            if accepting(
                pair[0] in left.final_states,
                pair[1] in right.final_states,
            )
        }
        return self.__class__(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=initial,
            final_states=finals,
        )

    def intersection(self, other):
        """Retourne l'intersection des langages de deux DFA."""
        return self._product(other, lambda left, right: left and right)

    def union(self, other):
        """Retourne l'union des langages de deux DFA."""
        return self._product(other, lambda left, right: left or right)

    def difference(self, other):
        """Retourne la difference L(self) \\\\ L(other)."""
        return self._product(other, lambda left, right: left and not right)

    def is_subset(self, other) -> bool:
        """
        Teste l'inclusion des langages reconnus.

        Returns
        -------
        bool
            True si L(self) est incluse dans L(other).

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|)
        """
        if self.input_symbols != other.input_symbols:
            raise ValueError("Automata must have the same input alphabet")
        return self.difference(other).is_empty()

    def is_equivalent(self, other) -> bool:
        """
        Teste l'egalite des langages reconnus.

        Returns
        -------
        bool
            True si les deux automates reconnaissent le meme langage.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|)
        """
        if self.input_symbols != other.input_symbols:
            raise ValueError("Automata must have the same input alphabet")
        return self.is_subset(other) and other.is_subset(self)

    def is_isomorphic(self, other) -> bool:
        """
        Teste l'isomorphisme des graphes d'automates en preservant les etiquettes.

        Les deux DFA doivent avoir le meme alphabet et la meme structure de
        transitions, a renommage des etats pres.

        Returns
        -------
        bool
            True si les automates sont isomorphes.

        Complexity
        ----------
        Exponential in the worst case because disconnected components require
        backtracking over possible state mappings.
        """
        if self.input_symbols != other.input_symbols:
            return False
        if len(self.states) != len(other.states):
            return False

        left = self.complete()
        right = other.complete()
        if len(left.states) != len(right.states):
            return False

        def extend(mapping, reverse_mapping):
            queue = deque(mapping)
            processed = set()
            while queue:
                state = queue.popleft()
                if state in processed:
                    continue
                processed.add(state)
                counterpart = mapping[state]
                if (state in left.final_states) != (
                    counterpart in right.final_states
                ):
                    return False
                for symbol in self.input_symbols:
                    left_target = left.transitions[state][symbol]
                    right_target = right.transitions[counterpart][symbol]
                    if left_target in mapping:
                        if mapping[left_target] != right_target:
                            return False
                    elif right_target in reverse_mapping:
                        return False
                    else:
                        mapping[left_target] = right_target
                        reverse_mapping[right_target] = left_target
                        queue.append(left_target)

            if len(mapping) == len(left.states):
                return True

            state = next(state for state in left.states if state not in mapping)
            for candidate in right.states - reverse_mapping.keys():
                if (state in left.final_states) != (
                    candidate in right.final_states
                ):
                    continue
                next_mapping = dict(mapping)
                next_reverse_mapping = dict(reverse_mapping)
                next_mapping[state] = candidate
                next_reverse_mapping[candidate] = state
                if extend(next_mapping, next_reverse_mapping):
                    return True
            return False

        return extend(
            {left.initial_state: right.initial_state},
            {right.initial_state: left.initial_state},
        )

    def is_prefix_closed(self) -> bool:
        """
        Indique si chaque prefixe d'un mot accepte est lui-meme accepte.

        Returns
        -------
        bool
            True si le langage est prefixe clos.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return self.useful_states() <= self.final_states

    def largest_prefix_closed_subautomaton(self):
        """
        Retourne l'automate reconnaissant le plus grand sous-langage prefixe clos.

        Les transitions vers un etat non final sont retirees.

        Returns
        -------
        ExtendedDFA
            Automate reconnaissant le plus grand sous-langage prefixe clos.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        transitions = {
            state: {
                symbol: target
                for symbol, target in self.transitions[state].items()
                if state in self.final_states and target in self.final_states
            }
            for state in self.states
        }
        result = self.__class__(
            states=self.states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=self.final_states,
            allow_partial=True,
        )
        return result.trim()

    def equivalence_classes(self):
        """
        Calcule les classes d'equivalence de Myhill-Nerode des etats.

        Returns
        -------
        tuple
            Classes de right-language equivalence, sous forme de frozensets.

        Complexity
        ----------
        O(|Q|^2 * |Sigma|) dans cette implementation pedagogique.
        """
        sink = object()
        states = set(self.states) | {sink}
        classes = [set(self.final_states), states - set(self.final_states)]
        classes = [group for group in classes if group]
        while True:
            class_of = {
                state: index
                for index, group in enumerate(classes)
                for state in group
            }
            refined = []
            changed = False
            for group in classes:
                buckets = {}
                for state in group:
                    signature = tuple(
                        class_of[
                            self.transitions[state].get(symbol, sink)
                            if state is not sink
                            else sink
                        ]
                        for symbol in sorted(self.input_symbols)
                    )
                    buckets.setdefault(signature, set()).add(state)
                refined.extend(buckets.values())
                changed |= len(buckets) > 1
            classes = refined
            if not changed:
                return tuple(
                    frozenset(group - {sink})
                    for group in classes
                    if group - {sink}
                )

    def distinguishable_states(self):
        """
        Retourne les paires d'etats distinguables par un suffixe.

        Returns
        -------
        frozenset
            Paires non ordonnees de classes distinctes.

        Complexity
        ----------
        O(|Q|^2 * |Sigma|)
        """
        classes = self.equivalence_classes()
        class_of = {
            state: index
            for index, group in enumerate(classes)
            for state in group
        }
        states = list(self.states)
        return frozenset(
            frozenset((left, right))
            for index, left in enumerate(states)
            for right in states[index + 1:]
            if class_of[left] != class_of[right]
        )

    def is_minimal(self) -> bool:
        """
        Indique si le DFA est accessible et si ses etats sont distinguables.

        Returns
        -------
        bool
            True si l'automate est minimal.

        Complexity
        ----------
        O(|Q|^2 * |Sigma|)
        """
        return (
            self.accessible_states() == self.states
            and all(len(group) == 1 for group in self.equivalence_classes())
        )

    def minimize(self):
        """Retourne une version minimale du DFA sans modifier l'original."""
        return self.minify()

    def reverse(self):
        """
        Retourne un NFA reconnaissant le langage miroir.

        Returns
        -------
        ExtendedNFA
            Automate inverse, avec un nouvel etat initial et des transitions
            epsilon vers les anciens etats finaux.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        from .nfa import ExtendedNFA

        reverse_initial = ("__reverse_initial__", 0)
        while reverse_initial in self.states:
            reverse_initial = (reverse_initial[0], reverse_initial[1] + 1)

        states = set(self.states) | {reverse_initial}
        transitions = {state: {} for state in states}
        for source, symbol, target in self._edges():
            transitions[target].setdefault(symbol, set()).add(source)
        if self.final_states:
            transitions[reverse_initial][""] = set(self.final_states)

        return ExtendedNFA(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=reverse_initial,
            final_states={self.initial_state},
        )

    def concatenate(self, other):
        """
        Retourne un NFA reconnaissant la concatenation des deux langages.

        Returns
        -------
        ExtendedNFA
            Automate de langage L(self)L(other).
        """
        if self.input_symbols != other.input_symbols:
            raise ValueError("Automata must have the same input alphabet")
        return self.to_nfa().concatenate(other.to_nfa())

    def kleene_star(self):
        """Retourne un NFA reconnaissant zero ou plusieurs repetitions."""
        return self.to_nfa().kleene_star()

    def star(self):
        """Alias de ``kleene_star``."""
        return self.kleene_star()

    def left_quotient(self, prefix: str):
        """
        Retourne un DFA reconnaissant {v | prefix.v appartient a L}.

        Parameters
        ----------
        prefix
            Mot fixe consomme avant le nouveau mot.

        Returns
        -------
        ExtendedDFA
            Automate du quotient gauche par un mot.

        Complexity
        ----------
        O(|prefix| + |Q| * |Sigma|)
        """
        if not isinstance(prefix, str):
            raise TypeError("prefix must be a string")
        complete = self.complete()
        state = complete.initial_state
        for symbol in prefix:
            if symbol not in self.input_symbols:
                raise ValueError(f"Unknown input symbol: {symbol!r}")
            state = complete.transitions[state][symbol]
        return self.__class__(
            states=complete.states,
            input_symbols=self.input_symbols,
            transitions=complete.transitions,
            initial_state=state,
            final_states=complete.final_states,
        )

    def right_quotient(self, suffix: str):
        """
        Retourne un DFA reconnaissant {u | u.suffix appartient a L}.

        Parameters
        ----------
        suffix
            Mot fixe qui doit suivre le nouveau mot.

        Returns
        -------
        ExtendedDFA
            Automate du quotient droit par un mot.

        Complexity
        ----------
        O(|Q| * |suffix|)
        """
        if not isinstance(suffix, str):
            raise TypeError("suffix must be a string")
        final_states = set()
        for state in self.states:
            current = state
            for symbol in suffix:
                if symbol not in self.input_symbols:
                    raise ValueError(f"Unknown input symbol: {symbol!r}")
                current = self.transitions[current].get(symbol)
                if current is None:
                    break
            if current in self.final_states:
                final_states.add(state)
        return self.__class__(
            states=self.states,
            input_symbols=self.input_symbols,
            transitions=self.transitions,
            initial_state=self.initial_state,
            final_states=final_states,
            allow_partial=self.allow_partial,
        )

    def brzozowski_minimize(self):
        """
        Minimise le DFA par double renversement et determinisation.

        Returns
        -------
        ExtendedDFA
            DFA minimal equivalent.

        Complexity
        ----------
        Exponentielle dans le pire cas a cause de la determinisation.
        """
        return (
            self.reverse()
            .determinize()
            .reverse()
            .determinize()
            .minimize()
        )

    def brzozowski_automaton(self):
        """Alias pedagogique de la minimisation par double renversement."""
        return self.brzozowski_minimize()

    def to_regex_arden(self) -> str:
        """
        Convertit le DFA en expression reguliere par systeme d'equations.

        Chaque etat q represente l'equation R_q = somme(a R_p) + epsilon
        lorsque q est final. L'elimination applique le lemme d'Arden.

        Returns
        -------
        str
            Expression reguliere equivalente.

        Complexity
        ----------
        O(|Q|^3) operations symboliques dans le pire cas.
        """
        from ..regex.equations import RegularEquationSystem

        return str(
            RegularEquationSystem.from_dfa(self).solve(self.initial_state)
        )

    def residual_automaton(self):
        """
        Return the minimal DFA whose states represent distinct left quotients.

        Returns
        -------
        ExtendedDFA
            Canonical residual automaton for the language.

        Complexity
        ----------
        O(|Q|^2 * |Sigma|) with the current partition-refinement minimizer.
        """
        return self.minimize()

    def myhill_nerode_classes(self):
        """Return the equivalence classes of states by their right languages."""
        return self.equivalence_classes()

    def syntactic_monoid(self):
        """Construct the syntactic monoid represented by the minimal DFA."""
        from .algebra import SyntacticMonoid

        return SyntacticMonoid.from_dfa(self)

    def transition_monoid(self):
        """Construct the transition monoid of this complete DFA."""
        from .algebra import TransitionMonoid

        return TransitionMonoid.from_dfa(self)