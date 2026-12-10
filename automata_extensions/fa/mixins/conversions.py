class ConversionMixin:
    """Conversions entre representations des automates finis."""

    def to_nfa(self):
        """
        Retourne un NFA equivalent.

        Returns
        -------
        ExtendedNFA
            Copie du NFA ou conversion du DFA.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        from ..dfa import ExtendedDFA
        from ..nfa import ExtendedNFA

        if isinstance(self, ExtendedNFA):
            return self.copy()
        if isinstance(self, ExtendedDFA):
            return ExtendedNFA.from_dfa(self)
        raise TypeError("Conversion to NFA is supported for DFA and NFA")

    def to_dfa(self):
        """
        Retourne un DFA equivalent.

        Returns
        -------
        ExtendedDFA
            Copie du DFA ou determinisation du NFA.

        Complexity
        ----------
        O(2^|Q| * |Sigma|)
        """
        from ..dfa import ExtendedDFA
        from ..nfa import ExtendedNFA

        if isinstance(self, ExtendedDFA):
            return self.copy()
        if isinstance(self, ExtendedNFA):
            return self.determinize()
        raise TypeError("Conversion to DFA is supported for DFA and NFA")

    def to_gnfa(self):
        """
        Retourne un GNFA equivalent, normalise pour l'elimination d'etats.

        Returns
        -------
        GNFA
            Automate generalise equivalent.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        from ..dfa import ExtendedDFA
        from ..gnfa import ExtendedGNFA
        from ..nfa import ExtendedNFA

        if isinstance(self, ExtendedGNFA):
            return self.copy()
        if isinstance(self, (ExtendedDFA, ExtendedNFA)):
            return ExtendedGNFA.from_nfa(self.to_nfa())
        raise TypeError("Conversion to GNFA is supported for DFA and NFA")

    def to_regex(self) -> str:
        """
        Convertit un DFA ou un NFA en expression reguliere par elimination d'etats.

        Returns
        -------
        str
            Expression reguliere equivalente.

        Complexity
        ----------
        O(|Q|^3) operations symboliques dans le pire cas.
        """
        from automata.fa.gnfa import GNFA

        expression = GNFA.to_regex(self.to_gnfa())
        return "∅" if expression is None else expression

    def to_regex_arden(self) -> str:
        """
        Convertit un automate fini en expression par systeme d'equations.

        Returns
        -------
        str
            Expression reguliere equivalente obtenue avec Arden.
        """
        from ..dfa import ExtendedDFA
        from ..nfa import ExtendedNFA

        if isinstance(self, ExtendedDFA):
            return self.to_regex_arden()
        if isinstance(self, ExtendedNFA):
            return self.determinize().to_regex_arden()
        raise TypeError("Arden conversion is supported for DFA and NFA")
