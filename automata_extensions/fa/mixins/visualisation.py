class VisualisationMixin:
    """Export des automates avec Graphviz et TikZ."""

    def graph(self):
        """
        Construit le graphe Graphviz de l'automate.

        Returns
        -------
        pygraphviz.AGraph
            Graphe oriente.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return self.show_diagram()

    def dot(self) -> str:
        """
        Retourne la description DOT de l'automate.

        Returns
        -------
        str
            Description utilisable par Graphviz.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return self.graph().string()

    def _render(self, output_format, path=None):
        """Render the graph to bytes or write it to ``path``."""
        graph = self.graph()
        if path is None:
            return graph.draw(format=output_format)
        graph.draw(path=path, format=output_format)
        return path

    def svg(self, path=None):
        """
        Exporte l'automate au format SVG.

        Si ``path`` est omis, retourne les donnees SVG sous forme d'octets.
        """
        return self._render("svg", path)

    def pdf(self, path=None):
        """
        Exporte l'automate au format PDF.

        Si ``path`` est omis, retourne les donnees PDF sous forme d'octets.
        """
        return self._render("pdf", path)

    def png(self, path=None):
        """
        Exporte l'automate au format PNG.

        Si ``path`` est omis, retourne les donnees PNG sous forme d'octets.
        """
        return self._render("png", path)

    def tikz(self) -> str:
        """
        Genere une representation TikZ autonome du graphe d'etats.

        Returns
        -------
        str
            Code a placer dans un document LaTeX avec la bibliotheque automata.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        states = list(self.states)
        node_names = {state: f"q{index}" for index, state in enumerate(states)}
        final_states = (
            self.final_states
            if hasattr(self, "final_states")
            else {self.final_state}
        )
        lines = [
            (
                r"\begin{tikzpicture}"
                r"[->,>=stealth',shorten >=1pt,auto,node distance=2cm,"
                r"on grid,semithick]"
            ),
            r"\tikzstyle{every state}=[draw=black,text=black]",
        ]
        for index, state in enumerate(states):
            options = ["state"]
            if state == self.initial_state:
                options.append("initial")
            if state in final_states:
                options.append("accepting")
            label = self._escape_tikz(str(state))
            lines.append(
                f"\\node[{','.join(options)}] ({node_names[state]}) "
                f"at ({3 * index},0) {{{label}}};"
            )

        for source, target, label in self._tikz_edges():
            lines.append(
                f"\\path ({node_names[source]}) edge node "
                f"{{{self._escape_tikz(label)}}} ({node_names[target]});"
            )
        lines.append(r"\end{tikzpicture}")
        return "\n".join(lines)

    def _tikz_edges(self):
        """Yield each transition as source, target, and display label."""
        if hasattr(self, "final_state"):
            for source, transitions in self.transitions.items():
                for target, label in transitions.items():
                    if label is not None:
                        yield source, target, label or r"\epsilon"
            return

        for source, transitions in self.transitions.items():
            for symbol, destinations in transitions.items():
                if isinstance(destinations, str):
                    destinations = {destinations}
                for target in destinations:
                    yield source, target, symbol or r"\epsilon"

    @staticmethod
    def _escape_tikz(value):
        """Escape a state name or transition label for TikZ."""
        if value == r"\epsilon":
            return r"$\epsilon$"
        return (
            str(value)
            .replace("\\", r"\textbackslash{}")
            .replace("_", r"\_")
            .replace("%", r"\%")
            .replace("&", r"\&")
            .replace("#", r"\#")
            .replace("{", r"\{")
            .replace("}", r"\}")
        )
