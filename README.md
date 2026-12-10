# TE Framework Navigation

Optional, configuration-driven QML navigation for te-framework. The framework
content wrapper support on the `feature/navigation` branch is required.

For local development, install this project into the application's environment:

```console
python -m pip install -e ../py_plg_framework_navigation
```

```python
from te_framework import CustomPaths, GuiApi
from te_plg_framework_navigation import (
    NavigationConfig, NavigationGroup, NavigationPage,
    navigation_model_definition, navigation_wrapper_path,
)

navigation = NavigationConfig(items=[
    NavigationGroup("reports", "Reports", orientation="vertical", items=[
        NavigationPage("overview", "Overview", "pages/Overview.qml"),
        NavigationPage("details", "Details", "pages/Details.qml"),
    ]),
])
paths = CustomPaths(
    __file__,
    custom_qmlcontent_name="Home",
    custom_qmlcontent_wrapper_path=navigation_wrapper_path(),
)
gui = GuiApi(
    custom_paths=paths,
    model_definitions=[navigation_model_definition(navigation)],
)
gui.start()
```

Both the wrapper and the model definition are required when enabling navigation.
The existing resolved custom content is automatically the first Home page.
Additional QML paths are relative to the resolved Home file, or may be absolute.
Groups can be nested and have independent horizontal or vertical tab bars.
IDs must be unique; `home` and `root` are reserved. The first item is selected initially.
Visited pages remain instantiated until the application closes. The tree is
fixed at startup; runtime changes and persistent tab selection are not supported.
Page state is kept in memory only and is not restored after an application restart.

See the template's `samples/navigation_studio` for a complete example.
