import os

from ok.util.GlobalConfig import (
    CREATE_DESKTOP_SHORTCUT,
    CREATE_START_MENU_SHORTCUT,
    create_basic_options,
    is_portable_install,
)

from cloud.launcher import WindowChoiceApp
from src.config import config


def main(*, debug=False, cloud_profile=None):
    import pyappify

    launch_config = config.copy()
    launch_config["onetime_tasks"] = [
        ["cloud.window_route", name] if name == "SuperQueueTask" else [module, name]
        for module, name in config["onetime_tasks"]
    ]
    if cloud_profile is not None:
        launch_config["config_folder"] = "configs/cloud"
        launch_config.pop("child_session", None)
    if debug:
        launch_config["debug"] = True

    # The 7z snapshot and source tree have no bundled updater. Keep both free of shortcut and update hooks.
    if not pyappify.pyappify_version and not pyappify.is_package_install():
        os.environ.setdefault("OK_DISABLE_PYAPPIFY", "1")

    # PyAppify 2 direct EXE and CMD launches use the archive marker instead of PYAPPIFY_VERSION.
    if pyappify.pyappify_version or is_portable_install(pyappify):
        WindowChoiceApp(launch_config, cloud_profile=cloud_profile).start()
        return

    # Headless CLI runs from source still consult Basic Options before creating shortcuts.
    shortcut_defaults = {CREATE_DESKTOP_SHORTCUT: False, CREATE_START_MENU_SHORTCUT: False}
    basic_options = create_basic_options(enable_blur=callable(launch_config.get("blur_area")))
    basic_options.default_config.update(shortcut_defaults)
    launch_config["global_configs"] = [*launch_config.get("global_configs", ()), basic_options]

    app = WindowChoiceApp(launch_config, cloud_profile=cloud_profile)
    # ok-script rewrites shortcut defaults during Basic Options registration.
    basic_options.default_config.update(shortcut_defaults)
    app.start()


if __name__ == "__main__":
    main()
