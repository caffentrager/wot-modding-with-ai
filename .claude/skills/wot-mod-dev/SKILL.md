---
name: wot-mod-dev
description: Build or modify World of Tanks client mods (.wotmod, Python 2.7) with verified hook points from the client source. Use when the user wants to create, change, build or release a WoT client mod, find where in the client code something happens (health bar, collision effects, sounds, UI), or debug python.log output from a mod.
---

# World of Tanks client mod development

The original examples use 2.4.2 (EU). The local index workflow was tested on 2.4.2.1 (ASIA). Re-check the installed build. Details: `docs/02-client-internals.md`, workflow: `docs/01-ai-workflow.md` (copy `tools/` into the project if it is missing).

## Rules
1. **Never guess client APIs from memory.** Check the installed build with `tools/wot-index/lookup.py` (see `docs/04-local-index.md`) or use matching reference source under `ref/wot-src`. Cite paths and lines, and offsets for bytecode. Distinguish inferred calls from runtime evidence. Ask before downloading external source.
2. **Python 2.7 for mod bytecode.** The optional Linux index uses Python 3.11+ and Wine for the Python 2.7 steps. Mod code must be valid Python 2.7. Build with `tools/build.py` under Python 2.7 (`tools/setup-python27.ps1` downloads one without installing). Python 3 bytecode is not loadable by the client.
3. **Small, reversible hooks.** Wrap the original function and always call it. Put mod logic in `try/except` with `LOG_CURRENT_EXCEPTION()`. If shared data must change, change it temporarily and restore it in `finally`.
4. **Prefer changing Python inputs over editing SWF/AS3.** Editing Flash UI needs tooling that is usually unavailable.
5. **Log with a `[ModName]` prefix** via `debug_utils.LOG_NOTE` so lines are easy to find in `python.log`.
6. **Appearance/effect mods only.** Do not read or change server-decided values or hidden information; point the user to the official prohibited-mods list before release.
7. **Say what is unverified.** Anything not tested in game goes into the README and release notes as "not verified in game".

Read `AGENTS.md` first. Use `tools/create_mod.py` for new mods and `lookup.py inspect` for signatures. See `docs/05-modssettings-api.md` for external indexes.

## Workflow
1. Ask where the behaviour is seen (which vehicle/situation, where on screen, what: effect/sound/number). Ask once, concretely.
2. Find a similar existing behaviour in the source (grep a distinctive name), then trace the call path up and down. Check whether the trigger is server-driven (hard or impossible to change) or client-side.
3. Report hook candidates with file/line evidence and risks (server event, other mods hooking the same function). Let the user choose before implementing when several exist.
4. Implement in `mods/<name>/res/scripts/client/gui/mods/mod_<name>.py` with `init()` / `fini()`, plus `mods/<name>/meta.xml` (`<id>`, `<version>{{VERSION}}</version>`, name, description).
5. Build: `<python27> tools/build.py <name> <version>` -> `dist/<id>_<version>.wotmod` (uncompressed zip, `.pyc` inside).
6. Tell the user to copy it to `<game folder>\mods\<game version>\` (remove older versions) and test; ask for the `[ModName]` lines and any `Traceback` from `python.log`. Change one thing per iteration.
7. Release: Document tested builds and dependencies. Attach only the intended `.wotmod`. Keep game files, client source, generated databases and backups out of Git.

## Useful verified entry points
- Health bar marker: `VehicleMarkerPlugin._updateHealthMarker(self, vehicleID, handle, newHealth, *args)`
- Vehicle collisions: `Vehicle.showCollisionEffect(...)` looks up `typeDescriptor.type.effects[name]`
- Keys: `gui.InputHandler.g_instance.onKeyDown`; chat message: `MessengerEntry.g_instance.gui.addClientMessage`; lobby message: `SystemMessages.pushMessage`
- Own gun alpha: `BigWorld.player().getVehicleDescriptor().gun.shots[i].shell.armorDamage[0]`
- Settings dir: `helpers.getPreferencesDirPath()`
