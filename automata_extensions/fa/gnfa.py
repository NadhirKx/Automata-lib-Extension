from automata.fa.gnfa import GNFA

from .base import ExtendedFA


class ExtendedGNFA(ExtendedFA, GNFA):
    """GNFA enrichi des algorithmes de ExtendedFA."""