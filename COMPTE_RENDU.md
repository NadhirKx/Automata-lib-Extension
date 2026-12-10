# Compte rendu de reprise — Automata-lib-Extension

Etat du projet au 10 decembre 2026.

## 1. Contexte du projet

Le projet pedagogique etend `automata-lib` pour fournir des algorithmes et des
outils autour des automates finis, des expressions regulieres, des grammaires
regulieres et de l'algebre des langages. L'objectif est de conserver la
bibliotheque d'origine intacte et de proposer une API supplementaire dans le
package Python `automata_extensions`.

Le sujet annonce 62 objectifs, repartis en trois groupes :

- objectifs 1 a 41 : analyse de graphes, DFA/NFA, conversions et visualisation ;
- objectifs 42 a 54 : operations de langages, quotients, expressions et Arden ;
- objectifs 55 a 62 : grammaires, equations, residuels, morphismes et monoide
  syntactique.

La difference principale avec `automata-lib` est l'ajout d'algorithmes
pedagogiques et d'une API coherente (`ExtendedDFA`, `ExtendedNFA`,
`ExtendedGNFA`), en reutilisant les operations deja presentes dans la
dependance. Aucun fichier source de `automata-lib` n'est modifie.

## 2. Etat actuel

### Fonctionnalites implementees

- **Analyse commune DFA/NFA** : BFS, DFS iteratif/recursif, etats accessibles,
  atteignables, coaccessibles et utiles, predecesseurs, sous-automates induits,
  composantes fortement connexes, cycles, langage vide/infini et `trim()`.
- **DFA** : completude, trace, produits, union/intersection/difference,
  inclusion/equivalence/isomorphisme, prefixe clos, classes de
  Myhill-Nerode, distinguabilite, minimalite, minimisation, renversement,
  concatenation, etoile, quotients gauche/droit, automate residuel et
  conversion par Arden.
- **NFA** : fermetures epsilon, trace, determinisation, suppression epsilon,
  renversement, operations de langages, quotients et universalite.
- **Conversions et sorties** : DFA/NFA/GNFA, elimination d'etats,
  expressions regulieres, DOT, SVG, PDF, PNG et TikZ.
- **Expressions regulieres** : AST immutable, analyse syntaxique, union,
  concatenation, etoile, `+`, `?`, epsilon, langage vide, simplification,
  derivees de Brzozowski, construction de Thompson et automate derive.
- **Equations et grammaires** : lemme d'Arden, systemes d'equations,
  conversions automates/grammaires regulieres, reconnaissance et arbres de
  derivation.
- **Algebre** : morphismes d'automates, monoide de transition et monoide
  syntactique.

### Verification

Dernieres verifications executees :

- `python -m pytest -q` : **28 tests passes** ;
- `python -m compileall -q automata_extensions tests` : succes ;
- installation editable avec le groupe de tests : succes ;
- import du package depuis un repertoire hors du depot : succes ;
- diagnostics Pylance sur le workspace : aucun diagnostic ;
- controle des docstrings de methodes, de la longueur des lignes Python et du
  diff Git : succes.

Le test suite couvre les fonctionnalites principales et plusieurs cas limites.
Elle ne constitue pas encore une matrice exhaustive pour chaque algorithme et
chaque categorie de cas demandee dans la section 4.4 du PDF.

### Fichiers importants

- `automata_extensions/fa/base.py` : classe commune et composition des mixins.
- `automata_extensions/fa/dfa.py` : algorithmes DFA et operations de langages.
- `automata_extensions/fa/nfa.py` : algorithmes NFA et epsilon.
- `automata_extensions/fa/mixins/analyse.py` : parcours et analyse de graphes.
- `automata_extensions/fa/mixins/conversions.py` : conversions entre automates.
- `automata_extensions/fa/mixins/visualisation.py` : DOT et exports graphiques.
- `automata_extensions/fa/mixins/grammaire.py` : grammaires regulieres et arbres.
- `automata_extensions/fa/algebra.py` : monoides.
- `automata_extensions/fa/morphisms.py` : morphismes.
- `automata_extensions/regex/regex.py` : AST, parseur, derivees et Thompson.
- `automata_extensions/regex/equations.py` : Arden et systemes d'equations.
- `tests/` : tests DFA, NFA, regex et algorithmes avances.
- `README.md` : notions, exemples, schema d'automate, complexites et commandes.
- `pyproject.toml` : dependance `automata-lib[visual]` et extra `test`.

Aucun fichier de la dependance n'a ete supprime ou modifie. Les modifications
du projet sont presentes dans le worktree et **n'ont pas ete commitees**.

## 3. Historique des decisions

1. Commencer par le noyau DFA/NFA : parcours, etats accessibles/coaccessibles,
   cycles et langage vide/infini.
2. Terminer le niveau 1 avec produits, relations de langages, minimisation,
   conversions et exports.
3. Continuer avec les derivees de regex, Thompson, quotients et Arden.
4. Ajouter les grammaires regulieres, arbres de derivation, morphismes et
   monoides pour couvrir les objectifs avances.
5. Garder l'architecture heritage + mixins recommandee par le PDF et privilegier
   les methodes existantes d'`automata-lib`.
6. Corriger les attentes de tests fragiles vis-a-vis de noms d'etats generes,
   l'import local de `ExtendedNFA` dans la conversion de grammaire, le calcul
   des predecesseurs d'etats cycliques et le rendu du langage vide `∅`.
7. Ajouter un extra `test` au packaging et documenter les trois groupes
   d'objectifs.
8. Le depot contenait un depot Git imbrique `Automata-lib-Extension/`. Son
   entree a ete retiree de l'index lors d'une etape precedente et son chemin
   est ignore ; le dossier n'a pas ete supprime.

## 4. Changements de comportement et dependances

- Les transformations d'automates construisent des resultats distincts et ne
  doivent pas modifier l'automate source.
- Les produits DFA exigent le meme alphabet ; les DFA partiels sont completes
  au besoin pour les operations qui le necessitent.
- Une transition epsilon NFA est representee par la chaine vide `""`.
- Le parseur `RegexExpression` interprete `ε` comme epsilon et `∅` comme
  langage vide. La sortie `∅` de ces conversions est a reparser avec
  `RegexExpression` ; `automata-lib` interprete ce caractere comme un symbole
  ordinaire.
- Les grammaires implementees sont lineaires a droite et regulieres ; ce n'est
  pas un analyseur general de grammaires hors-contexte.
- La dependance runtime est `automata-lib[visual]==9.2.0`. L'extra
  `.[test]` installe `pytest`.

## 5. Architecture actuelle

`ExtendedFA` assemble les mixins d'analyse, de conversion, de grammaire et de
visualisation avant la classe de base d'`automata-lib`. `ExtendedDFA` et
`ExtendedNFA` ajoutent les algorithmes propres a leur representation.
`ExtendedGNFA` sert principalement d'intermediaire pour l'elimination d'etats
et la conversion vers une expression reguliere.

Flux typiques :

1. `RegexExpression.to_nfa()` construit un NFA de Thompson.
2. `to_dfa()` determinise ce NFA ; `derivative_automaton()` construit
   separement un DFA par derivees de Brzozowski.
3. DFA/NFA peuvent etre convertis en GNFA puis en expression par elimination
   d'etats ; un DFA peut aussi etre traduit en systeme d'equations resolu avec
   Arden.
4. Un automate peut etre converti en grammaire reguliere ; la grammaire peut
   reconnaitre des mots, produire un arbre de derivation et se convertir en
   NFA.
5. Les morphismes, classes residuelles et monoides s'appuient sur les etats et
   transformations du DFA.

## 6. Differences avec la bibliotheque d'origine

- Ajout de classes d'extension et de mixins ; aucune modification des fichiers
  internes d'`automata-lib`.
- Ajout d'analyse de graphes, de transformations, de conversions, d'expressions
  regulieres, de grammaires et d'objets algebriques.
- Utilisation des fonctionnalites natives lorsqu'elles existent, notamment
  pour determiniser, completer, minimiser et visualiser.
- Ajout de tests, documentation de projet, extra de test et exemples.
- Le dossier imbrique `Automata-lib-Extension/` reste ignore afin d'eviter de
  l'ajouter par erreur comme sous-module ou gitlink.

## 7. Choix techniques importants

- Heritage et mixins plutot que monkey-patching.
- `frozenset` et structures immuables pour representer les ensembles d'etats,
  les classes et les arbres de regex.
- Retour d'un nouvel automate pour les transformations, afin de preserver la
  source.
- Construction de Thompson pour regex→NFA, sous-ensembles pour NFA→DFA,
  derivees pour l'automate de Brzozowski et Arden pour les systemes lineaires.
- Epsilon NFA notee `""`, selon `automata-lib`.
- Etats terminaux temporaires crees avec des objets uniques dans les
  conversions de grammaire, afin d'eviter les collisions de noms.
- Complexites exponentielles documentees pour la determinisation, la taille
  des expressions produites et l'enumeration de certains monoides.

## 8. Bugs connus, limites et dette technique

- Le nombre de tests est de 28 ; le PDF demande de couvrir pour chaque
  algorithme les cas nominaux, limites, automates vides/simples, etats
  inaccessibles, puits et composantes multiples. Cette matrice reste a
  completer.
- `RegexExpression` consomme des symboles unitaires (un caractere par symbole)
  et son alphabet/sa syntaxe ne couvre pas toutes les extensions propres au
  parseur regex d'`automata-lib`.
- La sortie du langage vide `∅` est compatible avec `RegexExpression`, mais
  pas directement avec `NFA.from_regex` d'`automata-lib`.
- La construction des monoides peut devenir tres volumineuse ; la
  determinisation et les expressions de sortie peuvent egalement croitre
  exponentiellement.
- `dfs_recursive()` et l'analyse recursive d'une grammaire peuvent atteindre
  la limite de recursion Python sur des entrees profondes.
- Les fonctions d'analyse communes ont ete concues pour DFA/NFA. GNFA est
  utilise comme representation de conversion et ne fournit pas toutes les
  analyses de graphe d'un DFA/NFA.
- Aucun pourcentage de couverture de code n'a ete mesure.

## 9. TODO priorises

### Critique avant remise

- Relancer `pytest` depuis l'environnement qui sera utilise pour la remise.
- Reviser le code et savoir expliquer les algorithmes principaux.
- Completer la matrice de tests du PDF pour les algorithmes prioritaires,
  notamment automates vides, un seul etat, etats inaccessibles, etats puits et
  plusieurs composantes.
- Relire ce compte rendu et l'adapter si l'enseignant exige un format de
  remise particulier.

### Important

- Ajouter des tests de proprietes/exhaustifs courts pour comparer les
  conversions regex, DFA, NFA et grammaire sur de petits alphabets.
- Ajouter des cas de morphismes non injectifs et de monoides avec plusieurs
  generateurs.
- Tester l'ecriture des exports graphiques vers un chemin sur disque.

### Ameliorations

- Considerer une prise en charge plus riche des symboles regex si le cours
  l'exige.
- Ajouter des mesures de couverture et une configuration de lint si elles sont
  attendues par l'enseignant.

## 10. Contexte implicite pour les prochaines etapes

- L'utilisateur souhaite une aide en francais, avec des explications assez
  simples pour comprendre les notions et pouvoir presenter le travail.
- Il avait peu de temps et a demande la realisation des fonctions du sujet,
  mais la preparation orale et la comprehension personnelle restent
  importantes.
- Ne pas supprimer le dossier Git imbrique ignore, ni faire de reset Git ou de
  commit sans demande explicite.
- Le chemin de travail contient des espaces ; utiliser des chemins Windows
  dans le terminal.

## 11. Guide de reprise

1. Lire ce fichier et `README.md`.
2. Lancer `python -m pip install -e ".[test]"`, puis `python -m pytest -q`.
3. Pour les algorithmes, commencer par `mixins/analyse.py`, `fa/dfa.py` et
   `fa/nfa.py`.
4. Pour le niveau regex, lire `regex/regex.py`, puis `regex/equations.py`.
5. Pour le niveau grammaires/algebre, lire `mixins/grammaire.py`,
   `fa/morphisms.py` et `fa/algebra.py`.
6. En premier travail sur la dette, ajouter des tests limites en conservant
   l'immuabilite des automates et la compatibilite `automata-lib`.

## 12. Glossaire

- **DFA / AFD** : automate fini deterministe.
- **NFA / AFN** : automate fini non deterministe ; peut contenir des transitions
  epsilon.
- **GNFA / AFEND** : automate fini generalise avec des expressions sur les
  transitions, utilise pour l'elimination d'etats.
- **Accessible** : atteignable depuis l'etat initial.
- **Coaccessible** : permet d'atteindre un etat final.
- **Utile** : a la fois accessible et coaccessible.
- **Fermeture epsilon** : etats atteignables sans consommer de symbole.
- **Quotient gauche** : mots `v` tels que `prefixe.v` appartient au langage.
- **Quotient droit** : mots `u` tels que `u.suffixe` appartient au langage.
- **Derivee de Brzozowski** : expression du langage restant apres lecture d'un
  symbole.
- **Lemme d'Arden** : resout `X = A X | B` par `X = A* B` pour la solution
  minimale ; l'unicite requiert `epsilon` absent de `A`.
- **Monoide syntactique** : transformations des etats distinguables induites
  par les mots du langage.
