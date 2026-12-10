from automata_extensions.fa import ExtendedNFA


def test_analysis_handles_epsilon_transitions():
    nfa = ExtendedNFA(
        states={'q0', 'q1', 'q2', 'dead'},
        input_symbols={'a'},
        transitions={
            'q0': {'': {'q1'}},
            'q1': {'a': {'q1', 'q2'}},
            'q2': {},
            'dead': {'': {'dead'}},
        },
        initial_state='q0',
        final_states={'q2'},
    )

    trimmed = nfa.trim()

    assert nfa.accessible_states() == {'q0', 'q1', 'q2'}
    assert nfa.coaccessible_states() == {'q0', 'q1', 'q2'}
    assert not nfa.is_finite()
    assert trimmed.states == {'q0', 'q1', 'q2'}
    assert trimmed.accepts_input('a')
    assert 'dead' in nfa.states


def test_epsilon_cycle_does_not_make_language_infinite():
    nfa = ExtendedNFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'': {'q1'}},
            'q1': {'': {'q0'}, 'a': {'q2'}},
            'q2': {},
        },
        initial_state='q0',
        final_states={'q2'},
    )

    assert nfa.is_finite()


def test_epsilon_removal_determinization_and_universality():
    nfa = ExtendedNFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'': {'q1'}},
            'q1': {'a': {'q1'}, 'b': {'q2'}},
            'q2': {'a': {'q2'}, 'b': {'q2'}},
        },
        initial_state='q0',
        final_states={'q1'},
    )

    without_epsilon = nfa.remove_epsilon()
    deterministic = nfa.determinize()

    assert not any(
        '' in transitions
        for transitions in without_epsilon.transitions.values()
    )
    for word in ('', 'a', 'aa', 'b', 'ab', 'ba'):
        assert without_epsilon.accepts_input(word) == nfa.accepts_input(word)
        assert deterministic.accepts_input(word) == nfa.accepts_input(word)
    assert not nfa.is_universal()
    assert nfa.is_deterministic() is False


def test_empty_alphabet_nfa_is_universal_when_initial_is_final():
    nfa = ExtendedNFA(
        states={'q0'},
        input_symbols=set(),
        transitions={'q0': {}},
        initial_state='q0',
        final_states={'q0'},
    )

    assert nfa.is_universal()


def test_nfa_language_operations_and_epsilon_closure():
    alphabet = {'a', 'b'}
    only_a = ExtendedNFA.from_regex('a', input_symbols=alphabet)
    only_b = ExtendedNFA.from_regex('b', input_symbols=alphabet)

    union = only_a.union(only_b)
    intersection = only_a.intersection(only_b)
    difference = only_a.difference(only_b)

    assert union.accepts_input('a')
    assert union.accepts_input('b')
    assert intersection.is_empty()
    assert difference.accepts_input('a')
    assert not difference.accepts_input('b')

    epsilon_nfa = ExtendedNFA(
        states={'start', 'middle', 'final'},
        input_symbols={'a'},
        transitions={
            'start': {'': {'middle'}},
            'middle': {'a': {'final'}},
            'final': {},
        },
        initial_state='start',
        final_states={'final'},
    )
    assert epsilon_nfa.epsilon_closure({'start'}) == {'start', 'middle'}
    assert epsilon_nfa.epsilon_closure('start') == {'start', 'middle'}
    assert epsilon_nfa.trace_input('a') == (
        frozenset({'start', 'middle'}),
        frozenset({'final'}),
    )
    assert epsilon_nfa.remove_epsilon().accepts_input('a')
    assert epsilon_nfa.reverse().accepts_input('a')