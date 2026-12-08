---
name: wot-mod-dev
description: Build or modify World of Tanks client mods (.wotmod, Python 2.7) with verified hook points from the client source. Use when the user wants to create, change, build or release a WoT client mod, find where in the client code something happens (health bar, collision effects, sounds, UI), or debug python.log output from a mod.
---

# World of Tanks client mod development

Everything below was verified on client 2.4.2 (EU). Re-check on other versions. Details: `docs/02-client-internals.md`, workflow: `docs/01-ai-workflow.md` (copy `tools/` into the project if it is missing).

## Rules
1. **Never guess client APIs from memory.** Read the reference source (`ref/wot-src`, fetched by `tools/fetch-client-source.ps1`) and cite file path + line for every function, argument and constant you rely on. If the source is not there, ask before starting the large download.
2. **Python 2.7 only.** Mod code must be valid Python 2.7. Build with `tools/build.py` under Python 2.7 (`tools/setup-python27.ps1` downloads one without installing). Python 3 bytecode is not loadable by the client.
3. **Small, reversible hooks.** Wrap the original function and always call it. Put mod logic in `try/except` with `LOG_CURRENT_EXCEPTION()`. If shared data must change, change it temporarily and restore it in `finally`.
4. **Prefer changing Python inputs over editing SWF/AS3.** Editing Flash UI needs tooling that is usually unavailable.
5. **Log with a `[ModName]` prefix** via `debug_utils.LOG_NOTE` so lines are easy to find in `python.log`.
6. **Appearance/effect mods only.** Do not read or change server-decided values or hidden information; point the user to the official prohibited-mods list before release.
7. **Say what is unverified.** Anything not tested in game goes into the README and release notes as "not verified in game".

## Workflow
1. Ask where the behaviour is seen (which vehicle/situation, where on screen, what: effect/sound/number). Ask once, concretely.
2. Find a similar existing behaviour in the source (grep a distinctive name), then trace the call path up and down. Check whether the trigger is server-driven (hard or impossible to change) or client-side.
3. Report hook candidates with file/line evidence and risks (server event, other mods hooking the same function). Let the user choose before implementing when several exist.
4. Implement in `mods/<name>/res/scripts/client/gui/mods/mod_<name>.py` with `init()` / `fini()`, plus `mods/<name>/meta.xml` (`<id>`, `<version>{{VERSION}}</version>`, name, description).
5. Build: `<python27> tools/build.py <name> <version>` -> `dist/<id>_<version>.wotmod` (uncompressed zip, `.pyc` inside).
6. Tell the user to copy it to `<game folder>\mods\<game version>\` (remove older versions) and test; ask for the `[ModName]` lines and any `Traceback` from `python.log`. Change one thing per iteration.
7. Release: GitHub Release marked **Latest, not pre-release** (pre-releases do not show in the repo sidebar), attach the `.wotmod`, no game files or client source in the repo.

## Useful verified entry points
- Health bar marker: `VehicleMarkerPlugin._updateHealthMarker(vehicleID, handle, newHealth, damageType, attackReason, improvedRammingAnimationDamage)`
- Vehicle collisions: `Vehicle.showCollisionEffect(...)` looks up `typeDescriptor.type.effects[name]`
- Keys: `gui.InputHandler.g_instance.onKeyDown`; chat message: `MessengerEntry.g_instance.gui.addClientMessage`; lobby message: `SystemMessages.pushMessage`
- Own gun alpha: `BigWorld.player().getVehicleDescriptor().gun.shots[i].shell.armorDamage[0]`
- Settings dir: `helpers.getPreferencesDirPath()`
