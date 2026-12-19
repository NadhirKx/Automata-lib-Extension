from automata_extensions.fa import (
    ExtendedDFA, ExtendedNFA)
from automata_extensions.regex import (
    RegexExpression, arden,
    RegularEquationSystem)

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

print(d.is_complete())
c = d.complement()
print(d.accepts_input("ab"), c.accepts_input("ab"))
print(d.accepts_input("ba"), c.accepts_input("ba"))
print(d.intersection(c).is_empty())
print(d.union(c).is_universal())
print(d.trim().is_equivalent(d))
print(d.is_subset(d.union(c)))
print(d.is_equivalent(c))
d.trim().png("automate.png")
print("Image créée : automate.png")