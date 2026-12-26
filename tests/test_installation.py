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


async def _setup(hass, hass_ws_client):
    entry = MockConfigEntry(domain=DOMAIN, title="ZHA Bindings Manager")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return await hass_ws_client(hass)


async def test_a_new_integration_takes_over_the_cards_id(hass, hass_ws_client):
    """1.20.3: moving from the card to the integration keeps one home."""
    client = await _setup(hass, hass_ws_client)
    await client.send_json({"id": 1, "type": f"{DOMAIN}/get_capabilities"})
    caps = (await client.receive_json())["result"]
    assert caps["features"]["adopt_installation_id"] is True
    card_id = "0123456789abcdef"
    await client.send_json({"id": 2, "type": f"{DOMAIN}/adopt_installation_id", "installation_id": card_id})
    assert (await client.receive_json())["result"] == {"adopted": True, "installation_id": card_id}
    # Kept, after a restart too.
    hass.data[DOMAIN].pop("installation_id")
    await client.send_json({"id": 3, "type": f"{DOMAIN}/get_capabilities"})
    assert (await client.receive_json())["result"]["installation_id"] == card_id
    # Only once: a second browser's ID doesn't take over again.
    await client.send_json({"id": 4, "type": f"{DOMAIN}/adopt_installation_id", "installation_id": "fedcba9876543210"})
    res = (await client.receive_json())["result"]
    assert res["adopted"] is False and res["installation_id"] == card_id and res["reason"] == "in_use"


async def test_an_id_already_shared_under_is_kept(hass, hass_ws_client):
    client = await _setup(hass, hass_ws_client)
    await client.send_json({"id": 1, "type": f"{DOMAIN}/get_capabilities"})
    own = (await client.receive_json())["result"]["installation_id"]
    await client.send_json({"id": 2, "type": f"{DOMAIN}/installation_id_shared"})
    assert (await client.receive_json())["success"]
    await client.send_json({"id": 3, "type": f"{DOMAIN}/adopt_installation_id", "installation_id": "0123456789abcdef"})
    res = (await client.receive_json())["result"]
    assert res == {"adopted": False, "installation_id": own, "reason": "in_use"}
    await client.send_json({"id": 4, "type": f"{DOMAIN}/adopt_installation_id", "installation_id": "not-an-id"})
    assert (await client.receive_json())["result"]["reason"] == "invalid"


async def test_an_id_from_before_1_20_3_is_kept(hass, hass_ws_client, hass_storage):
    """An existing install may have shared under its ID already: never swapped."""
    hass_storage[f"{DOMAIN}.installation"] = {"version": 1, "key": f"{DOMAIN}.installation", "data": {"id": "1111111111111111"}}
    client = await _setup(hass, hass_ws_client)
    await client.send_json({"id": 1, "type": f"{DOMAIN}/adopt_installation_id", "installation_id": "0123456789abcdef"})
    res = (await client.receive_json())["result"]
    assert res == {"adopted": False, "installation_id": "1111111111111111", "reason": "in_use"}
