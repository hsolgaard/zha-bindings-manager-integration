"""1.14.0: installation ID and environment for community submissions."""
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.zha_bindings_manager.const import DOMAIN
from custom_components.zha_bindings_manager.installation import valid_id


async def test_capabilities_carry_a_stable_installation_id_and_environment(hass, hass_ws_client):
    MockConfigEntry(domain="zha", data={"radio_type": "ezsp", "device": {"path": "/dev/ttyUSB0"}}).add_to_hass(hass)
    entry = MockConfigEntry(domain=DOMAIN, title="ZHA Bindings Manager")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    client = await hass_ws_client(hass)

    await client.send_json({"id": 1, "type": f"{DOMAIN}/get_capabilities"})
    first = (await client.receive_json())["result"]
    assert valid_id(first["installation_id"])
    assert first["environment"]["radio_type"] == "ezsp"
    assert first["environment"]["ha_version"]
    assert first["environment"]["zigpy_version"]  # read in the executor, not the event loop
    assert "/dev/" not in str(first["environment"])  # nothing about the network's setup

    # The same ID every time, and after a restart (it's kept in storage).
    await client.send_json({"id": 2, "type": f"{DOMAIN}/get_capabilities"})
    assert (await client.receive_json())["result"]["installation_id"] == first["installation_id"]
    hass.data[DOMAIN].pop("installation_id")
    await client.send_json({"id": 3, "type": f"{DOMAIN}/get_capabilities"})
    assert (await client.receive_json())["result"]["installation_id"] == first["installation_id"]


def test_coordinator_firmware_is_blank_without_zha(hass):
    from custom_components.zha_bindings_manager.installation import coordinator_firmware

    assert coordinator_firmware(hass) == ""


def test_coordinator_firmware_from_zigpy(hass, monkeypatch):
    import sys
    from types import ModuleType, SimpleNamespace

    from custom_components.zha_bindings_manager.installation import coordinator_firmware

    hass.config.components.add("zha")
    app = SimpleNamespace(state=SimpleNamespace(node_info=SimpleNamespace(version="7.4.4.0 build 0")))
    helpers = ModuleType("homeassistant.components.zha.helpers")
    helpers.get_zha_gateway = lambda h: SimpleNamespace(application_controller=app)
    monkeypatch.setitem(sys.modules, "homeassistant.components.zha.helpers", helpers)
    assert coordinator_firmware(hass) == "7.4.4.0 build 0"
