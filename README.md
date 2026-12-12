# Ferrebar UI Showcase

Studio is a Linux demo for [Ferrebar UI](https://pkg.ferron-lang.dev/@ferrebar/ui).
Try the same components in a music player, a settings panel and a game menu.
Change the theme, dock a panel or open **Code** to see how the current
preview is built. The demo includes three original tracks and their cover art.

![Ferrebar Studio displaying the player, components and properties](https://raw.githubusercontent.com/ferrebar/studio/main/studio.png)

## Run on Linux

Use Ferron and Anvil 0.11.0-alpha.5 or newer and a C compiler on x86-64.
Install the development packages for Vulkan, GLFW 3.4, GTK 3, GLib, X11,
ATK, the AT-SPI bridge, FreeType, HarfBuzz, FriBidi, Fontconfig, OpenAL Soft
and libsndfile. You also need a Vulkan driver and a sans-serif font.
Studio falls back to a simple grid if `spirv-val` is missing and uses
a monotonic clock if no audio device is available.

Extract the [Studio 0.1.0 source archive](https://pkg.ferron-lang.dev/dl/ferrebar/studio/0.1.0/studio-0.1.0.tar.gz)
into an empty directory. Run these commands there. Anvil resolves the
libraries through [pkg.ferron-lang.dev](https://pkg.ferron-lang.dev/@ferrebar).

```sh
anvil build --release --locked
./target/studio
```

You can move the built executable to another directory. It uses the
system libraries listed above.

## Explore the workspace

1. Hover over a row in **Components** to highlight the corresponding
   element in **Preview**. Click to hide it, then click again to restore it.
2. In **Properties**, change the title, accent, padding and corner radius.
   Enable the waveform, play a track and drag the position slider.
3. Open **Code** to see a live Ferron snippet. The complete responsive
   implementation lives in [Studio Panels](https://github.com/ferrebar/studio-panels).
4. Switch to **Settings** or **Game menu**. Each preview keeps its own
   settings. Profile and game saves are simulated for the current session.
5. Drag the **Properties** header onto the player. Drop in the center
   to create tabs or at an edge to split the view. Drag a divider to resize.
   Double-click the divider to share space evenly within panel limits.
6. Use **Undock all** to float the panels and **Dock all** to restore
   the columns. Panels can temporarily share tabs when space is tight.

| Gesture or key | Action |
| --- | --- |
| Shift while dragging | Keep a panel floating |
| Drag a tab along its strip | Reorder tabs |
| Drag a floating edge or corner | Resize a panel |
| Double-click a header | Maximize or restore |
| Right-click a header | Open the panel menu |
| Esc | Cancel a drag, close a menu, restore a panel or hide code |
| Ctrl+Z | Undo a layout change or undo typing in an active field |
| F6 | Focus the next panel |
| Arrow keys on a header or divider | Move, switch tabs or adjust the split |
| Shift + arrow key | Move by one logical pixel |
| Alt + arrow key | Dock to an edge |
| Ctrl+1, Ctrl+2, Ctrl+3 | Player, settings or game menu |
| Ctrl+0 | Restore the default layout |
| Ctrl+Q | Quit |

With a compatible X11 window manager, drag the empty part of the top bar
to move the application or double-click to maximize it. Wayland and other
window managers use system decorations.

## Options and saved state

Studio saves the layout, theme and selected preview on clean exit to
`$XDG_STATE_HOME/ferrebar/studio.json`, defaulting to
`~/.local/state/ferrebar/studio.json`. Floating mode uses `floating.json`.
A pending drag is discarded. Invalid layouts revert to the defaults.

| Option | Effect |
| --- | --- |
| `--floating` or `--no-docking` | Disable docking and tabs |
| `--system-frame` | Use system window decorations |
| `--mute` | Skip opening an audio device |
| `--reduce-motion` | Disable transitions |
| `--reset-layout` | Start with the default layout |
| `--no-save` | Skip reading and writing settings |

## Reuse the components

- [UI Kit](https://pkg.ferron-lang.dev/@ferrebar/ui-kit) provides controls,
  themes, icons and window chrome.
- [UI Windows](https://pkg.ferron-lang.dev/@ferrebar/ui-windows) handles
  independent panels. [UI Workspace](https://pkg.ferron-lang.dev/@ferrebar/ui-workspace)
  lays out tabs and splitters. [UI Dock](https://pkg.ferron-lang.dev/@ferrebar/ui-dock)
  adds gestures and undo.
- [model.fer](src/model.fer) handles input and commands. [chrome.fer](src/chrome.fer)
  draws headers and tooltips. [player.fer](src/player.fer) synchronizes audio.
- [main.fer](src/main.fer) registers cover art, the icon atlas and the grid.
  Run `sh assets/grid.sh` to rebuild the shader with glslc and spirv-val.
  Use `python3 assets/music.py` with NumPy and FFmpeg to regenerate the music.

## Checks

```sh
anvil fmt --check
anvil check --locked
anvil test --locked pkg
anvil build --release --locked
tests/window
tests/wayland
```

The window tests use isolated displays and temporary profiles. Install
Xvfb, xauth, xdotool, dbus-run-session, ImageMagick and Python 3 for X11.
Wayland checks use Sway and swaymsg, with optional screenshots via grim.
Screenshots and logs go to `target/`.
