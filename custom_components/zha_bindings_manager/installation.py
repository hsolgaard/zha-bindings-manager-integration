"""Installation ID and environment for community submissions (1.14.0).

The card adds these to everything a user chooses to share with the
zigbee-capabilities database (submission schema 2), so the database can
count homes rather than submissions and see what each result ran on.

The installation ID is random: 16 hex characters made once and kept in
Home Assistant's storage. It isn't derived from any address, so it only
links one home's submissions together and can't identify the home.
"""
from __future__ import annotations

from importlib import metadata
import secrets
from typing import Any

from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import HomeAssistant
from homeassistant.helpers import storage

from .const import DOMAIN

STORE_KEY = f"{DOMAIN}.installation"
STORE_VERSION = 1


def new_id() -> str:
    return secrets.token_hex(8)


def valid_id(value: Any) -> bool:
    return isinstance(value, str) and len(value) == 16 and all(c in "0123456789abcdef" for c in value)


async def async_installation_id(hass: HomeAssistant) -> str:
    """The installation ID, made and saved the first time it's asked for."""
    data = hass.data.setdefault(DOMAIN, {})
    if valid_id(data.get("installation_id")):
        return data["installation_id"]
    store = storage.Store(hass, STORE_VERSION, STORE_KEY)
    saved = await store.async_load()
    value = saved.get("id") if isinstance(saved, dict) else None
    if not valid_id(value):
        value = new_id()
        await store.async_save({"id": value})
    data["installation_id"] = value
    return value


def _package_version(name: str) -> str:
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return ""


def environment(hass: HomeAssistant) -> dict[str, str]:
    """Home Assistant and zigpy versions and the radio type. The network's
    settings (keys, channel, PAN ID) are never read."""
    radio = ""
    for entry in hass.config_entries.async_entries("zha"):
        value = entry.data.get("radio_type") if hasattr(entry.data, "get") else None
        if isinstance(value, str):
            radio = value
            break
    return {
        "ha_version": HA_VERSION,
        "zigpy_version": _package_version("zigpy"),
        "radio_type": radio,
        "coordinator_firmware": coordinator_firmware(hass),
    }


def coordinator_firmware(hass: HomeAssistant) -> str:
    """The coordinator's firmware as the radio reports it to zigpy (1.14.0b2).
    Home Assistant's device registry has no firmware for the coordinator, so
    shared results showed it blank. Read from memory; nothing is sent to the
    radio."""
    if "zha" not in hass.config.components:
        return ""
    try:
        from homeassistant.components.zha.helpers import get_zha_gateway  # type: ignore

        app = get_zha_gateway(hass).application_controller
        version = app.state.node_info.version
    except Exception:  # noqa: BLE001 - internal ZHA/zigpy API, best effort
        return ""
    return str(version).strip()[:60] if version else ""
