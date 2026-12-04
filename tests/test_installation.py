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
    assert "/dev/" not in str(first["environment"])  # nothing about the network's setup

    # The same ID every time, and after a restart (it's kept in storage).
    await client.send_json({"id": 2, "type": f"{DOMAIN}/get_capabilities"})
    assert (await client.receive_json())["result"]["installation_id"] == first["installation_id"]
    hass.data[DOMAIN].pop("installation_id")
    await client.send_json({"id": 3, "type": f"{DOMAIN}/get_capabilities"})
    assert (await client.receive_json())["result"]["installation_id"] == first["installation_id"]
