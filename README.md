# ZHA Bindings Manager — integration

The complete install of [ZHA Bindings Manager](https://github.com/hsolgaard/zha-bindings-manager): see and manage the direct Zigbee bindings in your Home Assistant ZHA network, on its own **ZHA Bindings** page in the sidebar.

![release](https://img.shields.io/github/v/release/hsolgaard/zha-bindings-manager-integration)
![HACS](https://img.shields.io/badge/HACS-Default-41BDF5)
![license](https://img.shields.io/badge/license-MIT-blue)

**📖 [Read the guide](https://lab.solgaard.uk/zha-bindings-manager/)**: every feature, step-by-step how-tos, and help when something's wrong.

> [!NOTE]
> ZHA Bindings Manager comes in two forms that run the same card and share one version number: this **integration**, and the [**card on its own**](https://github.com/hsolgaard/zha-bindings-manager). Install one or the other, not both. Not sure which? See [Card or integration?](#card-or-integration)

![ZHA Bindings Manager Map](https://lab.solgaard.uk/zha-bindings-manager/assets/zbm/map.png)

## Why this exists

Zigbee is a really useful standard, but a lot of devices don't implement it fully, and binding is where it shows most: one remote works with a light directly, another accepts the binding and ignores it, a third only works through a group. This project is three connected parts, with three aims:

1. **Make binding easy.** [ZHA Bindings Manager](https://github.com/hsolgaard/zha-bindings-manager-integration) (ZHA) and [Zigbee Network Manager](https://github.com/hsolgaard/zigbee-network-manager-integration) (Zigbee2MQTT) let you create and see bindings, and spot problems in your network, without needing to know the Zigbee internals.
2. **Pool what owners find.** The [Zigbee Capabilities Database](https://zigbee.solgaard.uk) collects what happens in real homes, so you can see which devices actually work together before you buy or bind them. The [Zigbee Capabilities Scanner](https://github.com/hsolgaard/zigbee-capabilities-scanner) lets you contribute without either manager.
3. **Give manufacturers clear evidence.** When many homes report the same problem, it's hard to ignore. More in the [Guide](https://zigbee.solgaard.uk/guide.html#why).

## Why use it?

Direct Zigbee bindings let devices talk to each other without Home Assistant in the loop. That makes them fast and resilient, but also hard to see and troubleshoot. ZHA Bindings Manager answers questions such as:

- What does this switch control, and what controls this light?
- Did re-pairing a device leave an old binding behind, or wipe the ones it had?
- Is a binding missing, duplicated or pointing at something that no longer exists?
- Does the target device actually support the command the source sends?

The integration delivers the full card (Map, Floor Plan, Bindings, Devices, Groups, endpoints and the Capability Explorer, all [described in the guide](https://lab.solgaard.uk/zha-bindings-manager/features/)) and adds what a card on its own can't do:

| | What you get | Guide |
|---|---|---|
| **A ZHA Bindings sidebar page** | The card full-page, one click away. No dashboard to build, no YAML. Admins only. | |
| **Shared storage** | Scans, floor plan, Map layout and settings saved in Home Assistant, the same on your phone, tablet and laptop. | [Options](https://lab.solgaard.uk/zha-bindings-manager/reference/options/) |
| **Lost bindings** | A nightly check for bindings that vanished after a reset, re-pair or firmware update, with one-click put-back. | [Lost bindings](https://lab.solgaard.uk/zha-bindings-manager/features/lost-bindings/) |
| **Settings backups** | Each device's own settings, groups and bindings saved and compared, so you can put them back after a reset or re-pair. Not the same as a Zigbee network backup. | [Settings backups](https://lab.solgaard.uk/zha-bindings-manager/features/settings-backups/) |
| **Replace a device** | Move bindings, groups and settings to a replacement, after checking it can do the same job. | [Replace a device](https://lab.solgaard.uk/zha-bindings-manager/how-to/replace-a-device/) |
| **Firmware update servers** | Spot a device that captures other devices' firmware update requests. | [Update servers](https://lab.solgaard.uk/zha-bindings-manager/features/ota-servers/) |
| **Bindings on device pages** | A Bindings sensor and a Rescan button on each device's own Home Assistant page. | [Device pages](https://lab.solgaard.uk/zha-bindings-manager/features/device-pages/) |
| **Removed-device notices** | Remove a device others are still bound to, and Home Assistant says which. | [Below](#removed-device-notices) |
| **Which remote switched it?** | Logbook entries such as "Spots turned on by Hall dimmer". | [Which remote](https://lab.solgaard.uk/zha-bindings-manager/how-to/which-remote/) |
| **Network tab** (beta) | Link quality, routes to the coordinator and suggestions for weak spots. | [Network tab](https://lab.solgaard.uk/zha-bindings-manager/features/network/) |
| **Updates that just work** | The integration serves the card itself, so no stale browser caches. | |

Every one of these can be switched off under **Configure**.

## Card or integration?

| | **Integration** (this repository) | **Card only** ([`zha-bindings-manager`](https://github.com/hsolgaard/zha-bindings-manager)) |
|---|---|---|
| Install | HACS → Integrations, restart, then **Add integration** | HACS → Frontend. No restart. |
| Where your data is saved | In Home Assistant, the same everywhere (can be switched off) | Only in the browser you're using |
| Sidebar page | Added automatically | Set up yourself with a dashboard |
| Removed-device notices | Yes | No |
| Lost bindings and automatic put-back | Yes | No |
| Device configuration backups and restore | Yes | No |
| Replace a device | Yes | No |
| Bindings on device pages, logbook entries, Network tab | Yes | No |
| After an update | Restart Home Assistant | Hard-refresh each browser |

Choose the **integration** if you use Home Assistant on more than one device, or want the sidebar page without any setup. Choose the **card** if you'd rather not add an integration and are happy with per-browser data.

## Requirements

- Home Assistant **2024.7 or newer**, using the **ZHA** integration
- [`zha-toolkit`](https://github.com/mdeweerd/zha-toolkit) installed and working. The card uses it to read and change device binding tables.

## Installation

### HACS — recommended

The integration is in the default HACS store:

1. Open **HACS** and search for **ZHA Bindings Manager**.
2. Open the entry of type **Integration** (not **ZHA Bindings Manager (card only)**, the Dashboard entry) and select **Download**.
3. **Restart Home Assistant.**
4. Go to **Settings → Devices & services → Add integration**, search for **ZHA Bindings Manager** and confirm. There's nothing to fill in.

**ZHA Bindings** now appears in the sidebar.

> [!IMPORTANT]
> Already have the ZHA Bindings Manager **card** installed from HACS? Remove it once the integration is set up: the integration includes the card. See [Installed the card from HACS too?](#installed-the-card-from-hacs-too)

### Manual installation

1. Download the latest release and copy `custom_components/zha_bindings_manager/` into the `custom_components/` folder of your Home Assistant config directory.
2. Restart Home Assistant.
3. Add the integration as in step 4 above.

### Updating

Update in HACS (or copy the folder again) and restart Home Assistant. The new card is picked up automatically. No hard refresh is needed, on any device.

## First use

1. Open **ZHA Bindings** in the sidebar. Your ZHA devices and groups load immediately.
2. The first time each browser opens it, you're asked once whether to use **shared storage**. Say yes, and anything this browser had saved before is copied in without overwriting what's already shared.
3. Select **Scan bindings** to read each device's binding table.
4. Explore the **Map**, **Bindings** and **Devices** views. Select a connection on the Map to inspect or remove it, or drag one device onto another to create a binding.

Reading binding tables is a real Zigbee operation. Battery-powered buttons and remotes may need to be woken (press a button) before they respond. If one device fails, wake it and use its own **Rescan** rather than scanning the whole network again.

The guide's [Get started](https://lab.solgaard.uk/zha-bindings-manager/get-started/) walks through the rest.

## Options

Go to **Settings → Devices & services → ZHA Bindings Manager → Configure**. Changes apply straight away; refresh any open browser tabs afterwards.

| Option | Default | What it does |
|---|---|---|
| **Show the ZHA Bindings page in the sidebar** | On | The card full-page at `/zha-bindings-manager`, visible to admins only. The card is loaded only when you open the page. |
| **Load the card on every page** | Off | Needed only to put the card on your own dashboards. See below. |
| **Shared storage** | On | Saves the card's data in Home Assistant, the same in every browser. When off, each browser keeps its own copy. |
| **Notify when a removed device still has bindings pointing to it** | On | See [Removed-device notices](#removed-device-notices). |
| **Show bindings on each device's page** | On | See [Bindings on device pages](https://lab.solgaard.uk/zha-bindings-manager/features/device-pages/). |
| **Watch for lost bindings** | On | See [Lost bindings](https://lab.solgaard.uk/zha-bindings-manager/features/lost-bindings/). |
| **Say in the logbook which remote switched a light** | Off | See [Which remote switched it?](https://lab.solgaard.uk/zha-bindings-manager/how-to/which-remote/) |
| **Record address changes and missed presses** | On | See [Experimental and evidence features](https://lab.solgaard.uk/zha-bindings-manager/features/experimental/). |
| **Experimental features** | Off | A **Network** tab in the card (beta), a route check for each binding and a count of messages per device. See [Network tab](https://lab.solgaard.uk/zha-bindings-manager/features/network/). |
| **Link quality: good from / weak below** | 150 / 80 | Thresholds for colouring links on the Network tab. **Reset** goes back to the recommended values. |

### Using the card on your own dashboards

The sidebar page works without any dashboard setup. If you also want the card on one of your own dashboards, turn on **Load the card on every page**, then add:

```yaml
type: custom:zha-binding-map-card
```

> [!TIP]
> This option is off by default for a reason. The card is about 380 KB (about 100 KB compressed), and with the option on, **every** dashboard page loads it, including on phones and tablets that never open it. If you only use the sidebar page, leave it off.

## Shared storage

A badge in the card's toolbar always shows which mode is active: 🔒 **This browser only** or ☁ **Shared in Home Assistant**. Each browser asks once before switching, and data already shared is never overwritten: only what's missing is filled in. Switch either way in the card's ⚙ panel, under **Storage**.

Data is saved with Home Assistant's own storage helper, in `.storage/zha_bindings_manager/` in your config directory, so it's included in Home Assistant backups.

## Removed-device notices

When you remove a ZHA device that other devices are still bound to, Home Assistant shows a notification naming them and how many bindings each still has. Those bindings use up binding-table slots (often only 8 to 16) and send commands to nobody.

- **Pairing it again?** Ignore the notice. A re-paired device keeps its address, so the bindings work again, and the notice goes away by itself.
- **Gone for good?** Open **ZHA Bindings**, go to the **Bindings** tab and select **Unbind all** in the banner above the table. Wake battery devices first.

The notice uses the card's most recent scan. The integration never unbinds anything by itself.

## Installed the card from HACS too?

The integration already includes the card, so the separately installed card isn't needed. If both are installed, two copies of the card compete for the same page, and the one that runs may be out of date. The integration raises a **Repairs** notice (under Settings) when it finds both, and the card's ⚙ → **About** says which version is actually running.

To fix it:

1. If you use the card on your own dashboards, first turn on **Load the card on every page** (see [Options](#options)).
2. Remove **ZHA Bindings Manager** from **HACS → Frontend**. HACS also removes its Lovelace resource.
3. Restart Home Assistant. The Repairs notice disappears.

If you had set up the card's full-page YAML dashboard (the `zha-bindings` entry under `lovelace: dashboards:` in `configuration.yaml`), you can remove that too: the **ZHA Bindings** sidebar page replaces it.

## Upgrading from ZHA Bindings Manager Backend

This integration used to be **ZHA Bindings Manager Backend**, in the `zha-bindings-manager-backend` repository. GitHub redirects the old address, so HACS keeps finding it.

1. Update it in HACS and restart Home Assistant.
2. Your saved data stays exactly where it is, and the integration entry is renamed **ZHA Bindings Manager** automatically.
3. **ZHA Bindings** appears in the sidebar.
4. Follow [Installed the card from HACS too?](#installed-the-card-from-hacs-too) to remove the separate card.

## Limitations

- The sidebar page is visible to **admins only**, because the card can create and remove Zigbee bindings.
- Removed-device notices only know about bindings the card has scanned. A binding added since a device's last scan isn't included until that device is rescanned.
- Every update needs a Home Assistant restart, as with any integration.
- Removing the integration doesn't copy shared data back into browsers. If you'll keep using the card on its own, scan again afterwards.
- Everything that applies to the card applies here too, for example sleepy battery devices and partial binding-table reads. See the guide's [Limitations](https://lab.solgaard.uk/zha-bindings-manager/reference/limitations/).

<details>
<summary><strong>Troubleshooting</strong></summary>

**The sidebar page is missing.** Check **Configure** → *Show the ZHA Bindings page in the sidebar* is on, and that you're signed in as an admin. If another dashboard already uses the address `/zha-bindings-manager`, the page isn't added and a warning is logged.

**The toolbar shows an older version than you installed.** Another copy of the card loaded first. Check **Settings → Repairs** and ⚙ → **About**, and see [Installed the card from HACS too?](#installed-the-card-from-hacs-too)

**Something fails in the card.** Open the browser's developer console and look for lines beginning `[ZHA Bindings Manager]`. They contain the full request and the raw `zha-toolkit` response.

**Something fails in the integration.** Turn on debug logging, restart, and include the log in your bug report. Add this to `configuration.yaml` (merge it into an existing `logger:` block if you have one):

```yaml
logger:
  default: warning
  logs:
    custom_components.zha_bindings_manager: debug
```

</details>

## Removing it

1. Go to **Settings → Devices & services → ZHA Bindings Manager → ⋮ → Delete**.
2. Remove it in HACS (or delete the `custom_components/zha_bindings_manager/` folder) and restart Home Assistant.

The sidebar page goes with it. Anything a browser had saved locally stays in that browser.

<details>
<summary><strong>For developers: websocket commands</strong></summary>

Other integrations can call these (admin only). `get_capabilities` lists the features available.

### Replace a device

The card's **Replace this device…** uses three admin websocket commands, which other integrations can call too (feature `replace` in `get_capabilities`; Lighting Manager can use it for its own Replace):

- `zha_bindings_manager/replace_plan` `{old_ieee, new_ieee, old_clusters?, new_clusters?, endpoint_map?}`: what the old device did (bindings to it, its own bindings and its groups, from the saved scans, so a dead device works too), each item checked against the new device's clusters in the right role, and a verdict. Clusters are read from ZHA when not given.
- `zha_bindings_manager/replace_run` `{plan_id, items}`: binds the chosen items and reads each device back. A device that doesn't answer gets them through the lost-bindings queue, at its next button press. Group membership is changed by the card through ZHA's own group commands.
- `zha_bindings_manager/replace_cleanup` `{plan_id, unbind_old}`: removes the bindings still pointing at the old device and stops watching it.

### Device settings backups and firmware updates

From 1.12.0 (admin websocket commands; features `settings_backup` and `ota_server` in `get_capabilities`):

- `zha_bindings_manager/settings_backup` `{ieee}`: reads every writable attribute ZHA knows on the device's input clusters (zigpy's definitions and its quirk, maker-specific ones with the maker's code) and saves it with its groups, bindings, model and firmware. Mains devices are also backed up after a card scan if the last backup is more than 7 days old. The last 5 are kept, plus the first read after a re-pair (its factory settings).
- `zha_bindings_manager/settings_get` `{ieee}`, `settings_plan` `{source_ieee, target_ieee, snapshot_id?, before?, endpoint_map?}` (a backup against what a device has now), `settings_apply` `{target_ieee, items}` (writes and reads each back) and `settings_import` `{ieee, snapshot}`.
- Not saved: Basic, Identify, Groups, Scenes, Time, OTA, Poll Control and Diagnostics clusters, On/Off's on_time and off_wait_time, and attributes ZHA has no definition for.
- `zha_bindings_manager/ota_server` `{ieee}`: the device's `upgrade_server_id`, where it sends firmware update requests. `ota_claimants`: devices other than the coordinator that list the OTA cluster as an input cluster (they can capture other devices' update requests), plus every saved `ota_server` answer with when it was read.
- A device removed from ZHA and paired again with the same address is noticed (device registry), read about 30 seconds later, and shown as re-paired in `watch_get` with the groups it was in before (`watch_repaired_dismiss` clears it).

### Address changes and missed presses

Websocket command `zha_bindings_manager/evidence_get` (admin): address changes (kept 90 days in `.storage/zha_bindings_manager/evidence`) and missed presses.

</details>

## Development

The card is developed in [`zha-bindings-manager`](https://github.com/hsolgaard/zha-bindings-manager). This repository carries a copy of a released card build in `custom_components/zha_bindings_manager/frontend/`, and both repositories always share one version number. When a new card release exists, the **Update bundled card** workflow opens a pull request that copies it in and sets this integration's version to match.

Tests run against a real Home Assistant core:

```bash
pip install -r requirements_test.txt
pytest
```

## Related projects

- [`zha-bindings-manager`](https://github.com/hsolgaard/zha-bindings-manager): the card on its own, and where the card is developed.
- [`zigbee-capabilities`](https://github.com/hsolgaard/zigbee-capabilities): the openly licensed community device-capability dataset behind the card's Zigbee Capability Explorer.

## Credits

Designed, specified and tested by [Hans Solgaard](https://github.com/hsolgaard) against a real ZHA network.

Development assisted by [Claude](https://www.anthropic.com/claude) (Anthropic).

Built on:

- [ZHA](https://www.home-assistant.io/integrations/zha/) in Home Assistant
- [`zha-toolkit`](https://github.com/mdeweerd/zha-toolkit) by mdeweerd and contributors

## Licence

ZHA Bindings Manager is open source and released under the [MIT Licence](LICENSE).
