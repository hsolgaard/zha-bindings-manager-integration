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
        # 1.20.3: an ID nobody has shared under yet can still take over the
        # card's own one, from before the integration was installed.
        await store.async_save({"id": value, "adoptable": True})
    data["installation_id"] = value
    return value


async def async_mark_shared(hass: HomeAssistant) -> None:
    """Something was shared under this ID: from now on it's the home's, and
    the card can't swap it for its own (1.20.3)."""
    await async_installation_id(hass)
    store = storage.Store(hass, STORE_VERSION, STORE_KEY)
    saved = await store.async_load()
    if isinstance(saved, dict) and saved.get("adoptable"):
        await store.async_save({**saved, "adoptable": False})


async def async_adopt_installation_id(hass: HomeAssistant, value: Any) -> dict[str, Any]:
    """Takes over the ID the card used before the integration was installed
    (1.20.3), so the home keeps one identity in the database: otherwise
    sharing the same bindings again would look like a second home agreeing.

    Only while nothing has been shared under the integration's own ID: an ID
    made before 1.20.3, or one already shared under, is kept."""
    current = await async_installation_id(hass)
    if not valid_id(value):
        return {"adopted": False, "installation_id": current, "reason": "invalid"}
    if value == current:
        return {"adopted": True, "installation_id": current}
    store = storage.Store(hass, STORE_VERSION, STORE_KEY)
    saved = await store.async_load()
    if not (isinstance(saved, dict) and saved.get("adoptable")):
        return {"adopted": False, "installation_id": current, "reason": "in_use"}
    await store.async_save({"id": value, "adoptable": False, "from_card": True})
    hass.data.setdefault(DOMAIN, {})["installation_id"] = value
    return {"adopted": True, "installation_id": value}


def _package_version(name: str) -> str:
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return ""


async def async_zigpy_version(hass: HomeAssistant) -> str:
    """zigpy's version, read once in the executor: reading package metadata
    touches the disk, which Home Assistant doesn't allow in the event loop
    (1.14.0b3)."""
    data = hass.data.setdefault(DOMAIN, {})
    if "zigpy_version" not in data:
        data["zigpy_version"] = await hass.async_add_executor_job(_package_version, "zigpy")
    return data["zigpy_version"]


async def async_environment(hass: HomeAssistant) -> dict[str, str]:
    """Home Assistant and zigpy versions, radio type and coordinator firmware.
    The network's settings (keys, channel, PAN ID) are never read."""
    return {**environment(hass, zigpy_version=await async_zigpy_version(hass))}


def environment(hass: HomeAssistant, zigpy_version: str = "") -> dict[str, str]:
    """Everything but zigpy's version is read from memory, so this is safe in
    the event loop; pass zigpy_version from async_zigpy_version()."""
    radio = ""
    for entry in hass.config_entries.async_entries("zha"):
        value = entry.data.get("radio_type") if hasattr(entry.data, "get") else None
        if isinstance(value, str):
            radio = value
            break
    return {
        "ha_version": HA_VERSION,
        "zigpy_version": zigpy_version,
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
