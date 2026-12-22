# FunkeyLauncher

The launcher of [FunkeyReborn](https://github.com/FunkeyReborn/FunkeyReborn) for Windows, macOS and Linux, published on its own so anyone can read exactly what runs on their computer when they click "Play".

This repository is a **mirror**: the source of truth stays in the FunkeyReborn repository. `sync.py` copies the launcher code over, so what you read here is what ships.

## How it works

1. **Native starter** (`launcher/native`, Go, about 130 lines). `FunkeyReborn.exe` / `Play_FunkeyReborn` / `FunkeyReborn.app` finds the Python bundled in the game folder (`FunkeyReborn/runtime`) and runs `launcher/launcher.py`. Nothing else.
2. **Launcher** (`launcher/launcher.py`, Python standard library only). It starts a small web server on `127.0.0.1` that plays the role of OpenFK: it serves your game files and [Ruffle](https://ruffle.rs), answers the game's FSCommands (load / save in the game's own RDF format, in `Game/data`), then opens a window (Edge, Chrome or your default browser) in app mode.
3. **First run** (`core/`). The launcher patches `Main.swf` from your own `Main.swf.orig` and compiles the mods listed in `mods/mods.txt` (what `Rebuild_mods.bat` does). The compiler is in `core/` too.
4. **Multiplayer** (`server/`). The game talks to a local server, started inside the launcher, that speaks the original Arkone protocol. It stays on your machine unless you choose to join someone else's server in the multiplayer panel.

```
launcher/launcher.py        the launcher
launcher/web/               pages and small helper SWFs (as3shell, lcrelay, rufflehost)
launcher/as3shell.py        builds the helper SWFs
launcher/host.as            source of the Ruffle host helper
launcher/native/            Go source of the starters, icons, build.sh
core/                       Main.swf patcher and mod compiler (build.py, modc.py, ...)
server/                     local multiplayer server modules the launcher imports
CHECKSUMS.txt               SHA-256 of the prebuilt starters
verify.py                   compare the starters on your disk with CHECKSUMS.txt
sync.py                     refresh this mirror from a FunkeyReborn checkout (maintainers)
```

## What it does on the network

- By default it listens on `127.0.0.1` only (`launcher.py`, `ThreadingHTTPServer(('127.0.0.1', ...))`), so other computers cannot reach it.
- The only download it makes is Ruffle, once, from the npm registry (`RUFFLE_URL` at the top of `launcher.py`).
- It sends no statistics and has no telemetry.
- Joining another player's server in the multiplayer panel opens a connection to the address you typed. The "Games on this network" list sends one UDP broadcast on port 7778 when you press Refresh.
- Hosting for others is not part of the normal launcher (see [FunkeyServer](https://github.com/FunkeyReborn/FunkeyServer)). Two developer flags, `--host` and `--server`, open a TCP port on all interfaces; nothing starts them unless you pass them yourself.

Search for `urlopen`, `socket` and `subprocess` in `launcher/launcher.py` to check this yourself.

## Verify the starters

The prebuilt starters are reproducible: building `launcher/native` with Go 1.24.7 gives byte-identical files, and CI checks it on every push against `CHECKSUMS.txt`.

Check what is in your game folder:

```
py verify.py "C:\path\to\your\game"
```

Or rebuild them yourself (Go 1.21 or newer, nothing else):

```
cd launcher/native
bash build.sh
sha256sum -c ../../CHECKSUMS.txt   # run from launcher/native/bin
```

`build.sh` passes `-trimpath` and `-buildvcs=false` so that the result does not depend on the folder or on git. A different Go version may produce different bytes. The files then still work, but they will not match `CHECKSUMS.txt`.

## Run the launcher from source

```
py launcher/launcher.py "C:\path\to\game"
```

The game folder is a U.B. Funkeys install. Options are listed at the top of `launcher/launcher.py` (`--size`, `--maximized`, `--port`, `--no-window`, `--browser`).

## Licence

MIT, see `LICENSE`. FunkeyReborn is a fan project built on [OpenFK](https://github.com/GittyMac/OpenFK) and is not affiliated with Mattel. No game files are in this repository.
