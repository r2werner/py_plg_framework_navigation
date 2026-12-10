"""Navigation configuration and framework view model."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Sequence

from te_framework.core.model_definition import ModelDefinition
from te_framework.core.qview_model_base import QViewModelBase
from te_framework.pyside import QtCore

Orientation = Literal["horizontal", "vertical"]


@dataclass(frozen=True)
class NavigationPage:
    id: str
    title: str
    path: str | Path


@dataclass(frozen=True)
class NavigationGroup:
    id: str
    title: str
    items: Sequence["NavigationPage | NavigationGroup"]
    orientation: Orientation = "horizontal"


@dataclass(frozen=True)
class NavigationConfig:
    items: Sequence[NavigationPage | NavigationGroup]
    orientation: Orientation = "horizontal"
    home_title: str = "Home"


def navigation_wrapper_path() -> Path:
    """Return the component to configure as the framework content wrapper."""
    return Path(__file__).parent.joinpath("qml", "Navigation.qml").resolve()


def resolve_navigation(config: NavigationConfig, home: Path) -> dict:
    """Resolve and validate the tree relative to the actual home component."""
    seen = {"home", "root"}

    def orientation(value: str) -> str:
        if value not in ("horizontal", "vertical"):
            raise ValueError(f"Invalid navigation orientation: {value!r}")
        return value

    def convert(item: NavigationPage | NavigationGroup) -> dict:
        if not isinstance(item, (NavigationPage, NavigationGroup)):
            raise TypeError(f"Invalid navigation item: {item!r}")
        if not item.id or item.id != item.id.strip() or item.id in seen:
            raise ValueError(f"Invalid or duplicate navigation id: {item.id!r}")
        if not item.title.strip():
            raise ValueError(f"Empty navigation title for {item.id!r}")
        seen.add(item.id)
        if isinstance(item, NavigationPage):
            path = Path(item.path)
            path = (home.parent / path).resolve()
            if not path.is_file():
                raise FileNotFoundError(
                    f"Navigation page {item.id!r} not found: {path}"
                )
            return {"id": item.id, "title": item.title, "source": path.as_uri()}
        if not item.items:
            raise ValueError(f"Navigation group {item.id!r} must contain an item")
        return {
            "id": item.id,
            "title": item.title,
            "orientation": orientation(item.orientation),
            "items": [convert(child) for child in item.items],
        }

    if not config.home_title.strip():
        raise ValueError("Home title must not be empty")
    return {
        "id": "root",
        "orientation": orientation(config.orientation),
        "items": [
            {
                "id": "home",
                "title": config.home_title,
                "source": home.resolve().as_uri(),
            },
            *[convert(item) for item in config.items],
        ],
    }


class NavigationViewModel(QViewModelBase):
    def __init__(self, config: NavigationConfig, **kwargs) -> None:
        super().__init__(**kwargs)
        home = self.internal_data.core.custom_paths.custom_qmlcontent_path
        self._tree = resolve_navigation(config, home)

    def _get_tree(self) -> dict:
        return self._tree

    # PySide's type stub requires the otherwise optional positional arguments.
    tree = QtCore.Property(dict, _get_tree, None, None, "", constant=True)


def navigation_model_definition(config: NavigationConfig) -> ModelDefinition:
    """Create the model definition required by the navigation wrapper."""
    return ModelDefinition("vmNavigation", NavigationViewModel, config)
