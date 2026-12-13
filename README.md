# Automata-lib-Extension

Extension pédagogique d'`automata-lib` pour les langages, automates,
grammaires régulières et expressions régulières (projet L2 Informatique).

## Installation

```powershell
python -m pip install -e ".[test]"
```

Le projet utilise `automata-lib[visual]==9.2.0`. L'extra `test` installe
`pytest`.

## Lancer les tests

```powershell
python -m pytest -q
```

## Démonstration

Pour exécuter un exemple concret et afficher les traces des automates :

```powershell
python examples/demo.py
```

## Niveau 1 : automates finis

Le projet etend `automata-lib` sans modifier la bibliotheque d'origine. Les
classes publiques `ExtendedDFA` et `ExtendedNFA` ajoutent les algorithmes
pedagogiques du premier niveau du sujet. Les transformations retournent un
nouvel automate et ne modifient pas celui de depart.

### Comprendre les notions principales

- **Accessible** : un etat est accessible s'il peut etre atteint depuis l'etat
  initial en lisant zero ou plusieurs symboles.
- **Coaccessible** : un etat est coaccessible s'il existe un chemin de cet etat
  vers un etat final.
- **Utile** : un etat est a la fois accessible et coaccessible. `trim()` retire
  les autres etats sans changer le langage reconnu.
- **Langage vide** : aucun etat final n'est accessible.
- **Langage infini** : il existe un cycle accessible et coaccessible qui
  contient au moins une transition portant une vraie lettre. Un cycle epsilon
  seul ne produit pas une infinite de mots.
- **DFA complet** : chaque etat a une transition pour chaque symbole de
  l'alphabet. Pour completer un DFA partiel, on ajoute au besoin un etat puits.
- **NFA et epsilon** : plusieurs etats peuvent etre actifs en meme temps ; une
  transition epsilon ne consomme aucun symbole.

### Exemple d'utilisation

```python
from automata_extensions.fa import ExtendedDFA

automaton = ExtendedDFA(
    states={"q0", "q1", "dead"},
    input_symbols={"a", "b"},
    transitions={
        "q0": {"a": "q1", "b": "dead"},
        "q1": {"a": "q1", "b": "dead"},
        "dead": {"a": "dead", "b": "dead"},
    },
    initial_state="q0",
    final_states={"q1"},
)

print(automaton.accessible_states())
print(automaton.coaccessible_states())
print(automaton.trace_input("aaa"))
trimmed = automaton.trim()
print(automaton.is_equivalent(trimmed))
```

Le DFA ci-dessus accepte les mots contenant au moins un `a` et aucun `b`.
Voici son graphe (le cercle double represente un etat final) :

```dot
digraph DFA {
    rankdir=LR;
    start [shape=point];
    q0 [shape=circle];
    q1 [shape=doublecircle];
    dead [shape=circle];
    start -> q0;
    q0 -> q1 [label="a"];
    q0 -> dead [label="b"];
    q1 -> q1 [label="a"];
    q1 -> dead [label="b"];
    dead -> dead [label="a, b"];
}
```

### Methodes ajoutees

Les deux types d'automates proposent les parcours BFS/DFS, le calcul des etats
accessibles/coaccessibles/utiles, les composantes fortement connexes, la
recherche de cycles, les predecesseurs directs/transitifs, `trim()`, la
reconnaissance et la trace d'un mot. Les NFA
ajoutent les fermetures epsilon, la suppression des transitions epsilon, la
determinisation et le test d'universalite. Les DFA ajoutent la completude, les
operations produit, les relations de langages, le prefixe clos, les classes de
Myhill-Nerode, le complement, le renversement et la minimisation. Les
extensions `dot()`, `svg()`, `pdf()`,
`png()` et `tikz()` servent a exporter les graphes. La conversion
`to_regex()` utilise la conversion GNFA et l'elimination d'etats de
`automata-lib`.

### Algorithmes et complexite

- BFS, DFS, composantes fortement connexes et analyse des etats : `O(|Q| + |E|)`.
- Operations produit, inclusion et equivalence de DFA : `O(|Q1| * |Q2| * |Sigma|)`.
- Raffinement pedagogique des classes de Myhill-Nerode : `O(|Q|^2 * |Sigma|)`.
- Determinisation NFA → DFA : jusqu'a `O(2^|Q| * |Sigma|)` et
  exponentiellement beaucoup d'etats.
- Elimination d'etats et resolution par Arden : le nombre d'operations
  symboliques est cubique en nombre d'etats, mais la taille de l'expression
  resultante peut croitre exponentiellement.
- Monoide de transition : l'enumeration peut produire jusqu'a `|Q|^|Q|`
  transformations distinctes.

## Niveau 2 : expressions regulieres et operations avancees

`RegexExpression` fournit un parseur et un arbre d'expression pour l'union
(`|`), la concatenation, l'etoile (`*`), `+`, `?`, les parentheses et
l'epsilon (`ε`) et le langage vide (`∅`). Les derivees de Brzozowski
permettent de calculer l'automate derive et de tester ses prefixes.
`to_nfa()` applique la construction de Thompson ; `to_dfa()` determinise
ensuite ce NFA, tandis que `derivative_automaton()` construit le DFA par
derivees. Les conversions de DFA en expression representent le langage vide
par `∅`, que `RegexExpression` peut reparser sans le confondre avec un symbole.

Les DFA proposent aussi les quotients gauche/droit, la concatenation,
l'etoile de Kleene, la minimisation de Brzozowski et une conversion en
expression par le lemme d'Arden. `RegularEquationSystem` permet de construire
et resoudre le systeme d'equations associe a un DFA.

```python
from automata_extensions.regex import RegexExpression

regex = RegexExpression("(a|b)*abb")
automaton = regex.to_dfa()
print(regex.derivative("a"))
print(automaton.accepts_input("aabb"))
print(regex.derivative_automaton().accepts_input("aabb"))
```

Le lemme d'Arden resout une equation de la forme `X = A X | B` par
`X = A* B`, lorsque la solution est unique. Il est notamment utilise dans la
conversion d'un systeme d'equations regulieres en expression.

## Niveau 3 : grammaires et algebre des automates

`RegularGrammar` represente les grammaires regulieres lineaires a droite,
permet la reconnaissance et la construction d'arbres de derivation, puis se
convertit en NFA. Les DFA/NFA peuvent etre convertis en grammaire reguliere.
Ce projet ne fournit pas un analyseur general de grammaires hors-contexte.

Les morphismes d'automates verifient une application entre etats en preservant
les transitions et les etats finals. Les extensions DFA calculent les classes
de Myhill-Nerode, l'automate residuel, le monoide de transition et le monoide
syntactique. Ces structures relient les transformations des etats a l'etude
algebrique des langages reguliers.

### Correspondance avec les objectifs du sujet

- **1 a 41** : parcours et analyse de graphes, operations DFA/NFA, conversions,
  elimination d'etats et exports.
- **42 a 54** : operations sur les langages, quotients, methodes de Brzozowski,
  conversions regex/automates et resolution par Arden.
- **55 a 62** : conversions grammaire/automate, arbres de derivation,
  systemes d'equations, classes de Myhill-Nerode, residuels, morphismes et
  monoide syntactique.

Les objectifs détaillés numérotés 1 à 62 sont implémentés. La liste de
fonctionnalités « utiles » au début du PDF est plus large que ces 62 objectifs :
ce dépôt ne fournit pas de simulateur animé en HTML, de génération automatique
d'exercices, d'opération shuffle, ni de parseur général de grammaires
hors-contexte.

Les 28 tests actuels vérifient les opérations et conversions principales ainsi
que plusieurs cas limites. Ils ne constituent pas une preuve formelle ni une
matrice exhaustive de tests pour chaque méthode.
