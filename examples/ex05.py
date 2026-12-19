from automata_extensions.fa import ExtendedDFA, AutomatonMorphism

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

g = t.to_grammar()
print("Symbole de départ :", g.start_symbol)
for nt in sorted(g.productions, key=str):
    regles = sorted((p.terminal or "ε", p.target or "") for p in g.productions[nt])
    print(nt, "->", regles)

print(g.accepts("aab"), g.accepts("aba"))
print(g.leftmost_derivation("ab"))
arbre = g.parse("ab")
print(arbre.yield_word())
print(g.parse("aba"))
print(g.to_nfa().accepts_input("ab"))

print(t.syntactic_monoid().order)
print(t.transition_monoid().order)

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
m = big.minimize()
f = AutomatonMorphism(big, m, {'q0':0, 'q0bis':0, 'q2':1, 'q1':2})
print(f.is_valid())
print(f.apply('q0bis'))
bad = AutomatonMorphism(big, m, {'q0':0, 'q0bis':1, 'q2':1, 'q1':2})
print(bad.is_valid())