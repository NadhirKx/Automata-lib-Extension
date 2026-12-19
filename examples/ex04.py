from automata_extensions.fa import ExtendedDFA
from automata_extensions.regex import (
    RegexExpression, arden, RegularEquationSystem)

d = ExtendedDFA(
    states={'q0','q1','q2','q3'},
    input_symbols={'a','b'},
    transitions={
        'q0': {'a':'q1','b':'q0'},
        'q1': {'a':'q1','b':'q2'},
        'q2': {'a':'q1','b':'q0'},
        'q3': {'a':'q3','b':'q3'},
    },
    initial_state='q0',
    final_states={'q2'},
)
t = d.trim()

r = RegexExpression("(a|b)*abb")
print(r.nullable())
print(r.derivative('a'))
print(r.simplify())
print(r.derivative_automaton().accepts_input("aabb"))
print(r.derivative_automaton().accepts_input("aab"))

print(t.to_regex())
print(t.to_regex_arden())
print(arden(RegexExpression("a"), RegexExpression("b")))
print(RegularEquationSystem.from_dfa(t).solve('q0'))