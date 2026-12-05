from automata.fa.fa import FA

from .mixins.analyse import AnalyseMixin
from .mixins.conversions import ConversionMixin
from .mixins.grammaire import GrammaireMixin
from .mixins.visualisation import VisualisationMixin


class ExtendedFA(
    AnalyseMixin,
    ConversionMixin,
    GrammaireMixin,
    VisualisationMixin,
    FA,
):
    """Couche commune aux automates finis (DFA, NFA, GNFA)."""