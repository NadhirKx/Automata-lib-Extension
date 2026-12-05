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