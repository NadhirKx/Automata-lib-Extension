from automata_extensions.fa import ExtendedDFA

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

# automate NON minimal : q0 et q0bis sont équivalents
big = ExtendedDFA(
    states={'q0','q0bis','q1','q2'},
    input_symbols={'a','b'},
    transitions={
        'q0':    {'a':'q1','b':'q0bis'},
        'q0bis': {'a':'q1','b':'q0'},
        'q1':    {'a':'q1','b':'q2'},
        'q2':    {'a':'q1','b':'q0'},
    },
    initial_state='q0',
    final_states={'q2'},
)

print("big est minimal ?", big.is_minimal())
print("nombre d'états :", len(big.states))

for classe in big.equivalence_classes():
    print(sorted(classe))

m = big.minimize()
print("après minimisation :", len(m.states))
print("m est minimal ?", m.is_minimal())
print("même langage ?", big.is_equivalent(m))

print(d.reverse().accepts_input("ba"))
print(d.left_quotient("a").accepts_input("b"))
print(d.right_quotient("b").accepts_input("a"))

big.png("avant.png")
m.png("apres.png")