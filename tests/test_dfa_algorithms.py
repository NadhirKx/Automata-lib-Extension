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


def test_trimming_a_complete_dfa_returns_a_valid_partial_dfa():
    dfa = ExtendedDFA(
        states={'q0', 'dead'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q0', 'b': 'dead'},
            'dead': {'a': 'dead', 'b': 'dead'},
        },
        initial_state='q0',
        final_states={'q0'},
    )

    trimmed = dfa.trim()

    assert dfa.is_complete()
    assert trimmed.states == {'q0'}
    assert trimmed.transitions['q0'] == {'a': 'q0'}
    assert trimmed.accepts_input('aaa')
    assert not trimmed.accepts_input('b')


def test_dfa_traversals_cycles_trace_and_scc():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q1', 'b': 'q3'},
            'q3': {'b': 'q3'},
        },
        initial_state='q0',
        final_states={'q3'},
        allow_partial=True,
    )

    assert set(dfa.bfs()) == {'q0', 'q1', 'q2', 'q3'}
    assert set(dfa.dfs_iterative()) == {'q0', 'q1', 'q2', 'q3'}
    assert set(dfa.dfs_recursive()) == {'q0', 'q1', 'q2', 'q3'}
    assert dfa.reachable_states('q1') == {'q1', 'q2', 'q3'}
    assert dfa.is_accessible('q3')
    assert dfa.is_coaccessible('q0')
    assert not dfa.is_coaccessible('unknown')
    assert dfa.predecessors('q3') == {'q0', 'q1', 'q2', 'q3'}
    assert dfa.direct_predecessors('q3') == {'q2', 'q3'}
    assert dfa.has_cycle()
    assert dfa.has_cycle_from('q1')
    assert dfa.has_cycle_from('q0')
    assert any(
        {'q1', 'q2'} == component
        for component in dfa.strongly_connected_components()
    )
    assert dfa.trace_input('aab') == ('q0', 'q1', 'q2', 'q3')


def test_dfa_relations_minimization_and_prefix_closure():
    first = ExtendedDFA(
        states={'s', 'yes', 'dead'},
        input_symbols={'a', 'b'},
        transitions={
            's': {'a': 'yes', 'b': 'dead'},
            'yes': {'a': 'yes', 'b': 'dead'},
            'dead': {'a': 'dead', 'b': 'dead'},
        },
        initial_state='s',
        final_states={'yes'},
    )
    renamed = ExtendedDFA(
        states={'x', 'y', 'z'},
        input_symbols={'a', 'b'},
        transitions={
            'x': {'a': 'y', 'b': 'z'},
            'y': {'a': 'y', 'b': 'z'},
            'z': {'a': 'z', 'b': 'z'},
        },
        initial_state='x',
        final_states={'y'},
    )

    assert first.is_equivalent(renamed)
    assert first.is_isomorphic(renamed)
    assert first.is_subset(renamed)
    assert first.is_minimal()
    assert first.minimize().is_equivalent(first)
    assert len(first.distinguishable_states()) == 3
    assert not first.is_prefix_closed()
    prefix_part = first.largest_prefix_closed_subautomaton()
    assert not prefix_part.accepts_input('')
    assert not prefix_part.accepts_input('a')
    assert first.is_universal() is False
    assert first.product(renamed).is_equivalent(first)


def test_isomorphism_includes_unreachable_states_and_reverse_language():
    original = ExtendedDFA(
        states={'s', 'f', 'unused'},
        input_symbols={'a'},
        transitions={'s': {'a': 'f'}, 'f': {'a': 'f'}, 'unused': {'a': 'unused'}},
        initial_state='s',
        final_states={'f'},
    )
    renamed = ExtendedDFA(
        states={'i', 'accept', 'other'},
        input_symbols={'a'},
        transitions={
            'i': {'a': 'accept'},
            'accept': {'a': 'accept'},
            'other': {'a': 'other'},
        },
        initial_state='i',
        final_states={'accept'},
    )
    not_isomorphic = ExtendedDFA(
        states={'i', 'accept', 'other'},
        input_symbols={'a'},
        transitions={
            'i': {'a': 'accept'},
            'accept': {'a': 'accept'},
            'other': {'a': 'accept'},
        },
        initial_state='i',
        final_states={'accept'},
    )
    exact_word = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {}},
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True,
    )

    assert original.is_isomorphic(renamed)
    assert not original.is_isomorphic(not_isomorphic)
    assert exact_word.reverse().accepts_input('ba')
    assert not exact_word.reverse().accepts_input('ab')


def test_visual_exports_and_regex_conversion():
    dfa = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'a': 'q1'}},
        initial_state='q0',
        final_states={'q1'},
    )

    assert 'digraph' in dfa.dot()
    assert dfa.svg().startswith(b'<?xml')
    assert r'\begin{tikzpicture}' in dfa.tikz()
    assert dfa.to_regex()