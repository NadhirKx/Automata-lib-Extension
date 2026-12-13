"""Generate the French, runnable API guide as a PDF."""

from __future__ import annotations

import argparse
import ast
import contextlib
import io
from pathlib import Path
from xml.sax.saxutils import escape

import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "documentation-api.pdf"

API_SECTIONS = (
    (
        "Automates finis : analyse commune",
        "ExtendedFA, heritee par ExtendedDFA et ExtendedNFA",
        (
            "bfs", "dfs_iterative", "dfs_recursive", "accessible_states",
            "is_accessible", "reachable_states", "predecessors",
            "direct_predecessors", "coaccessible_states", "is_coaccessible",
            "useful_states", "is_empty", "is_finite",
            "strongly_connected_components", "has_cycle", "has_cycle_from",
            "is_trim", "trim", "induced_subautomaton",
        ),
    ),
    (
        "Conversions et visualisation",
        "Methodes ajoutees a ExtendedDFA et ExtendedNFA",
        (
            "to_nfa", "to_dfa", "to_gnfa", "to_regex", "to_regex_arden",
            "to_grammar", "to_regular_grammar", "graph", "dot", "svg", "pdf",
            "png", "tikz",
        ),
    ),
    (
        "Automates deterministes",
        "ExtendedDFA",
        (
            "is_complete", "complete", "trace_input", "is_deterministic",
            "is_universal", "product", "intersection", "union", "difference",
            "is_subset", "is_equivalent", "is_isomorphic", "is_prefix_closed",
            "largest_prefix_closed_subautomaton", "equivalence_classes",
            "distinguishable_states", "is_minimal", "minimize", "reverse",
            "concatenate", "kleene_star", "star", "left_quotient",
            "right_quotient", "brzozowski_minimize", "brzozowski_automaton",
            "to_regex_arden", "residual_automaton", "myhill_nerode_classes",
            "syntactic_monoid", "transition_monoid",
        ),
    ),
    (
        "Automates non deterministes",
        "ExtendedNFA",
        (
            "is_deterministic", "epsilon_closure", "trace_input",
            "determinize", "to_dfa", "concatenate", "concat", "union",
            "intersection", "difference", "kleene_star", "star",
            "left_quotient", "right_quotient", "remove_epsilon",
            "is_universal",
        ),
    ),
    (
        "Expressions regulieres",
        "RegexExpression (alias public ExtendedRegex)",
        (
            "input_symbols", "nullable", "derivative", "simplify", "union",
            "concatenate", "star", "to_nfa", "to_dfa",
            "derivative_automaton", "__str__", "__repr__", "__hash__",
            "__eq__", "__or__", "__add__", "__mul__",
        ),
    ),
    (
        "Grammaires regulieres",
        "RegularProduction, ParseTree, RegularGrammar",
        (
            "RegularProduction(...)", "ParseTree.yield_word",
            "RegularGrammar.parse", "RegularGrammar.accepts",
            "RegularGrammar.leftmost_derivation",
            "RegularGrammar.rightmost_derivation", "RegularGrammar.to_nfa",
            "RegularGrammar.__repr__",
            "ExtendedDFA.to_grammar", "ExtendedDFA.to_regular_grammar",
        ),
    ),
    (
        "Morphismes d'automates",
        "AutomatonMorphism et ExtendedFA.morphism_to",
        ("AutomatonMorphism.is_valid", "AutomatonMorphism.apply", "morphism_to"),
    ),
    (
        "Equations regulieres",
        "arden et RegularEquationSystem",
        (
            "arden", "RegularEquationSystem.from_dfa",
            "RegularEquationSystem.solve", "RegularEquationSystem.solve_all",
        ),
    ),
    (
        "Monoides",
        "TransitionMonoid et SyntacticMonoid",
        (
            "TransitionMonoid.from_dfa", "TransitionMonoid.multiply",
            "TransitionMonoid.apply", "TransitionMonoid.order",
            "TransitionMonoid.__len__", "SyntacticMonoid.from_dfa",
        ),
    ),
)

EXAMPLES = (
    (
        "1. Construire un AFD et analyser son graphe",
        """from automata_extensions.fa import ExtendedDFA

dfa = ExtendedDFA(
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

print(dfa.bfs(), dfa.dfs_iterative(), dfa.dfs_recursive())
print(dfa.accessible_states(), dfa.is_accessible("q1"))
print(dfa.reachable_states("q0"))
print(dfa.predecessors("q1"), dfa.direct_predecessors("q1"))
print(dfa.coaccessible_states(), dfa.is_coaccessible("dead"))
print(dfa.useful_states(), dfa.is_empty(), dfa.is_finite())
print(dfa.strongly_connected_components())
print(dfa.has_cycle(), dfa.has_cycle_from("q0"))
print(dfa.is_trim(), dfa.trim().states)
print(dfa.induced_subautomaton({"q0", "q1"}).states)
""",
    ),
    (
        "2. Operations AFD, conversions et exports",
        """from automata_extensions.fa import ExtendedDFA

dfa = ExtendedDFA(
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
other = dfa.copy()

print(dfa.is_complete(), dfa.complete().is_complete())
print(dfa.trace_input("aa"), dfa.is_deterministic(), dfa.is_universal())
print(dfa.product(other).states)
print(dfa.intersection(other).states, dfa.union(other).states)
print(dfa.difference(other).final_states)
print(dfa.is_subset(other), dfa.is_equivalent(other))
print(dfa.is_isomorphic(other), dfa.is_prefix_closed())
print(dfa.largest_prefix_closed_subautomaton().states)
print(dfa.equivalence_classes(), dfa.distinguishable_states())
print(dfa.is_minimal(), dfa.minimize().states)
print(dfa.reverse().states)
print(dfa.concatenate(other).states)
print(dfa.kleene_star().states, dfa.star().states)
print(dfa.left_quotient("a").initial_state)
print(dfa.right_quotient("a").final_states)
print(dfa.brzozowski_minimize().states)
print(dfa.brzozowski_automaton().states)
print(dfa.to_regex_arden())
print(dfa.residual_automaton().states)
print(dfa.myhill_nerode_classes())
print(dfa.syntactic_monoid().order, dfa.transition_monoid().order)

nfa = dfa.to_nfa()
print(nfa.to_dfa().states, dfa.to_gnfa().states)
print(dfa.to_regex(), dfa.to_grammar(), dfa.to_regular_grammar())
print(dfa.dot())
print(len(dfa.graph().string()), len(dfa.svg()), len(dfa.pdf()), len(dfa.png()))
print(dfa.tikz()[:40])
""",
    ),
    (
        "3. AFN avec transition epsilon",
        """from automata_extensions.fa import ExtendedNFA

nfa = ExtendedNFA(
    states={"s", "m", "f"},
    input_symbols={"a", "b"},
    transitions={
        "s": {"": {"m"}},
        "m": {"a": {"m", "f"}},
        "f": {"b": {"f"}},
    },
    initial_state="s",
    final_states={"f"},
)

print(nfa.is_deterministic())
print(nfa.epsilon_closure("s"))
print(nfa.trace_input("ab"))
print(nfa.determinize().states, nfa.to_dfa().states)
print(nfa.concatenate(nfa).states, nfa.concat(nfa).states)
print(nfa.union(nfa).states, nfa.intersection(nfa).states)
print(nfa.difference(nfa).states)
print(nfa.kleene_star().states, nfa.star().states)
print(nfa.left_quotient("a").states, nfa.right_quotient("a").states)
print(nfa.remove_epsilon().transitions)
print(nfa.is_universal())
""",
    ),
    (
        "4. Expressions regulieres et derivees",
        """from automata_extensions.regex import ExtendedRegex, RegexExpression

regex = RegexExpression("(a|b)*abb")
print(regex.input_symbols, regex.nullable())
print(regex.derivative("a"), regex.simplify())
print(regex.union(RegexExpression("a")))
print(regex.concatenate(RegexExpression("a")))
print(regex.star())
print(regex.to_nfa().accepts_input("aabb"))
print(regex.to_dfa().accepts_input("aabb"))
print(regex.derivative_automaton().accepts_input("aabb"))
print(str(regex), repr(regex), hash(regex))
print(regex == RegexExpression("(a|b)*abb"))
print(regex | RegexExpression("a"))
print(regex + RegexExpression("b"))
print(regex * RegexExpression("b"))
print(ExtendedRegex("a").to_dfa().accepts_input("a"))
""",
    ),
    (
        "5. Grammaire reguliere et arbre de derivation",
        """from automata_extensions.fa import ExtendedDFA, ParseTree
from automata_extensions.fa import RegularGrammar, RegularProduction

grammar = RegularGrammar(
    nonterminals={"S", "A"},
    terminals={"a", "b"},
    productions={
        "S": {RegularProduction("a", "A")},
        "A": {RegularProduction(), RegularProduction("b", None)},
    },
    start_symbol="S",
)

tree = grammar.parse("ab")
print(grammar.accepts("ab"), tree.yield_word())
print(grammar.leftmost_derivation("ab"))
print(grammar.rightmost_derivation("ab"))
print(grammar.to_nfa().accepts_input("ab"))
print(repr(grammar))
print(RegularProduction("a", "A"))
print(ParseTree("S", (ParseTree("a", is_terminal=True),)).yield_word())

dfa = ExtendedDFA(
    states={"q0", "q1"},
    input_symbols={"a"},
    transitions={"q0": {"a": "q1"}, "q1": {"a": "q1"}},
    initial_state="q0",
    final_states={"q1"},
)
print(dfa.to_grammar().accepts("a"))
print(dfa.to_regular_grammar().accepts("aa"))
""",
    ),
    (
        "6. Morphisme d'automates",
        """from automata_extensions.fa import AutomatonMorphism, ExtendedDFA

source = ExtendedDFA(
    states={"s", "f"},
    input_symbols={"a"},
    transitions={"s": {"a": "f"}, "f": {"a": "f"}},
    initial_state="s",
    final_states={"f"},
)
mapping = {"s": "s", "f": "f"}
morphism = AutomatonMorphism(source, source, mapping)
print(morphism.is_valid(), morphism.apply("f"))
print(source.morphism_to(source, mapping).is_valid())
""",
    ),
    (
        "7. Lemme d'Arden et systeme d'equations",
        """from automata_extensions.fa import ExtendedDFA
from automata_extensions.regex import RegexExpression, RegularEquationSystem
from automata_extensions.regex import arden

print(arden(RegexExpression("a"), RegexExpression("b")))

system = RegularEquationSystem(
    states={"X"},
    coefficients={("X", "X"): RegexExpression("a")},
    constants={"X": RegexExpression("b")},
)
print(system.solve("X"), system.solve_all())

dfa = ExtendedDFA(
    states={"s", "f"},
    input_symbols={"a"},
    transitions={"s": {"a": "f"}, "f": {"a": "f"}},
    initial_state="s",
    final_states={"f"},
)
from_dfa = RegularEquationSystem.from_dfa(dfa)
print(from_dfa.solve("s"))
""",
    ),
    (
        "8. Monoides de transitions et syntactique",
        """from automata_extensions.fa import ExtendedDFA
from automata_extensions.fa import SyntacticMonoid, TransitionMonoid

dfa = ExtendedDFA(
    states={"s", "f"},
    input_symbols={"a"},
    transitions={"s": {"a": "f"}, "f": {"a": "f"}},
    initial_state="s",
    final_states={"f"},
)
monoid = TransitionMonoid.from_dfa(dfa)
identity = monoid.identity
product = monoid.multiply(identity, identity)
print(monoid.order, len(monoid), monoid.apply(product, "s"))
print(SyntacticMonoid.from_dfa(dfa).order)
print(dfa.transition_monoid().order, dfa.syntactic_monoid().order)
""",
    ),
)


def register_fonts() -> None:
    font_dir = Path(reportlab.__file__).resolve().parent / "fonts"
    pdfmetrics.registerFont(TTFont("Vera", str(font_dir / "Vera.ttf")))
    pdfmetrics.registerFont(TTFont("Vera-Bold", str(font_dir / "VeraBd.ttf")))
    pdfmetrics.registerFontFamily(
        "Vera",
        normal="Vera",
        bold="Vera-Bold",
        italic="Vera",
        boldItalic="Vera-Bold",
    )


def check_examples() -> None:
    for title, source in EXAMPLES:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(source, title, "exec"), {})
    print(f"{len(EXAMPLES)} exemples executes sans erreur.")


def source_summaries() -> dict[str, str]:
    summaries = {}
    source_root = ROOT / "automata_extensions"
    for source_path in sorted(source_root.rglob("*.py")):
        tree = ast.parse(source_path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name.startswith("_") and not (
                    node.name.startswith("__") and node.name.endswith("__")
                ):
                    continue
                docstring = ast.get_docstring(node)
                if docstring:
                    summaries[node.name] = docstring.splitlines()[0].strip()
    return summaries


def build_pdf() -> None:
    register_fonts()
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="TitleFR",
            parent=styles["Title"],
            fontName="Vera-Bold",
            fontSize=22,
            leading=28,
            textColor=colors.HexColor("#183153"),
            alignment=TA_CENTER,
            spaceAfter=12,
        )
    )
    styles.add(
        ParagraphStyle(
            name="HeadingFR",
            parent=styles["Heading2"],
            fontName="Vera-Bold",
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#176b87"),
            spaceBefore=12,
            spaceAfter=5,
            keepWithNext=True,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodyFR",
            parent=styles["BodyText"],
            fontName="Vera",
            fontSize=9,
            leading=13,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CodeFR",
            fontName="Courier",
            fontSize=6.7,
            leading=8.5,
            leftIndent=5,
            rightIndent=5,
            borderWidth=0.4,
            borderColor=colors.HexColor("#ccd5df"),
            borderPadding=6,
            backColor=colors.HexColor("#f4f7fa"),
            spaceBefore=3,
            spaceAfter=9,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SmallFR",
            parent=styles["BodyText"],
            fontName="Vera",
            fontSize=8,
            leading=11,
            textColor=colors.HexColor("#506070"),
            spaceAfter=5,
        )
    )
    styles.add(
        ParagraphStyle(
            name="ApiItemFR",
            parent=styles["BodyText"],
            fontName="Vera",
            fontSize=7.6,
            leading=10,
            leftIndent=8,
            spaceAfter=2,
        )
    )

    def page_footer(canvas, document) -> None:
        canvas.saveState()
        canvas.setFont("Vera", 8)
        canvas.setFillColor(colors.HexColor("#687786"))
        canvas.drawString(20 * mm, 12 * mm, "Automata-lib-Extension | Guide API")
        canvas.drawRightString(190 * mm, 12 * mm, f"Page {document.page}")
        canvas.restoreState()

    story = [
        Spacer(1, 15 * mm),
        Paragraph("Documentation complete de l'API", styles["TitleFR"]),
        Paragraph("Automata-lib-Extension", styles["HeadingFR"]),
        Paragraph(
            "Référence des classes et méthodes publiques ajoutées au paquet "
            "<font name='Courier'>automata_extensions</font>. Chaque bloc "
            "de code ci-dessous est autonome : copiez-le dans un fichier "
            "Python, puis exécutez-le depuis un environnement où le projet "
            "est installé.",
            styles["BodyFR"],
        ),
        Paragraph(
            "Cette extension cible Python 3.10+ et "
            "<font name='Courier'>automata-lib==9.2.0</font>. "
            "Elle ajoute les fonctionnalités présentées ici et réutilise "
            "les opérations natives d'automata-lib. Les méthodes privées "
            "(noms commençant par _) et les API héritées non modifiées ne "
            "sont pas des points d'entrée publics de cette extension.",
            styles["BodyFR"],
        ),
        Paragraph("Installation rapide", styles["HeadingFR"]),
        Preformatted(
            "python -m pip install -r requirements.txt\n"
            "python -m pip install -e .",
            styles["CodeFR"],
        ),
        Paragraph(
            "Pour la visualisation graphique, l'extra visual d'automata-lib "
            "est inclus dans les dépendances. Les exports utilisent Graphviz.",
            styles["SmallFR"],
        ),
        Paragraph("Index de l'API publique", styles["HeadingFR"]),
    ]

    summaries = source_summaries()
    for title, owner, members in API_SECTIONS:
        story.append(Paragraph(escape(title), styles["HeadingFR"]))
        story.append(Paragraph(f"<b>{escape(owner)}</b>", styles["SmallFR"]))
        for member in members:
            method_name = member.split("(", 1)[0].rsplit(".", 1)[-1]
            summary = summaries.get(method_name, "Point d'entrée de cette API.")
            story.append(
                Paragraph(
                    f"<font name='Courier'>{escape(member)}</font> — "
                    f"{escape(summary)}",
                    styles["ApiItemFR"],
                )
            )

    story.append(PageBreak())
    story.append(Paragraph("Exemples minimaux exécutables", styles["TitleFR"]))
    story.append(
        Paragraph(
            "Chaque exemple est indépendant des autres. Les sorties sont "
            "volontairement laissées simples afin de faciliter leur "
            "adaptation dans un notebook ou un script.",
            styles["BodyFR"],
        )
    )
    for title, source in EXAMPLES:
        story.append(
            KeepTogether(
                [
                    Paragraph(escape(title), styles["HeadingFR"]),
                    Preformatted(source.rstrip(), styles["CodeFR"]),
                ]
            )
        )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
        title="Documentation API - Automata-lib-Extension",
        author="Nadhir Kehili",
        subject="Référence exhaustive et exemples exécutables",
    )
    document.build(story, onFirstPage=page_footer, onLaterPages=page_footer)
    print(f"PDF généré : {OUTPUT}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-examples",
        action="store_true",
        help="execute all code examples instead of generating the PDF",
    )
    arguments = parser.parse_args()
    if arguments.check_examples:
        check_examples()
    else:
        build_pdf()


if __name__ == "__main__":
    main()
