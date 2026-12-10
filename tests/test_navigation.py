from pathlib import Path

import pytest

from te_framework import CustomPaths
from te_plg_framework_navigation import (
    __version__,
    NavigationConfig,
    NavigationGroup,
    NavigationPage,
    navigation_wrapper_path,
)
from te_plg_framework_navigation.navigation import resolve_navigation


def test_package_version_is_exported_and_matches_metadata():
    from importlib.metadata import version

    assert __version__ == version("te-plg-framework-navigation")


@pytest.mark.parametrize("explicit", [False, True])
def test_home_resolution_and_relative_pages(tmp_path: Path, explicit: bool):
    main = tmp_path / "main.py"
    qml = tmp_path / "qml"
    qml.mkdir()
    home = (tmp_path / "custom" / "Other.qml") if explicit else qml / "Alternative.qml"
    home.parent.mkdir(exist_ok=True)
    home.touch()
    page = home.parent / "nested" / "Page.qml"
    page.parent.mkdir()
    page.touch()
    paths = CustomPaths(
        main,
        custom_qmlcontent_name="Alternative",
        custom_qmlcontent_path=home if explicit else None,
        custom_qmlcontent_wrapper_path=navigation_wrapper_path(),
        enable_windowicon=False,
        enable_projectlogo=False,
    )
    tree = resolve_navigation(
        NavigationConfig(
            orientation="vertical",
            items=[
                NavigationGroup(
                    "group",
                    "Group",
                    [NavigationPage("page", "Page", "nested/Page.qml")],
                )
            ],
        ),
        paths.custom_qmlcontent_path,
    )
    assert tree["orientation"] == "vertical"
    assert tree["items"][0]["source"] == home.as_uri()
    assert tree["items"][1]["items"][0]["source"] == page.as_uri()


def test_wrapper_is_optional_and_missing_wrapper_fails(tmp_path: Path):
    paths = CustomPaths(
        tmp_path / "main.py",
        enable_windowicon=False,
        enable_projectlogo=False,
    )
    assert paths.custom_qmlcontent_wrapper_path is None
    with pytest.raises(FileNotFoundError, match="wrapper"):
        CustomPaths(
            tmp_path / "main.py",
            custom_qmlcontent_wrapper_path=tmp_path / "missing.qml",
            enable_windowicon=False,
            enable_projectlogo=False,
        )


@pytest.mark.parametrize(
    "config,exception",
    [
        (
            NavigationConfig(items=[NavigationPage("home", "Page", "page.qml")]),
            ValueError,
        ),
        (
            NavigationConfig(items=[NavigationPage("root", "Page", "page.qml")]),
            ValueError,
        ),
        (NavigationConfig(items=[NavigationGroup("x", "Group", [])]), ValueError),
        (NavigationConfig(items=[], orientation="diagonal"), ValueError),
        (
            NavigationConfig(items=[NavigationPage("x", "Page", "missing.qml")]),
            FileNotFoundError,
        ),
        (
            NavigationConfig(
                items=[
                    NavigationGroup(
                        "same", "Group", [NavigationGroup("same", "Nested", [])]
                    )
                ]
            ),
            ValueError,
        ),
    ],
)
def test_invalid_config_is_reported(tmp_path: Path, config, exception):
    with pytest.raises(exception):
        resolve_navigation(config, tmp_path / "Home.qml")
