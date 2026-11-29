"""Policies: from the observation space to the action space."""

from .abstract_policy import AbstractPolicy
from .q_tabular_policy import QTabularPolicy
from .random_policy import RandomPolicy

POLICIES = {"random": RandomPolicy, "q_tabular": QTabularPolicy}

try:  # the deep policy requires PyTorch
    from .q_deep_policy import QDeepPolicy

    POLICIES["q_deep"] = QDeepPolicy
except ImportError:
    pass

__all__ = [
    "POLICIES",
    "AbstractPolicy",
    "QDeepPolicy",
    "QTabularPolicy",
    "RandomPolicy",
]
