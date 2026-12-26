# dolphin-xr

Play Nintendo GameCube and Wii games in stereoscopic 3D on XR glasses (VITURE, XREAL) with the
[Dolphin](https://dolphin-emu.org) emulator on Linux.

Dolphin can render any game for two eyes and draw them side by side. `dolphin-xr` is a small
launcher that does the rest: it puts the glasses in their 3840x1080 side by side (SBS) mode, gives
Dolphin the stereo settings for that one run, sends the game full screen to the glasses, and
switches the glasses back when you quit. Dolphin itself is not patched and its own configuration
is not changed: any stock build from release 2409 on works, including the Flatpak.

The picture is fixed to your head, like a television that follows you. There is no head tracking
yet.

## Status

Early. Written and unit tested on a ThinkPad (Gentoo, Xorg, MATE); first seen on glasses from a
Steam Deck.

| | State |
|---|---|
| Output detection, SBS switch checks, Dolphin command line | unit tested |
| Stereo picture on VITURE Pro XR | confirmed 2026-12-24 with Luigi's Mansion (Steam Deck, Dolphin 2609 Flatpak) |
| Moving the full screen game to the glasses (X11) | untested with Dolphin; the same code is confirmed with Azahar |
| XREAL | untested; nothing in the launcher is VITURE specific |
| Steam Deck, Game Mode | confirmed 2026-12-24 (SteamOS 3.9.10); see below |
| Steam Deck, Desktop Mode | untested |

## Requirements

- Linux and Python 3.11 or later (standard library only).
- Dolphin 2409 or later, which has "Use Full Resolution Per Eye". A native install or the
  Flatpak `org.DolphinEmu.dolphin-emu` are both found.
- XR glasses with a 3840x1080 SBS mode.
- Optional: [XRLinuxDriver](https://github.com/wheaney/XRLinuxDriver), so that the launcher can
  switch the glasses to SBS and back for you. Without it, switch them with the glasses' own
  button before you start.
- For window placement: an X11 session with `xrandr` and `libX11`.
- Your own game files. None are included.

## Install

```
curl -fsSL https://raw.githubusercontent.com/SDNick484/dolphin-xr/main/install.sh | sh
```

That puts the one script in `~/.local/bin` and touches nothing else. Run it again to update. Or
copy `dolphin-xr` from this repository to anywhere you like.

## Use

```
./dolphin-xr                       # pick a game from Dolphin's list
./dolphin-xr path/to/game.rvz      # start one game
./dolphin-xr --depth 30 --convergence 150 path/to/game.rvz
```

| Option | What it does |
|---|---|
| `--depth 0-100` | Strength of the 3D effect. Default: keep Dolphin's value (20 unless you changed it). |
| `--convergence 0-200` | Percent of the game's convergence distance, which decides what sits at screen depth. Default: keep Dolphin's value. |
| `--swap-eyes`, `--no-swap-eyes` | Swap the two eyes, for when depth looks inside out. |
| `--resolution N` | Internal resolution for each eye, N times native. Default 2. |
| `--aspect auto\|16:9\|4:3` | Picture shape in each eye. Default `auto`. |
| `--output NAME` | Use this `xrandr` output, whatever its size. Default: the 3840x1080 one. |
| `--sbs-switch auto\|off` | Ask XRLinuxDriver to switch the glasses to SBS when needed. Default `auto`. |
| `--steam-shortcut` | Do not start the game: add it to Steam as a non-Steam game that starts it with the options given. Put the game last on the command line. |
| `--no-place` | Do not look for an output or move the window. Automatic under gamescope and Wayland. |
| `--dolphin PATH` | The Dolphin binary or AppImage. Default: `$DOLPHIN`, then `dolphin-emu` on `PATH`, then the Flatpak. |

## What to expect from games

- A 16:9 game fills each eye. A 4:3 game is shown at 1440x1080 in the middle of each eye.
- Few games come tuned. Dolphin ships 3D convergence values for only a small number of titles,
  so most games need the depth and convergence set by hand the first time. Dolphin's hotkey
  settings have keys for both (groups "3D" and "3D Depth"); bind them once and adjust while you
  play.
- Some games draw menus, text, or effects at the wrong depth. That is the game, not the glasses.
- Stereo draws every frame twice. Start at `--resolution 2` and raise it if the machine keeps up.
- The launcher sets the internal resolution because Dolphin's "Auto" would pick 5x or 6x native
  for a window this wide.

## What it changes

The stereo settings change nothing on disk. They are passed on Dolphin's command line (`-C`),
which Dolphin never saves. A per-game setting file of your own for a game still wins over them;
in particular, do not set that game's aspect ratio to "Stretch", which halves the height of each
eye.

One thing is changed for good, and only when the launcher is started from Steam: the controller
bindings. Dolphin finds a controller by its exact name, and the name of Steam's gamepad has
changed between versions, so a setup made for the old name (EmuDeck binds "Steam Deck
Controller") is left with no controller at all. The launcher rebinds those pads in
`GCPadNew.ini` and `WiimoteNew.ini` to the name Steam reports now. The button mappings are not
touched, and the first time it changes a file it keeps a copy beside it, ending in
`.before-dolphin-xr`.

If the launcher switched the glasses to SBS, it switches them back to 1080p at exit. If it is
stopped from outside, as Steam does when you quit a game from its menu, it stops Dolphin and does
the same.

## Steam Deck

Tried on 2026-12-24 on a Steam Deck OLED with SteamOS 3.9.10, Dolphin 2609 from Flathub (as set
up by EmuDeck), and a VITURE Pro XR.

Set up, in Desktop Mode or over SSH:

1. Have Dolphin. EmuDeck installs the Flatpak; so does Discover.
2. Install `dolphin-xr` with the line under [Install](#install).
3. `~/.local/bin/dolphin-xr --steam-shortcut path/to/game.rvz` for each game. The shortcut
   appears in your library under Non-Steam, named after the game with "(3D)" added.

**Game Mode** works. With the glasses in SBS, gamescope gives the game a 3840x1080 window and
each eye gets a full picture. Luigi's Mansion ran with correct 3D at the default `--resolution 2`,
and the Deck's controls worked once the bindings were fixed as described above. The launcher
notices gamescope and does not look for an output or move the window.

- Have the glasses in SBS when you start the game. The Steam interface is drawn across the whole
  3840x1080 frame while they are, so find the game with the glasses in 1080p, switch them to SBS,
  then press A to start it.
- EmuDeck's own settings stay in force where the launcher sets nothing, such as its widescreen
  hack.

**Desktop Mode** is a Wayland session and has not been tried. Dolphin runs as an X11 program
there; the launcher does not move the window.

## Tests

```
python3 -m pytest -q
```

## License

GPL-2.0, see `LICENSE`. Not affiliated with the Dolphin project, VITURE, XREAL, or Nintendo.
