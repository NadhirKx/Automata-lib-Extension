import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.regex import ExtendedRegex, RegexExpression


def test_brzozowski_derivatives_and_derivative_automaton():
    expression = ExtendedRegex('(a|b)*abb')
    derivative_dfa = expression.derivative_automaton()
    thompson_nfa = expression.to_nfa()

    assert not expression.nullable()
    assert expression.derivative('a').nullable() is False
    for word in ('', 'a', 'abb', 'aabb', 'babb', 'ab', 'abba'):
        expected = thompson_nfa.accepts_input(word)
        assert derivative_dfa.accepts_input(word) == expected


def test_regex_algebra_and_empty_language():
    a = RegexExpression('a')
    b = RegexExpression('b')
    expression = (a | b).star().concatenate(a)

    assert expression.nullable() is False
    assert expression.derivative('a').nullable()
    assert expression.derivative('b').nullable() is False
    assert expression.to_nfa().accepts_input('bba')
    assert not expression.to_nfa().accepts_input('bb')
    assert RegexExpression('').nullable()
    assert RegexExpression('ε').nullable()


def test_empty_language_round_trip_and_escaped_special_symbols():
    empty_language = RegexExpression('a').derivative('b')
    reparsed_empty = RegexExpression(str(empty_language)).to_nfa()
    literal_empty_symbol = RegexExpression(r'\∅')
    literal_epsilon_symbol = RegexExpression(r'\ε')

    assert str(empty_language) == '∅'
    assert not reparsed_empty.accepts_input('')
    assert not reparsed_empty.accepts_input('a')
    assert literal_empty_symbol.to_nfa().accepts_input('∅')
    assert literal_epsilon_symbol.to_nfa().accepts_input('ε')
    assert str(literal_empty_symbol) == r'\∅'
    assert str(literal_epsilon_symbol) == r'\ε'


def test_regex_parser_rejects_malformed_input():
    with pytest.raises(ValueError):
        RegexExpression('(ab')
    with pytest.raises(ValueError):
        RegexExpression('a||b')
    with pytest.raises(ValueError):
        RegexExpression('a\\')


def test_regex_to_dfa_matches_automata_lib_regex_constructor():
    expression = RegexExpression('a(b|c)*')
    actual = expression.to_dfa()
    expected = ExtendedNFA.from_regex(
        'a(b|c)*',
        input_symbols={'a', 'b', 'c'},
    )

    for word in ('', 'a', 'ab', 'acbc', 'b', 'aa'):
        assert actual.accepts_input(word) == expected.accepts_input(word)


def test_nfa_word_quotients_and_language_operations():
    source = ExtendedNFA.from_regex(
        'ab*',
        input_symbols={'a', 'b'},
    )
    one_a = source.left_quotient('a')
    one_b = source.right_quotient('b')
    repeated = source.star()
    concatenated = source.concatenate(source)

    assert one_a.accepts_input('')
    assert one_a.accepts_input('bbb')
    assert not one_a.accepts_input('a')
    assert one_b.accepts_input('a')
    assert not one_b.accepts_input('')
    assert repeated.accepts_input('')
    assert repeated.accepts_input('ababb')
    assert concatenated.accepts_input('aab')
    assert not concatenated.accepts_input('ab')


def test_dfa_quotients_brzozowski_and_arden_conversion():
    dfa = ExtendedDFA.from_nfa(
        ExtendedNFA.from_regex('ab*', input_symbols={'a', 'b'}),
    )

    left = dfa.left_quotient('a')
    right = dfa.right_quotient('b')
    minimized = dfa.brzozowski_minimize()
    arden_regex = dfa.to_regex_arden()
    arden_nfa = ExtendedNFA.from_regex(
        arden_regex,
        input_symbols={'a', 'b'},
    )

    assert left.accepts_input('')
    assert left.accepts_input('bbb')
    assert right.accepts_input('a')
    assert not right.accepts_input('')
    assert minimized.is_equivalent(dfa)
    assert arden_nfa.accepts_input('a')
    assert arden_nfa.accepts_input('abbb')
    assert not arden_nfa.accepts_input('')
    assert not arden_nfa.accepts_input('b')