from automata_extensions.fa import ExtendedDFA


def test_accessible_states():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'},
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True,
    )
    assert dfa.accessible_states() == {'q0', 'q1', 'q2'}


def test_analysis_and_trim():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'dead'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'},
            'dead': {'a': 'dead'},
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True,
    )

    trimmed = dfa.trim()

    assert dfa.coaccessible_states() == {'q0', 'q1', 'q2'}
    assert dfa.useful_states() == {'q0', 'q1', 'q2'}
    assert not dfa.is_empty()
    assert not dfa.is_finite()
    assert trimmed.states == {'q0', 'q1', 'q2'}
    assert trimmed.is_trim()
    assert 'dead' in dfa.states


def test_empty_finite_language_and_completion():
    dfa = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={'q0': {'a': 'q1'}, 'q1': {}},
        initial_state='q0',
        final_states=set(),
        allow_partial=True,
    )

    completed = dfa.complete()
    complemented = dfa.complement()
    trimmed = dfa.trim()

    assert dfa.is_empty()
    assert dfa.is_finite()
    assert not dfa.is_complete()
    assert completed.is_complete()
    assert not dfa.is_complete()
    assert complemented.is_complete()
    assert complemented.accepts_input('')
    assert complemented.accepts_input('ab')
    assert trimmed.states == {'q0'}
    assert trimmed.transitions['q0'] == {}
    assert trimmed.is_trim()