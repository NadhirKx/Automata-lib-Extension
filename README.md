# Automata-lib-Extension
Langages, Automates, Grammaires et Extensions Python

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

Les algorithmes de graphe et les operations relationnelles sont en
`O(|Q| + |E|)` ou `O(|Q1| * |Q2| * |Sigma|)` selon le cas. La determinisation
peut demander `O(2^|Q| * |Sigma|)` et produire exponentiellement beaucoup
d'etats.

### Tests

Depuis la racine du depot :

```powershell
python -m pytest -q
```

Les fonctionnalites du niveau 1 sont verifiees par des tests DFA/NFA cibles.
Les niveaux 2 et 3 du sujet
(operations avancees, grammaires, monoid, etc.) restent a implementer.
