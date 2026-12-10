"""Optional nested page navigation for te-framework."""

from .navigation import (
    NavigationConfig,
    NavigationGroup,
    NavigationPage,
    navigation_model_definition,
    navigation_wrapper_path,
)
from .version import __version__

__all__ = [
    "__version__",
    "NavigationConfig",
    "NavigationGroup",
    "NavigationPage",
    "navigation_model_definition",
    "navigation_wrapper_path",
]
