"""Plugging a USB camera in or out runs the script at the path the install links it to."""

import json
import re
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugin"
MANIFEST = json.loads((PLUGIN / "manifest.json").read_text(encoding="utf-8"))
HOTPLUG_RULE = (PLUGIN / "files/udev/99-camera-usb.rules").read_text(encoding="utf-8")
PRINTER_BESPOK3D_ROOT = "/userdata/bespok3d"
USB_SCRIPT_SOURCE = "files/etc/init.d/s65camera-usb"
RULE_SCRIPT_CALL = re.compile(r"(/\S+/s65camera-usb) (start|stop) ")


def installed_usb_script_path():
    usb_link = next(
        link for link in MANIFEST["install"]["symlinks"] if link["from"] == USB_SCRIPT_SOURCE
    )
    return usb_link["to"].replace("$BESPOK3D", PRINTER_BESPOK3D_ROOT)


def test_plug_in_and_plug_out_both_call_the_script():
    actions = {action for _, action in RULE_SCRIPT_CALL.findall(HOTPLUG_RULE)}
    assert actions == {"start", "stop"}


def test_the_rule_calls_the_script_where_the_install_puts_it():
    called_paths = {script_path for script_path, _ in RULE_SCRIPT_CALL.findall(HOTPLUG_RULE)}
    assert called_paths == {installed_usb_script_path()}
