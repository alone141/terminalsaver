# Terminal screensaver: handoff

This describes a working ASCII terminal screensaver so that another project can implement it, either by taking the code as it is or by porting the design. Everything described here exists in this folder and runs today.

Source folder: `C:\Users\meliksah.sagun\Desktop\CLAUDE\TerminalSaver`

## What it is

A full-screen terminal animation with seventeen interactive scenes, drawn with ASCII characters and 24-bit colour. The left and right arrow keys switch scenes; each scene reacts to the mouse and a few keys.

- Python 3.10, standard library only. No third-party packages at run time.
- Runs on Windows 10 consoles (developed on build 17763) and is written to run on Linux/macOS terminals too.
- Also packaged as one Windows exe, `dist\TerminalSaver.exe`.

## State of verification

Read this before trusting anything below.

| Checked | How |
|---|---|
| Every scene renders frames of the right size, printable ASCII only, at 10x4, 37x11 and 200x55 | `--bench`, all seventeen pass |
| No exceptions under random sizes, resizes, clicks and keys | per-scene fuzz runs during development (scripts were not kept) |
| Frame cost | 5 to 12 ms per frame at 200x55 |
| Scene switching keeps state and survives size changes | simulated cycle through all ten at changing sizes |
| The exe loads all scenes | its `--list`, `--bench`, `--snapshot` modes |

**Never checked:** the live animation in a real console. Nobody has watched it run. Real colours, motion, flicker, and real mouse and keyboard delivery (both the Windows console path and the Linux/macOS escape-sequence path) are unconfirmed. The first job for whoever picks this up is to run it in a real terminal and look.

## Run it

```text
python terminalsaver.py                    start on the first scene
python terminalsaver.py --scene rain       start on a named scene
python terminalsaver.py --list             list scene names
python terminalsaver.py --fps 30 --seed 7  frame rate, repeatable randomness
python terminalsaver.py --scene rain --snapshot 5   print one colourless 100x30 frame after 5 simulated seconds
python terminalsaver.py --scene rain --bench        exercise the scene at three sizes, print ms and bytes per frame
```

Add `--code` to start with the code panel open; with `--snapshot` it also traces a click in the middle and prints the panel. Add `--draw` to start in draw mode; with `--snapshot` it prints a frame with an element part drawn.

Global keys, owned by the engine: left/right switch scene, Tab cycles the code panel (off, code, draw), `p` pause, `h` or `?` show the banner, `q` / Esc / Ctrl+C quit. The banner (scene name plus its keys) shows on the bottom row for 7 seconds at start and after each switch.

## Layout

| File | Lines | Role |
|---|---|---|
| `terminalsaver.py` | 52 | Entry point and command line |
| `engine.py` | about 880 | Colour helpers, `Scene` base class, row encoder, input, code panel, draw tour, frame loop, snapshot, bench |
| `scenes/__init__.py` | 19 | Registry: `ORDER` list and `load()` |
| `scenes/<name>.py` | 478 to 1726 each | One scene per file, ending in `SCENE = TheClass` |

To add a scene: write `scenes/<name>.py`, add `<name>` to `ORDER` in `scenes/__init__.py`. Nothing else changes. Scenes do not import each other, which is what allowed them to be written in parallel.

## The scene contract

Defined by `class Scene` in `engine.py`. A port should keep this shape; it is the whole interface between engine and scenes.

```python
class Scene:
    name = "scene"      # short title for the banner
    keys = ""           # one-line summary of the scene's own controls, under ~55 characters

    def __init__(self, rng)            # rng is a random.Random; all randomness goes through it
    def resize(self, cols, rows)       # before the first frame and on every terminal size change
    def step(self, dt)                 # advance by dt seconds; not called while paused
    def compose(self)                  # -> (chars, fgs, bgs)
    def key(self, key)                 # a lowercase character, or "up" / "down"
    def click(self, col, row, button)  # cell coordinates; button 1 = left, 2 = right
    def features(self)                 # optional: elements for draw mode, see below
    def graphics(self)                 # optional: shapes and text in pixels over the frame, see below
```

Rules a scene must follow:

- `compose()` returns three fresh lists of `rows` lists of `cols` items. `chars` holds single printable ASCII characters (space to `~`). `fgs` and `bgs` hold colours packed as `(r << 16) | (g << 8) | b`. The engine writes the banner into the last row of the returned lists, so they must not be shared state.
- Never raise at any size, down to 1x1. `resize()` may be called repeatedly with the same or a new size; clicks can land anywhere.
- Scenes never receive left, right, Tab, `p`, `h`, `?`, `q`, Esc. Everything else, including space, reaches `key()`.
- Budget at 200x55: under about 15 ms per frame and about 60 000 output bytes per frame.

**Graphics.** A host that can draw in pixels (only the Windows screensaver) sets `scene.cell` to the `(width, height)` of one character cell before `resize()`, and after each `compose()` calls `graphics()` and draws the list it returns over the frame. In a terminal `cell` stays `None` and `graphics()` is never called, so a scene must show the same information in characters there. Positions are pixels from the top left of the grid; colours are `0xAARRGGBB`. The items:

```python
("rect", x, y, wide, tall, colour)
("line", x0, y0, x1, y1, colour, width)        # round ends
("disc", x, y, radius, colour)
("ring", x, y, radius, colour, width)
("poly", [(x, y), ...], colour)                # filled
("path", [(x, y), ...], colour, width)         # closed outline
("text", x, baseline, [(string, colour), ...], size, align, bold)
("glow", x, y, radiusX, radiusY, colour)       # soft light, alpha is its strength in the middle
```

Text is one line of runs set end to end: `align` 0 starts it at `x`, 1 centres it, 2 ends it there, and `size` is the em height in pixels. The face is not the scene's choice (see the screensaver). Digits are not all one width, so a number that changes every frame is best set one digit per item. A glow costs by its area: one half the screen wide is about 3 ms, so keep the big ones few. Only the starship scene uses this, for its telemetry strip and for the light of the sun, the flames and the lamps.

## Engine behaviour worth copying

**Output.** One frame is built in memory and written in a single `write`. `encode_row` emits a colour escape only when the foreground or background changes along the row, and skips the foreground change on spaces. Rows are compared with the previous frame as strings and only changed rows are rewritten, each prefixed with a cursor move. The screen uses the alternate buffer, hides the cursor, and turns auto-wrap off so the bottom-right cell can be written; all three are restored on exit, including on Ctrl+C.

**Why backgrounds are banded.** Each background change costs about 19 bytes. A smooth per-cell gradient at 200x55 is over 200 KB per frame, which a Windows console cannot keep up with at 20 fps. Every scene quantises sky, water and glow into a handful of bands and precomputes static layers in `resize()`, copying them each frame. Keep this rule in any port.

**Cell aspect.** A terminal cell is about twice as tall as it is wide. The koi scene works in world units of one column, with `y = row * 2`, so circles and distances come out round. Other scenes scale vertical distances by 2 where it matters.

**Input.** `Input.poll()` returns `("key", key)` and `("click", col, row, button)` events without blocking.

- Windows: `ReadConsoleInputW` through `ctypes`, with console mode set to processed input, window input, mouse input and extended flags, which turns quick-edit off so clicks reach the program. Arrow keys come from virtual key codes 37 to 40. The saved mode is restored on exit. Virtual terminal output is enabled with `SetConsoleMode` on the output handle.
- Linux/macOS: `termios` cbreak mode plus SGR mouse reporting (`ESC[?1000h ESC[?1006h`), parsed with regular expressions.
- Known limit: a terminal embedded in another app on Windows 10 build 17763 may not deliver mouse events. Keys still work.

**Scene switching.** Scene objects are created on first visit and kept, so a scene resumes where it was left. Each is resized lazily when it becomes current if the terminal size changed while it was away. Each gets its own `random.Random` seeded from the master generator.

**Code panel.** `CodePanel` in `engine.py`, toggled with Tab. It takes the bottom third of the screen (hidden below 8 rows). While it is on, every key or click passed to a scene runs under `sys.settrace`, limited to that scene's file. The panel then shows one function with the lines that ran highlighted: the last function the handler called directly that ran 3 or more lines, or the handler itself if none did. The title gives file, line, function and the input, for example `scenes/rain.py:414  strike()  <- left click at 50,10 via click()`. Between inputs, or after a scene switch, it shows the scene's `step()`. Tracing costs nothing while the panel is off. Sources are read from disk, so the exe bundles the `.py` files (see the build command below).

**Draw mode.** The third Tab state, run by `DrawTour` in `engine.py`. It is a show piece, not a real trace. Each scene's `features()` names the methods that draw its main elements, as `(owner, method name)` or `(owner, method name, dirty flag)`. The owner is the scene, or a class such as `Koi` whose instances `compose()` draws.

How a frame is built:

1. The engine composes the frame twice, once with that method swapped for a no-op. It restores the scene's random generator in between so both frames match.
2. The cells that differ are the element. They are grouped into clusters, and one cluster is followed from frame to frame, so a moving koi stays selected.
3. The rest of the scene is dimmed. The element appears cell by cell in reading order, with a yellow "pen" on the current cell and a dotted outline for cells still to come.
4. In step, the panel cursor replays the method's real line order. At the start of each round the full frame is composed once under `sys.settrace`, recording the lines that method executes for its longest call (capped at 20 000 lines). The highlight then replays that sequence one line every 0.12 s, so it visibly goes round each loop. The three lines before it glow faintly, each `for` or `while` header shows an amber `loop n/total` counter, lines already run are green and the rest grey. Sequences longer than 90 steps play whole loop passes from the start (about 60%) and the end (about 40%) and skip the passes between. The counter jumps and the title shows `>> skipping loop passes`. The reveal follows the position in the full recorded sequence, so cells catch up during a skip. A round lasts at most about 11 seconds plus a 2.5 second hold.
5. After a short hold it moves to the next feature. A later round of the same kind picks a different element, such as another koi or balloon.

Panel placement and fallbacks:

- The panel moves to the top or bottom, whichever hides less of the element.
- An element missing from the screen (no whale right now) is skipped after 0.6 s.
- When a method only runs while a cached layer is rebuilt, the dirty flag names the scene attribute that forces the rebuild. Snow uses `frontDirty` for its cabin, pines and snowmen.
- A scene with no `features()` shows the whole frame and walks through `compose()`.

Draw mode cost 2 to 9 ms per frame at 200x55 in testing. Campfire's flame drawing was moved from inline code in `compose()` into `draw_fire()` for this; its output is unchanged.

**Timing.** Fixed time step of `1 / fps` (default 20). The loop sleeps to a running deadline and resets the deadline if a frame overruns.

## The scenes

| Name | Class | View | Scene keys |
|---|---|---|---|
| `koi` | `Pond` | Top-down pond: koi with a follow-the-leader spine and seven colour varieties, lily pads, ripples, shadows | click or `f` feed, right-click or `s` splash, `+`/`-` koi |
| `rain` | `RainyNight` | City skyline, flickering windows, lamps, three rain layers, puddles, lightning, cat, neon sign, cars | up/down rain, click bolt, right-click window or heavy drop, `w` wind, `c` car |
| `snow` | `Mountain` | Ridges, pine forest, cabin with smoke, aurora, accumulating snow, fox and skier | up/down snowfall, click shakes a pine or builds a snowman, right-click plants a pine, `w` gust, `a` aurora |
| `campfire` | `Campfire` | Heat-simulation fire, sparks, smoke, tent, kettle, marshmallow, owl, fireflies, shooting stars | up/down fire, click log or fireflies, right-click shooting star, `m` marshmallow |
| `space` | `DeepSpace` | Parallax stars, nebula, ringed planet with moon, comets, satellite, pulsar | up/down drift speed to warp, click comet, right-click supernova, `n` new sky, `w` warp |
| `lighthouse` | `Lighthouse` | Sweeping beam, wave layers with spray, moon path, ships, gulls, buoy, whale, fog, storms | up/down sea state, click boat, right-click horn or whale, `f` fog, `b` beam speed |
| `sakura` | `Garden` | Cherry tree shedding petals, stream and pond, bridge, lantern, torii, pagoda, cat, day-to-evening cycle | up/down wind, click shake or ripple, right-click butterfly or bird, `g` gust, `t` time of day |
| `deepsea` | `DeepSea` | Dark banded water, light shafts, pulsing jellyfish, fish schools, anglerfish, kelp, vent, whale or submarine | up/down depth, click jellyfish or bubbles, right-click sonar ping, `w` whale, `s` submarine |
| `balloons` | `Balloons` | Sunrise sky, striped hot air balloons with burners, fields, windmill, river, sheep, banner plane | up/down wind, click launch or burner, right-click land or birds, `t` time of day |
| `train` | `NightTrain` | Compartment window with parallax landscape in ring buffers; bridges, tunnels, stations, oncoming trains | up/down speed, click wipe or fog, right-click whistle, `t` `s` `b` `x` `r` `f` events |
| `forest` | `Forest` | Misty daytime forest: layered trunks, light shafts, falling leaves; deer, rabbits, squirrels, a fox, a hedgehog and a woodpecker come and go | up/down mist, click rustle, right-click acorn, `d` `r` `f` `s` `h` animals, `b` birds, `w` breeze |
| `war` | `War` | Medieval siege: a host musters, trades arrow volleys and trebuchet stones with a castle, meets a sortie in melee, then one of ten endings plays (stormed, repelled, relief riders, truce, single combat won by either side, downpour, nightfall, dragon, crows) | click volley, right-click stone, `v` volley, `t` trebuchet, `e` end the battle now, `n` new battle |
| `constantinople` | `Constantinople` | The last night of the 1453 siege, seen from the Ottoman camp: the Theodosian walls, Hagia Sophia, the Golden Horn and its chain, ships on the ridge, the great bombard, janissaries at the breach and the ladders. One of six stories is the climax (the bombard opens the wall, the ships reach the Horn, the Kerkoporta is open, the eclipse and the light leaving the dome, the emperor's last charge, Giustiniani carried off); the city falls at dawn | click arrows from the wall, right-click or `b` bombard, `e` climax now, `n` new night |
| `modern` | `ModernWar` | A river crossing fought over one bridge between two invented forces: tanks, guns, infantry in bounds, helicopters, jets, tracers and flares, with a ruined town on the far bank. One of eight endings plays (breakthrough, held, air strike, counterattack, bridge blown, paratroops, ceasefire, stalemate) | click shell, right-click jet, `f` flare, `e` ending now, `n` new battle |
| `dogfight` | `Dogfight` | A fight between two invented sides' propeller fighters over a sliding coastline that never ends: planes steer themselves onto each other's tails, fire tracers, trail smoke, burn, go down, and pilots bail out; fresh fighters keep arriving and the luck drifts between the sides. Guns on the land and ships on the water put flak up at enemies overhead. Every 14 to 24 s one event: a bomber raid from either side, a flight of five, a pair of aces, a weather front, or the light moving on. Sets `wantRows = 96`, so the screensaver gives it a finer grid; it scales every distance by rows / 54 and uses larger drawings with sixteen headings from 76 rows up | click flak burst, right-click send a fighter, `e` next event now, `n` new sky |
| `summit` | `Summit` | The view up a snowy ridge from on it: the crest runs from the bottom of the screen to a shoulder and along the skyline to the summit at the upper right, with a shadowed face, far ranges and valley cloud to the left. The sun comes up behind the mountain with its rays out, crosses a deep blue sky and sets beyond the far ranges; dusk turns the snow pink, and night brings a moon, stars and headlamps. Wind blows snow off the summit ridge, the snow glints, birds cross. Roped teams of climbers walk in from the foreground, large and seen from behind, shrink with distance as they follow the trail, cross the skyline, stand on the summit by their flag and come back down. After three to eight quiet minutes it erupts: it rumbles and sheds avalanches while the climbers hurry down, the summit is blown off, boulders come down the face, lava fountains and runs down the gullies toward the viewer, the snow melts from the top down, an ash cloud with lightning spreads and ash falls; then the lava crusts over, a blizzard brings the snow back, the crater fills and the climbers return | click avalanche, right-click sends a team up, `e` or space erupts now, `n` new mountain |
| `starship` | `Starship` | One loop of the Starship system seen from the side, cut from camera to camera like a launch broadcast, with its strip of telemetry along the bottom: for the booster on the left and the ship on the right the lit engines, speed, altitude, LOX and CH4 left and a small outline that leans as the craft does, with the mission clock and the event between them. The booster falls engines-first, runs its landing burn on 13 engines then 3, slides between the tower's open arms and is caught at sunrise; the arms set it on the mount; the ship crosses the night side in glowing plasma and falls into the sunrise under one unbroken camera, the glow dying and the sky turning from black to blue as it settles belly-down, then flips upright and is caught in the morning; the arms stack it; the rest of the day goes by in seconds; frost climbs the tanks under floodlights; flame deflector water, ignition in rings, liftoff before dawn, hot staging, booster flip and boostback over the curve of the Earth. All light follows from the height of the sun (`DAY`, `Light`, `Grade`), and `shot()` picks the camera. Lengths and event times are the real ones; the landing, both catches and the first ten seconds of the climb run in real time and the rest is compressed (the clock of the ship's fall eases in and out of real time), 199 s in all. The entry view and the figures of a craft out of sight are a sketch. The screensaver draws the strip and soft light in pixels through `graphics()`; a terminal gets the figures in characters at the top left. Sets `wantRows = 120` and `wantSeconds` to a whole loop | click gulls, right-click vapour, `n` or space next step, `t` telemetry |

Some scenes accept a few more keys than fit in the banner; each scene's module docstring lists them. Several drop their larger props on small terminals (for example the night train shows only glass below 28x12).

`scenes/koi.py` is the smallest scene and the reference for code style. `scenes/rain.py` and `scenes/snow.py` are good examples of a side view built from precomputed static layers plus particles.

## Claude app backdrop

`tools/make_backdrop.py` turns the koi pond into an animated SVG for a Claude desktop app mod (`koi-pond-backdrop`), which draws it behind the app with a dark pond colour theme.

- **Koi:** smooth vector koi in five varieties (kohaku, showa, ogon, sanke, asagi), with patches clipped to the body, a fluttering tail and pectoral fins. Each moves along a smooth closed loop with CSS `offset-path`. (An earlier version used the scene's ASCII koi art; it read as too rough behind text.)
- **Calm:** a dark veil over everything and reduced opacities keep it quiet behind text; the mod frosts panels at 80% with a 22-point blur.
- **Water, glints, pads:** water bands, glint shimmer (three frames cross-fading) and lily pads follow the scene's colours.
- **Ripples:** dotted circles that grow and fade.
- **Size:** the SVG is about 17 000 characters, kept under the desktop app's limit of about 55 000 for scenes built from many short tags.
- **Verification:** checked in headless Chrome screenshots and the mod's own tests. It has not been seen in the app yet.

```text
python tools/make_backdrop.py <mod folder>
```

## Windows screensaver

`screensaver.py` shows the same scenes as a real Windows screensaver: a borderless window on every monitor, drawn with GDI through `ctypes` (still standard library only). The scene files are untouched.

- **Graphics.** `Painter` draws a scene's `graphics()` with GDI+ (through `ctypes`, flat API), antialiased, in Bahnschrift (Segoe UI or Arial where that is missing). `Screen.tick` draws the text grid on one bitmap as before; when there are items it copies the rows that changed, plus the rows the items touch or touched last frame, to a second bitmap (a 32-bit DIB section, which GDI+ draws on about four times faster than a device bitmap), draws the items there and shows that. The items fade with the scene. Where GDI+ will not start, scenes get no `cell` and fall back to characters. The starship strip costs about 2 ms a frame at 1920x1080. A `glow` goes round GDI+: it is a small round picture stretched over the place with `AlphaBlend`, cut to what is on the screen.
- **Text grid.** `Screen.draw_rows` paints the backgrounds of the changed rows as one small picture, a pixel per cell, stretched up with `StretchDIBits`, and then the text in runs of one colour on one background. Both bitmaps are DIB sections. This is about 40% faster than painting run by run, which is what makes 120 rows possible.
- **Frame budget.** 20 frames a second leave 50 ms for the scene, the grid and the graphics together. The starship scene's heaviest stretch, liftoff, takes about 35 ms on average and 41 ms at the 95th percentile at 1920x1080 on the machine it was made on; setting the scene up takes half a second, once, while the screen is black.

- **Self-playing.** Nobody is at the keyboard, so a `Player` presses each scene's keys and clicks random cells every 4 to 11 seconds, from the per-scene `ACTIONS` table. Level keys (up/down) stay within one step of the scene's starting level.
- **Rotation.** `Show` plays the scenes in a shuffled order, 90 seconds each, fading through black. A scene class may set `wantSeconds` to stay longer (at most 300); only the starship scene does, so that a whole loop is seen. Each monitor starts at a different point in the order. A scene keeps its state between visits.
- **Grid.** About 54 text rows on any resolution, in Consolas; the font size follows the screen height.
- **Exit.** Any key, click, wheel turn or mouse movement of more than 10 pixels closes it.
- **Switches.** `/s` or nothing runs it, `/p <hwnd>` draws in the preview box of Screen Saver Settings, `/c` says there are no settings.
- No banner, code panel or draw mode.
- **Detail.** A scene class may set `wantRows` to the full-screen row count it is drawn for (the default is `TARGET_ROWS`, 54). The screensaver picks the font to match when that scene comes on, during the fade, and resizes the scene to the new grid. The dogfight scene sets it to 96 and the starship scene to 120.
- **Memory.** A scene with a `history` list has it loaded from and saved to `%LOCALAPPDATA%\TerminalSaver\NAME.txt`. The war scene uses this so an ending is not repeated within five locks, the constantinople scene so a story is not repeated within three, the modern scene so an ending is not repeated within four, and the dogfight scene so an event is not repeated within three. A failed read or write is ignored.
- **One file per scene.** The file's own name picks the scenes: `TerminalSaver.scr` rotates through all of them, `TerminalSaver-forest.scr` shows only the forest, `TerminalSaver-koi-rain.scr` rotates those two. The copies are identical inside, so renaming one is enough.

Build and install, on Windows:

```text
tools\build_scr.bat
```

This writes `dist\TerminalSaver.scr` and one `dist\TerminalSaver-NAME.scr` per scene (not kept in git). Right-click one and choose Install (or Test); each installed file is a separate entry in Windows' screensaver list. To share one, send that file; Windows SmartScreen will warn that it is unsigned, and the recipient chooses "More info", "Run anyway".

**Verification.** The `Player` and `Show` logic was run on Linux: 15 simulated minutes per scene at five times the normal action rate, with no exception and no growth in frame cost. The Win32 window code has **not** been run at all. It was written on Linux, so the first build on Windows is its first test.

## Building the exe

PyInstaller 6.22.3 was already installed on the development machine.

```text
python -m PyInstaller --onefile --console --name TerminalSaver --collect-submodules scenes --add-data "scenes\*.py;scenes" --add-data "engine.py;." --paths . --distpath dist --workpath build --noconfirm terminalsaver.py
```

`--collect-submodules scenes` is required: the registry imports scenes by name at run time, so PyInstaller cannot find them on its own. The two `--add-data` options ship the source files for the code panel; without them the panel says "source file not found". The single-file exe unpacks to a temp folder on each start.

## If the other project ports instead of reusing

Suggested order, smallest risk first:

1. Terminal layer: alternate buffer, cursor hide, wrap off, restore on exit; `encode_row` with run-length colour changes; changed-row diffing.
2. Input: keys and arrows first, then mouse. Test this on a real console early, because it is the part that has never been confirmed here.
3. The `Scene` contract, the registry, the frame loop with lazy per-scene resize, the banner.
4. `snapshot` and `bench`. These were the only way scenes were checked during development, and they make each scene testable without a terminal.
5. Port `koi` first as the reference, then the rest one file at a time. They are independent.

Things that are easy to get wrong:

- Smooth gradients. Band them, or output volume explodes.
- Sharing lists between frames. `compose()` must hand back fresh rows.
- Tiny sizes. Divisions by `cols` or `rows`, and props placed at fixed offsets, fail at 1x1 unless guarded.
- Leaving the console in mouse mode or with quick-edit off after a crash. Restore in a `finally`.

## Open items

- Watch every scene live in a real console and tune colours and speeds. Nothing visual has been confirmed.
- Confirm real mouse clicks on Windows and on Linux/macOS.
- The banner is cut at the right edge on terminals narrower than about 105 columns, which can hide the `p` / `h` / `q` hints.
- No automated tests are kept in the tree; `--bench` is the only check. The fuzz scripts used during development were scratch files and are gone.
- No 256-colour fallback for terminals without 24-bit colour.
- The folder is not a git repository.
