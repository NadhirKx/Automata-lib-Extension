"""Run an example using DFA analysis and Brzozowski derivatives."""

from automata_extensions.fa import ExtendedDFA
from automata_extensions.regex import RegexExpression


dfa = ExtendedDFA(
    states={"q0", "q1", "dead", "unused"},
    input_symbols={"a", "b"},
    transitions={
        "q0": {"a": "q1", "b": "dead"},
        "q1": {"a": "q1", "b": "dead"},
        "dead": {"a": "dead", "b": "dead"},
        "unused": {"a": "unused", "b": "unused"},
    },
    initial_state="q0",
    final_states={"q1"},
)

trimmed = dfa.trim()
print("Etats accessibles :", sorted(dfa.accessible_states()))
print("Etats coaccessibles :", sorted(dfa.coaccessible_states()))
print("Etats utiles :", sorted(dfa.useful_states()))
print("Etats apres trim() :", sorted(trimmed.states))
print("Trace de 'aab' :", " -> ".join(dfa.trace_input("aab")))
print("Le mot 'aaa' est accepte :", dfa.accepts_input("aaa"))
print("Le mot 'aab' est accepte :", dfa.accepts_input("aab"))

regex = RegexExpression("(a|b)*abb")
derivative_dfa = regex.derivative_automaton()
print("Derivee de '(a|b)*abb' par 'a' :", regex.derivative("a"))
print(
    "L'expression reconnait 'aabb' :",
    derivative_dfa.accepts_input("aabb"),
)

assert set(trimmed.states) == {"q0", "q1"}
assert dfa.trace_input("aab") == ("q0", "q1", "q1", "dead")
assert dfa.accepts_input("aaa")
assert not dfa.accepts_input("aab")
assert derivative_dfa.accepts_input("aabb")
