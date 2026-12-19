# Automata-lib-Extension

Extension pédagogique d'[`automata-lib`](https://github.com/caleb531/automata)
pour l'analyse et la manipulation des automates finis, des expressions
régulières, des grammaires régulières et des structures algébriques associées.
Le projet ajoute ses fonctionnalités dans le paquet `automata_extensions` et
ne modifie pas le code de la bibliothèque d'origine.

La bibliothèque d'origine est créée et maintenue par **Caleb Evans** :
[`caleb531/automata`](https://github.com/caleb531/automata). Cette extension
est distribuée sous licence MIT (voir [LICENSE](./LICENSE)).

## Installation

Prérequis : Python **3.10 ou plus récent** et `automata-lib` **9.2.0**.

Pour installer les dépendances d'exécution et de test :

```powershell
python -m pip install -r requirements.txt
```

Ou installer le projet en mode éditable avec ses outils de test :

```powershell
python -m pip install -e ".[test]"
```

La dépendance de visualisation est `automata-lib[visual]==9.2.0`. Pour
régénérer le PDF, installer aussi l'extra documentaire :

```powershell
python -m pip install -e ".[docs]"
python scripts/generate_api_pdf.py
```

## Lancer les tests

```powershell
python -m pytest -q
```

Les tests unitaires sont dans `tests/`. Le jeu actuel contient 28 tests.

## Démonstration

Pour exécuter un exemple concret et afficher les traces des automates :

```powershell
python examples/demo.py
```

## Documentation complète

Le guide d'utilisation détaillé, avec un exemple exécutable pour chaque groupe
de l'API publique, est disponible dans
[docs/documentation-api.pdf](./docs/documentation-api.pdf). Son code source
peut être régénéré avec la commande donnée dans la section Installation.

## Vidéo de présentation

- Vidéo YouTube : [\[LIEN YOUTUBE\]](https://youtu.be/LMW7LPgU1gs?si=kKKXwchTdHxa_u0W)
- Copie de sauvegarde dans le dépôt (Git LFS) : KEHILI_Nadhir.mp4

## Niveau 1 : automates finis

Le projet étend `automata-lib` sans modifier la bibliothèque d'origine. Les
classes publiques `ExtendedDFA` et `ExtendedNFA` ajoutent les algorithmes
pédagogiques du premier niveau du sujet. Les transformations retournent un
nouvel automate et ne modifient pas celui de départ.

### Comprendre les notions principales

- **Accessible** : un état est accessible s'il peut être atteint depuis l'état
  initial en lisant zéro ou plusieurs symboles.
- **Coaccessible** : un état est coaccessible s'il existe un chemin de cet état
  vers un état final.
- **Utile** : un état est à la fois accessible et coaccessible. `trim()` retire
  les autres états sans changer le langage reconnu.
- **Langage vide** : aucun état final n'est accessible.
- **Langage infini** : il existe un cycle accessible et coaccessible qui
  contient au moins une transition portant une vraie lettre. Un cycle epsilon
  seul ne produit pas une infinité de mots.
- **DFA complet** : chaque état a une transition pour chaque symbole de
  l'alphabet. Pour compléter un DFA partiel, on ajoute au besoin un état puits.
- **NFA et epsilon** : plusieurs états peuvent être actifs en même temps ; une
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
Voici son graphe (le cercle double représente un état final) :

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

### Méthodes ajoutées

Les deux types d'automates proposent les parcours BFS/DFS, le calcul des états
accessibles, coaccessibles et utiles, les composantes fortement connexes, la
recherche de cycles, les prédécesseurs directs et transitifs, `trim()`, la
reconnaissance et la trace d'un mot. Les NFA ajoutent les fermetures epsilon,
la suppression des transitions epsilon, la déterminisation et le test
d'universalité. Les DFA ajoutent la complétude, les opérations produit, les
relations entre langages, le préfixe clos, les classes de Myhill-Nerode, le
complément, le renversement et la minimisation. Les méthodes `dot()`, `svg()`,
`pdf()`, `png()` et `tikz()` servent à exporter les graphes. La conversion
`to_regex()` utilise la conversion GNFA et l'élimination d'états
d'`automata-lib`.

### Algorithmes et complexité

- BFS, DFS, composantes fortement connexes et analyse des états : `O(|Q| + |E|)`.
- Opérations produit, inclusion et équivalence de DFA : `O(|Q1| * |Q2| * |Sigma|)`.
- Raffinement pédagogique des classes de Myhill-Nerode : `O(|Q|^2 * |Sigma|)`.
- Déterminisation NFA → DFA : jusqu'à `O(2^|Q| * |Sigma|)` et
  exponentiellement beaucoup d'états.
- Élimination d'états et résolution par Arden : le nombre d'opérations
  symboliques est cubique en nombre d'états, mais la taille de l'expression
  résultante peut croître exponentiellement.
- Monoïde de transition : l'énumération peut produire jusqu'à `|Q|^|Q|`
  transformations distinctes.

## Niveau 2 : expressions régulières et opérations avancées

`RegexExpression` fournit un parseur et un arbre d'expression pour l'union
(`|`), la concaténation, l'étoile (`*`), `+`, `?`, les parenthèses, l'epsilon
(`ε`) et le langage vide (`∅`). Les dérivées de Brzozowski permettent de
calculer l'automate dérivé et de tester ses préfixes. `to_nfa()` applique la
construction de Thompson ; `to_dfa()` déterminise ensuite ce NFA, tandis que
`derivative_automaton()` construit le DFA par dérivées. Les conversions de DFA
en expression représentent le langage vide par `∅`, que `RegexExpression`
peut reparser sans le confondre avec un symbole.

Les DFA proposent aussi les quotients gauche et droit, la concaténation,
l'étoile de Kleene, la minimisation de Brzozowski et une conversion en
expression par le lemme d'Arden. `RegularEquationSystem` permet de construire
et de résoudre le système d'équations associé à un DFA.

```python
from automata_extensions.regex import RegexExpression

regex = RegexExpression("(a|b)*abb")
automaton = regex.to_dfa()
print(regex.derivative("a"))
print(automaton.accepts_input("aabb"))
print(regex.derivative_automaton().accepts_input("aabb"))
```

Le lemme d'Arden résout une équation de la forme `X = A X | B` par
`X = A* B`, lorsque la solution est unique. Il est notamment utilisé dans la
conversion d'un système d'équations régulières en expression.

## Niveau 3 : grammaires et algèbre des automates

`RegularGrammar` représente les grammaires régulières linéaires à droite,
permet la reconnaissance et la construction d'arbres de dérivation, puis se
convertit en NFA. Les DFA/NFA peuvent être convertis en grammaire régulière.
Ce projet ne fournit pas un analyseur général de grammaires hors-contexte.

Les morphismes d'automates vérifient une application entre états en préservant
les transitions et les états finaux. Les extensions DFA calculent les classes
de Myhill-Nerode, l'automate résiduel, le monoïde de transition et le monoïde
syntactique. Ces structures relient les transformations des états à l'étude
algébrique des langages réguliers.

### Correspondance avec les objectifs du sujet

- **1 à 41** : parcours et analyse de graphes, opérations DFA/NFA, conversions,
  élimination d'états et exports.
- **42 à 54** : opérations sur les langages, quotients, méthodes de Brzozowski,
  conversions regex/automates et résolution par Arden.
- **55 à 62** : conversions grammaire/automate, arbres de dérivation,
  systèmes d'équations, classes de Myhill-Nerode, résiduels, morphismes et
  monoïde syntactique.

Les objectifs détaillés numérotés 1 à 62 sont implémentés. La liste de
fonctionnalités « utiles » au début du PDF est plus large que ces 62 objectifs :
ce dépôt ne fournit pas de simulateur animé en HTML, de génération automatique
d'exercices, d'opération shuffle, ni de parseur général de grammaires
hors-contexte.

Les 28 tests actuels vérifient les opérations et conversions principales ainsi
que plusieurs cas limites. Ils ne constituent ni une preuve formelle ni une
matrice exhaustive de tests pour chaque méthode.
