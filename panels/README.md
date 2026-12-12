# Studio Panels

Four dockable panel bodies built with [ui_kit](https://github.com/ferrebar/ui-kit). The package is
pure Ferron and uses `draw`, `ui` and `ui_kit`.
A single `Panels` value supplies the player, profile settings and pause menu
previews. It keeps independent appearance and component visibility
for each kit.

## Host integration

Keep one model across rebuilds and pass the available **content** dimensions
in logical units. The host draws the window, panel headers and dotted grid,
routes input, and decides which bodies to display.

```fer
use ui.view.View
use ui.style.Style
use studio_panels.{Panels, Msg}

pub fn workspace(cx: mut View[Msg], p: Panels) -> Unit {
  cx.row("workspace", Style.new().gap(10))
  p.render(mut cx, "parts", 211, 438)
  p.render(mut cx, "sample", 421, 438)
  p.render(mut cx, "look", 259, 438)
  cx.end()
}
```

Start with `var p = Panels.new()`. Dispatch panel messages with
`p.update(msg)`. Use `Msg.Host(action)` for the surrounding chrome. The
panel reducer ignores those messages. Switch previews with
`p.switch_kit(i)` for player (0), settings (1) or game (2). Read
`p.title()`, `p.accent()` and `p.filename()` to update the host.

| Key | Minimum tested width | Content |
| --- | ---: | --- |
| `parts` | 156 | Grouped visibility toggles |
| `sample` | 236 | Centered card on transparent background |
| `look` | 170 | Title, accent, radius, padding and animation |
| `source` | 165 | Live Ferron fragment with soft wrapping |

Keep each key unique in its parent. Each body scrolls independently at
small heights, tested down to 100 logical units. To highlight an element,
call `p.hover_part(local_y, width, height)` with coordinates relative to the
components body. Pass -1 on leave. Rebuild if the method returns true.
The highlight is suppressed when the components list needs scrolling.

## Assets and state

Register three landscape textures in slots 1–3, or change the first
contiguous ID with `p.set_art(first)`. Reserve slot 4 for
`ui_kit.icons.atlas()` and material 1 for the optional level meter.
`dark` changes the palette, `shadow` controls the card shadow and `grid`
records the host's grid preference.

The player starts on the blue theme at 1:14 of the first track, paused.
The host owns the audio device, clips and playback clock. Read `track`
(0–2), `playing`, `gain()` and `position` after updates. Write back the
normalized playback position as it advances. Durations are 218, 184 and
206 seconds. The requested `volume` survives muting. The settings and game
buttons record `saved_profile` and `saved_game` in memory. A host can
persist those values and display `status`.

## Generated source

`p.source()` returns a simplified view function body with the selected
components, palette, current values and typed messages. The source panel's
line wrapping is display-only. Use the following context to compile a
fragment. Keep the imports that the chosen preview needs.

```fer
use draw.Color
use ui.view.View
use ui.style.Style
use ui.motion.{Motion, Property}
use ui_kit.{Kit, Item}
use studio_panels.{Msg, edit, volume, seek}

pub fn preview(cx: mut View[Msg]) -> Unit {
  // Insert the current p.source() here.
}
```

Use the full `p.render` path for the responsive layouts, SVG-like icon
masks and component highlighting. The snippet includes no window or audio
setup.

## Verify

Run with Ferron and Anvil 0.11.0-alpha.5. The tests use headless font
metrics and synthetic input.

```sh
anvil fmt --check
anvil check --locked
anvil test --locked
```
