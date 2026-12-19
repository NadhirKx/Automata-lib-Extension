from automata_extensions.fa import ExtendedNFA

n = ExtendedNFA(
    states={'p','q','r'},
    input_symbols={'a','b'},
    transitions={
        'p': {'': {'q'}, 'a': {'p'}},
        'q': {'b': {'r'}},
        'r': {},
    },
    initial_state='p',
    final_states={'r'},
)

print(n.epsilon_closure({'p'}))
print(n.trace_input("aab"))
print(len(n.remove_epsilon().states))
print(len(n.determinize().states))
n.png("nfa.png")
n.determinize().png("dfa.png")