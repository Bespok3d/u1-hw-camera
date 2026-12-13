"""The printer refuses a plugin whose permission list leaves out something its install does."""

import json
from pathlib import Path

MANIFEST = json.loads(
    (Path(__file__).resolve().parent.parent / "plugin/manifest.json").read_text(encoding="utf-8")
)
NEEDED_PERMISSIONS = ["managed-service", "restart", "udev-rule"]
AUTOSTART_FOLDER = "$BESPOK3D/etc/init.d/autostart/"
UDEV_RULES_FOLDER = "/etc/udev/rules.d/"
PRINTER_SERVICE_RESTARTS = (
    "$BESPOK3D/etc/init.d/lmdctl restart",
    "/etc/init.d/S61moonraker restart",
)


def link_targets():
    return [link["to"] for link in MANIFEST["install"]["symlinks"]]


def test_its_boot_scripts_are_on_the_permission_list():
    assert any(target.startswith(AUTOSTART_FOLDER) for target in link_targets())
    assert "managed-service" in MANIFEST["permissions"]


def test_its_udev_rule_is_on_the_permission_list():
    assert any(target.startswith(UDEV_RULES_FOLDER) for target in link_targets())
    assert "udev-rule" in MANIFEST["permissions"]


def test_restarting_printer_services_is_on_the_permission_list():
    assert set(PRINTER_SERVICE_RESTARTS) <= set(MANIFEST["stop"])
    assert "restart" in MANIFEST["permissions"]


def test_the_permission_list_holds_only_what_the_plugin_does():
    assert MANIFEST["permissions"] == NEEDED_PERMISSIONS
