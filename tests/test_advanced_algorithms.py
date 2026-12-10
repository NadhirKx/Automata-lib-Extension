from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.regex import (
    RegularEquationSystem,
    RegexExpression,
    arden,
)


def test_regular_grammar_round_trip_and_parse_tree():
    dfa = ExtendedDFA.from_nfa(
        ExtendedNFA.from_regex('ab*', input_symbols={'a', 'b'}),
    )
    grammar = dfa.to_grammar()

    tree = grammar.parse('abbb')
    assert tree is not None
    assert tree.yield_word() == 'abbb'
    assert grammar.accepts('a')
    assert not grammar.accepts('b')
    derivation = grammar.leftmost_derivation('ab')
    assert derivation[0] == grammar.start_symbol
    assert derivation[-1] == 'ab'
    assert len(derivation) == 4
    assert derivation[1][0] == 'a'
    assert derivation[1][1:] in grammar.nonterminals
    assert derivation[2][:2] == 'ab'
    assert derivation[2][2:] in grammar.nonterminals

    rebuilt = grammar.to_nfa()
    for word in ('', 'a', 'ab', 'abbb', 'b'):
        assert rebuilt.accepts_input(word) == dfa.accepts_input(word)


def test_regular_grammar_terminal_and_epsilon_productions():
    from automata_extensions.fa import RegularGrammar, RegularProduction

    grammar = RegularGrammar(
        nonterminals={'S', 'A'},
        terminals={'a', 'b'},
        productions={
            'S': {RegularProduction('a', 'A')},
            'A': {RegularProduction('b'), RegularProduction()},
        },
        start_symbol='S',
    )
    automaton = grammar.to_nfa()

    for word in ('', 'a', 'ab', 'b', 'abb'):
        assert grammar.accepts(word) == automaton.accepts_input(word)
    assert grammar.leftmost_derivation('a')[-1] == 'a'
    assert grammar.rightmost_derivation('ab')[-1] == 'ab'


def test_arden_solver_matches_dfa_language():
    dfa = ExtendedDFA.from_nfa(
        ExtendedNFA.from_regex('(a|b)*abb', input_symbols={'a', 'b'}),
    )
    system = RegularEquationSystem.from_dfa(dfa)
    solutions = system.solve_all()
    expression = solutions[dfa.initial_state]
    regex = RegexExpression(str(expression))
    regex_nfa = regex.to_nfa()
    for state, solution in solutions.items():
        state_dfa = ExtendedDFA(
            states=dfa.states,
            input_symbols=dfa.input_symbols,
            transitions=dfa.transitions,
            initial_state=state,
            final_states=dfa.final_states,
            allow_partial=dfa.allow_partial,
        )
        solution_nfa = RegexExpression(str(solution)).to_nfa()
        for word in ('', 'a', 'b', 'abb', 'aabb', 'babb', 'abba'):
            assert solution_nfa.accepts_input(word) == state_dfa.accepts_input(word)
    arden_expression = arden(
        RegexExpression('a'),
        RegexExpression('b'),
    )

    assert str(arden_expression) == 'a*b'
    for word in ('', 'abb', 'aabb', 'babb', 'ab', 'abba'):
        assert regex_nfa.accepts_input(word) == dfa.accepts_input(word)


def test_residual_classes_morphisms_and_syntactic_monoid():
    dfa = ExtendedDFA(
        states={'even', 'odd'},
        input_symbols={'a'},
        transitions={
            'even': {'a': 'odd'},
            'odd': {'a': 'even'},
        },
        initial_state='even',
        final_states={'even'},
    )
    renamed = ExtendedDFA(
        states={'x', 'y'},
        input_symbols={'a'},
        transitions={'x': {'a': 'y'}, 'y': {'a': 'x'}},
        initial_state='x',
        final_states={'x'},
    )

    morphism = dfa.morphism_to(renamed, {'even': 'x', 'odd': 'y'})
    residual = dfa.residual_automaton()
    transition_monoid = dfa.transition_monoid()
    syntactic_monoid = dfa.syntactic_monoid()

    assert morphism.is_valid()
    assert residual.is_equivalent(dfa)
    assert len(dfa.myhill_nerode_classes()) == 2
    assert transition_monoid.order == 2
    assert syntactic_monoid.order == 2
    assert transition_monoid.multiply(
        transition_monoid.identity,
        transition_monoid.identity,
    ) == transition_monoid.identity
    for first in transition_monoid.elements:
        assert transition_monoid.multiply(
            transition_monoid.identity,
            first,
        ) == first
        assert transition_monoid.multiply(
            first,
            transition_monoid.identity,
        ) == first

    assert residual.is_minimal()
    assert not dfa.morphism_to(renamed, {'even': 'x', 'odd': 'x'}).is_valid()


def test_dfa_and_nfa_word_quotients():
    dfa = ExtendedDFA.from_nfa(
        ExtendedNFA.from_regex('ab*', input_symbols={'a', 'b'}),
    )
    nfa = ExtendedNFA.from_regex('ab*', input_symbols={'a', 'b'})

    assert dfa.left_quotient('a').accepts_input('bbb')
    assert dfa.right_quotient('b').accepts_input('ab')
    assert nfa.left_quotient('a').accepts_input('bbb')
    assert nfa.right_quotient('b').accepts_input('ab')


def test_dfa_products_concatenation_star_and_source_immutability():
    alphabet = {'a', 'b'}
    only_a = ExtendedDFA.from_nfa(
        ExtendedNFA.from_regex('a', input_symbols=alphabet),
    )
    only_b = ExtendedDFA.from_nfa(
        ExtendedNFA.from_regex('b', input_symbols=alphabet),
    )
    original_transitions = {
        state: dict(transitions)
        for state, transitions in only_a.transitions.items()
    }

    union = only_a.union(only_b)
    intersection = only_a.intersection(only_b)
    difference = only_a.difference(only_b)
    concatenated = only_a.concatenate(only_b)
    repeated = only_a.kleene_star()

    assert union.accepts_input('a')
    assert union.accepts_input('b')
    assert intersection.is_empty()
    assert difference.accepts_input('a')
    assert not difference.accepts_input('b')
    assert concatenated.accepts_input('ab')
    assert not concatenated.accepts_input('a')
    assert repeated.accepts_input('')
    assert repeated.accepts_input('aaa')
    assert only_a.transitions == original_transitions
