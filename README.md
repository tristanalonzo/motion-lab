# motion-lab
A growing collection of micro-interactions and UI motion studies, built one experiment at a time.

## Running it

The site loads each experiment's files when you reach it, and browsers block that for files opened by double-clicking. So run a tiny server in this folder:

```
py serve.py
```

Then open http://localhost:8000. `serve.py` is `py -m http.server` plus one header that stops the browser keeping old copies of files, so a change to a CSS or JS file always shows on a normal reload. (`py -m http.server` still works; Firefox just sometimes shows a stale file until Ctrl+Shift+R.) GitHub Pages serves it the same way, so what you see locally is what goes live. Links like `localhost:8000/#001` open straight to an experiment.

## Experiments

- [000 — tristan’s motion lab](000-intro/) — the front page: what this lab is
- [001 — submit button](001-submit-button/) — black iOS-style Submit button with a springy press

## Adding one

1. Make a folder `NNN-name/` with `markup.html`, `style.css`, `script.js`, `about.html`, `README.md`.
2. Add one line to `site/experiments.js`.
3. Run `py check.py`. It checks every experiment against the contract and lists what's off: `ERROR` lines break a rule, `warn` lines are worth a look. It also runs before every commit, and on GitHub after every push.

What goes in each file: AGENTS.md, "The experiment contract".

---

## Shared: the stage

`site/stage.js` + `site/site.css` — the middle of the screen. One experiment at a time, each in its own sealed box (a shadow root) so its CSS can't leak.

| From | To | Duration | Easing | What moves |
|---|---|---|---|---|
| experiment shown | another one selected | 250ms | `ease` | the current one fades out right away |
| selected | loaded | 150ms rest + load | — | nothing: waits for the list to rest, then fetches files (instant if preloaded) |
| loaded | shown | 250ms | `ease` | the new one fades in |
| loading | "loading" shown | 250ms | `ease` | only if loading takes over 400ms |
| anything | planned item selected | 250ms | `ease` | "coming soon" fades in |

**Decisions**
- **Fade out on select, fade in when settled.** The middle never shows the wrong experiment under the selected number, even mid-scroll.
- **150ms rest before loading.** Scrolling fast past 20 items loads none of them. It's shorter than the list's 450ms slide, so the experiment arrives while the list is still landing.
- **"loading" waits 400ms.** Most loads are instant; a word that flashes for 50ms reads as a glitch.
- **Neighbours preload, but don't run.** Their files are fetched so stepping to them is instant. Running them early would start their animations off screen.
- **Files are remembered, failures aren't.** When an experiment breaks, its files are forgotten, so fixing the file and stepping away and back is enough; no page refresh. The browser keeps a broken script.js under its address forever, so the retry asks for `script.js?retry=1` instead: same file, new address.
- **Every box keeps 24px clear inside its edges** (`--stage-gutter`). Without it, anything wider than a phone screen ran right up to the edge (000's text did). 24 is the title's inset, so on a phone text lines up under the title. It's padding, so an experiment's background still fills the whole box, and `padding: 0` on `:host` turns it off.

**Rough edges**
- Leaving and coming back always starts the experiment fresh. Nothing is remembered between visits.
- A broken experiment's second try only refetches its own three files. If its script.js imports another file of its own and that's the broken one, refresh the page.
- A working experiment's script.js is still remembered: edit it and you need a refresh to see the change. CSS and markup changes show on the next visit.

## Shared: the list

`site/nav.js` + `site/nav.css` — scroll (or press ↑/↓, or swipe on a phone) to step through experiments one at a time. The selected one slides to the middle, turns black, grows from 12px light to 14px regular, and steps right. Only it shows a number: one counter in a light grey window on the middle row, whose digits spin like slot machine reels as you step. A black pointer on the screen's left edge aims at it. Under 900px wide, the list and pointer move to a 180px strip along the bottom and the experiment centers above it.

| From | To | Duration | Easing | What moves |
|---|---|---|---|---|
| page loading | rows in place | 800ms each, 200ms wait, 60ms apart | `cubic-bezier(0.22, 1, 0.36, 1)` | each row slides 32px in from the right and fades up, starting at the row the page opened on and spreading out from it in both directions |
| item selected | next/previous selected | 450ms | `cubic-bezier(0.22, 1, 0.36, 1)` | list slides one row (36px); old item fades to grey, 14px → 12px, regular → light (400 → 300), steps 18px back left; new one the reverse |
| counter on one number | counter on the next | 650ms, +140ms for each reel further right | `cubic-bezier(0.2, 0.75, 0.3, 1.1)` | only the reels whose digit changes spin: one full turn (ten digits) plus the change, 22px per digit, clunking a few px past the stop and back. A smear above and below each digit clears over the first 380ms. 004 → 005 spins the last reel; 009 → 010 spins the last two, the tens stopping first |
| pointing | switching | 140ms | `cubic-bezier(0.4, 0, 0.2, 1)` | pointer sinks back flat: 22px sharp point → a shallow 4px arc along the edge |
| switching | pointing | 200ms after the switch, then 380ms | `cubic-bezier(0.34, 1.3, 0.64, 1)` | tip grows back out, pokes ~0.5px past 22px, settles. Done by ~580ms, just after the list lands |
| mouse off the rows | mouse on the rows | 220ms | `cubic-bezier(0.22, 1, 0.36, 1)` | hover focus: other rows shrink 12px → 10.5px; the selected row goes regular → semibold (400 → 600) |
| mouse on the rows | mouse off the rows | 450ms | `cubic-bezier(0.22, 1, 0.36, 1)` | the same, in reverse |

**Decisions**
- **One counter, not a number per row.** Every row's own number is hidden; a single counter sits on the middle row where the selected number would be. The rows can only fade their numbers in and out, which reads as a swap. A counter that spins reads as counting, and the digits that don't change sit still, so you can see which part of the number moved.
- **A slot machine, so a full turn.** The first version rolled one digit per step, in step with the list: tidy, but an odometer. A reel spinning past all ten digits before it lands is what makes it a slot machine. Each reel has a spare turn at both ends; to spin, it heads for the same digit one turn on, then hops back to the middle copy once it stops, where the hop can't be seen.
- **The number lands after the list.** 650ms against the list's 450ms: the list arrives, then the number clunks in. Spinning in step with the list made it read as part of the slide instead of its own event.
- **Reels stop left to right.** Like a real machine. Only shows when two digits change at once, like 009 → 010.
- **The clunk is in the easing.** The curve's last number (1.1) carries the reel a few px past the stop and back, the way a real reel kicks against its stop. No extra code for it.
- **A smear instead of a real blur.** A blur filter smears sideways too; two faint copies of each digit above and below it smear only along the spin. It's on for an instant and fades out in 380ms, before the reel slows enough to read.
- **A grey window, not a border.** Light grey fill, the same as a pressed keycap. The grey also fades over the digits at the top and bottom, so a digit spinning past sinks into the window like it's on a drum.
- **Mashing doesn't wind it up.** Only a reel at rest starts a new turn. One already spinning just heads for the new digit, so holding ↓ keeps it spinning instead of piling up turns.
- **009 → 010 spins forward, not back.** A plain 0–9 strip would rewind 9 → 0 all the way back down. The ones reel holds a digit for every number in the list instead, so it always turns the same way the list moves.
- **The rows' numbers are hidden, not gone.** They still hold the 23px box that keeps the names lined up, and screen readers still read them. The counter is marked as decoration.
- **Hover focus only moves type, not rows.** Every row keeps its 36px, so nothing slides out from under the mouse while you aim at it.
- **The row under the mouse doesn't shrink.** It stays at 12px while the rest drop to 10.5px, so what you're aiming at holds still. The selected row still gets the weight, so you always see both where you are and where you're pointing.
- **It grabs fast and lets go slow.** 220ms in, 450ms out: the same split as the keycaps, out fast and back slow.
- **The rows are the trigger, not the column.** The list's column runs the full height of the screen, and focus firing on empty space looks like a bug.
- **Numbers keep a fixed 23px box.** Without it, a shrinking number pulls its name left, and sweeping the mouse down the list makes every name wiggle by 3px.
- **Mouse only.** A phone counts a tapped row as hovered until the next tap, which would leave the list stuck shrunken. `@media (hover: hover)` keeps phones out.
- **The pointer never moves; the list comes to it.** The selected row always lands on the middle, so the pointer can stay pinned there.
- **The pointer reacts first, then lands last.** It starts sinking the instant you switch, ahead of the text, but grows back slowly enough to finish ~130ms after the list. The first version finished before the text (70ms flat, 200ms back), but it was so fast the morph read as the point just appearing.
- **Slow, steady growth instead of a stab.** 380ms with a gentle curve, so you watch the point grow out of the arc. The old 1.5 overshoot curve did most of its travel in the first few frames, which is why it looked like a pop.
- **It rests flat for about 60ms.** From 140ms (fully flat) to 200ms (starts pointing). Tried 100ms, which felt like it hung there too long; 60ms still reads the flat shape as its own moment.
- **Flat while you're moving, sharp when you stop.** Every step restarts the 200ms wait, so a long scroll keeps it flat and it only points at the row you land on.
- **Flat, not just rounded.** A rounded bump (15px) still read as pointing at something mid-switch. Pulled back to a 4px arc, it reads as "not aiming at anything right now", so the point coming back means "here".
- **The morph works like the cursor's.** Both shapes are 4 curves in the same order, so each point slides to its partner. The flat arc has no corner at its middle; the point has one.
- **Light and small around it, regular and full size on it.** The selected row stands out by contrast with the rest instead of by shouting in bold, which reads calmer and more like Apple's own lists.
- **Size and weight animate instead of snapping.** Inter loads as one "variable" font covering weights 300 to 700, so the weight can pass through every step in between. San Francisco on a Mac does the same.
- **Selected steps right 18px.** Moves the selected row away from the pointer, so the two read as pointer and target, not one shape.

- **The wave starts on the row you arrived on.** Open `#005` from a link and the wave runs *up* the list from 005, not down from 000, so the row you came for is the first to land instead of the last. The rows either side of it follow together, then the ones beyond those, spreading out both ways. On the front page the row you arrived on is 000, so the wave runs straight down the list exactly as it always did — the common case is unchanged, which is why the timing didn't need retuning.
- **Rows come in 60ms apart but take 800ms each.** Each row starts long before the one above it has landed, so they read as one wave rolling down, not a queue of separate moves.
- **32px in from the right, not further.** Just enough to read as "arriving". Further and the faded rows at the bottom are still visibly sliding after the top has settled.
- **A CSS keyframe animation, not a transition.** A transition needs something to change; a keyframe animation plays by itself the moment the row appears.
- **100px of scrolling = one item, no pause.** 100px is one mouse-wheel click in Chrome. A steady trackpad scroll steps evenly instead of stopping after each item.
- **One item per scroll event, at most.** A single huge flick still only moves one item, so the list never jumps over a row.
- **Only the middle row is solid.** Even the neighbours are slightly faded, so the black one is the only thing that reads as "selected".
- **Hover goes darker grey, not black.** Only the selected item is ever pure black.
- **Only the selected row is a Tab stop.** With hundreds of rows, Tab would otherwise take forever to get past the list. ↑/↓ move between rows.
- **Every step is announced.** Key, wheel or finger, each step sends a `lab:step` event on `window` before it moves, carrying the direction. The readout in the corner listens for it. It's sent here because here is where the rules already live about when an event counts; anything else that wants to react to a step can listen without this file knowing about it.
- **Experiments can keep a key, the wheel or a drag.** If an experiment calls `e.preventDefault()` on it, the list ignores that event. Arrows inside text boxes and sliders are left alone automatically.
- **Phones get the same list, moved to the bottom.** Not a different menu: same rows, same pointer, same slide, so the site feels like one thing at any size. The bottom is where thumbs are, and it leaves the experiment the top of the screen.
- **Swipe anywhere, not just on the list.** "Scroll down" on the front page should work wherever your thumb lands. Every 40px of drag is one row, the same "add it up, step at a threshold" idea as the wheel, so a long swipe steps through several rows evenly.
- **Finger up = next.** The same direction as scrolling a normal page down.
- **Back goes to where you were, not off the site.** `site/main.js` keeps the address bar in step with the list. A click on a row or the title is one Back step. Scrolling isn't one step per row: a burst of scrolling, keys or swipes (each step under 1000ms after the last) is one step, so you can scroll past five rows and still get back in one press. Stop for a second and the next scroll starts a new step.
- **The address bar is the judge.** If the address already names the experiment being selected, the browser has done its part (opening the page, Back, Forward, a typed or clicked `#link`), so nothing is added. That one check covers all of them.
- **Taps go through.** Only a drag steps the list, so tapping a button in an experiment still works, and tapping a row selects it.

**Rough edges**
- A trackpad flick keeps coasting after your fingers lift, so it can carry you several items past where you meant to stop.
- A swipe steps rows but doesn't fling: the list doesn't keep coasting after your finger lifts, like a real page would.
- The front page says "press ↓", which means nothing on a phone.
- Only tested with simulated touch in Firefox, not yet on a real phone.
- Back steps through experiments now, but the list slides there like any other step, so a jump back from 005 to 001 slides four rows at once.
- The 1000ms pause is a guess. Scroll slowly enough and every row becomes its own Back step.
- The pointer doesn't join the slide-in on load. It's just there from the start.
- Hover focus also fires on rows faded out to invisible, because they can still be hovered.
- Hover focus is mouse only. Tabbing to the list with the keyboard doesn't trigger it.
- Under reduced motion, hover focus snaps instead of easing. It still happens, because it's a size change, not a movement.
- `--nav-number-width` is measured for Inter. On a Mac the numbers use San Francisco, which hasn't been checked; a number wider than 23px would still jiggle a little.
- Safari can't set an SVG path's shape from CSS, so the pointer stays sharp there and never morphs.
- The selected name is bigger and heavier, so it grows to the right as it's selected.
- The counter assumes every number has the same number of digits as `000`. A four-digit number would lose its first digit.
- The grey window sits 10px from the selected name, tighter than the 16px gap the other rows have.
- Holding ↓ restarts the spin on every step, so the number keeps spinning and only lands when you let go. Fine for six rows; untested on a long list.
- Under reduced motion the digits just change, with no spin.
- Reels stopping left to right can't be seen yet: with six experiments only the last reel ever changes.
- The counter doesn't shrink with the other rows on hover; it only gets heavier, like the selected name.

## Shared: the toolbar

`site/toolbar.js` + `site/toolbar.css` — a white pill at the bottom middle holding round buttons about the open experiment. Three so far: an **i**, which opens the about panel (its own section below); a **reset** arrow, which reloads the experiment fresh; and `</>`, which links to the experiment's folder on GitHub in a new tab. The buttons are in `index.html`; toolbar.js re-points `</>` on every switch and runs reset, about.js looks after the **i**. On phones it sits just above the list's strip.

**How reset knows there's something to reset.** stage.js takes a snapshot of every `data-state` in the experiment right after `mount()`, then watches them. The moment they stop matching the snapshot, it sends a `lab:resettable` event and the button lights up; when they match again (or you switch away), it greys out. Clicking it throws the experiment's box away and builds a fresh one from the same files, exactly like arriving. Experiments don't do anything for this: keeping their state in `data-state` is already the rule.

| From | To | Duration | Easing | What moves |
|---|---|---|---|---|
| resting | hovered / focused | 300ms | `cubic-bezier(0.3, 1.3, 0.5, 1)` | button grows 40 → 46px (a touch past, then settles); the pill and the buttons beside it make room; a light grey circle fades in behind it (plain `ease`) |
| resting | hovered / focused | 300ms | `cubic-bezier(0.3, 1.3, 0.5, 1)` | `<` and `>` slide apart ~2px each; `/` stays put |
| resting | hovered / focused | 300ms | `cubic-bezier(0.3, 1.3, 0.5, 1)` | the dot of the **i** hops up ~1.2px; the ring and the stem stay put |
| resting | hovered / focused | 500ms | `cubic-bezier(0.3, 1.3, 0.5, 1)` | the reset arrow winds back 40° |
| resting | hovered / focused | 80ms wait + 200ms | `ease` | the button's word ("view code", "reset") fades in and rises 4px, above the pill |
| hovered | resting | same, with no wait | same | the reverse, from wherever it is |
| any | pressed | 100ms | `ease` | button squashes to 0.92× |
| real experiment | planned one | 250ms | `ease` | button fades to 35%. Stops reacting straight away |
| planned one | real experiment | 250ms | `ease` | fades back to full, clickable straight away |
| reset: nothing to reset | experiment changed | 400ms wait + 250ms | `ease` | reset fades up from 35% to full. Clickable straight away |
| reset: changed | back as it started, or switched away | 250ms, no wait | `ease` | reset fades back to 35% |
| reset: clicked | — | 500ms | `cubic-bezier(0.3, 1.3, 0.5, 1)` | the arrow spins one full turn anticlockwise (a touch past, then settles) |
| reset: clicked | fresh experiment | 250ms out, 250ms empty, 250ms in | `ease` | the old one fades out, the stage stays empty a beat, the fresh one fades in |

**Decisions**
- **Buttons grow by width, not by scale.** A scaled button just gets drawn bigger and covers its neighbours. A wider one takes up more room, so the buttons beside it slide over and the pill stretches to fit, which makes the row feel like one piece.
- **The pill is placed by its middle.** So it grows evenly in every direction, not just upwards from the bottom edge.
- **All plain CSS transitions.** They already turn around mid-way if you leave halfway through, so nothing here needs JS.
- **Same overshoot curve as the cursor's morph.** The grow pops a touch past and settles, so it feels like it belongs to the hand that's on it.
- **`<` and `>` move with the grow, same timing.** The button and the icon open up as one gesture. The **i**'s dot hops on the same timing, for the same reason.
- **Every button's icon gets a move of its own.** Same rule as the corner links: a shared hover would make the row feel like a menu instead of a set of tools.
- **A grey circle shows up on hover.** On a white pill, a white button growing would be invisible. The fill shows the button's edge right when it changes.
- **The label waits 80ms, like the cursor's hand.** Both answer the same pause, so they arrive together.
- **A very soft shadow, in two layers.** A tight one draws the edge, a wide faint one lifts it off the page.
- **Planned experiments grey it out instead of hiding it.** The toolbar doesn't jump around as you scroll. A link with no `href` also can't be clicked, tabbed to, or make the hand.
- **The grey-out fades in 250ms, same as the experiment.** The button changes at the same pace as the thing it belongs to, so the two read as one switch.
- **New tab.** Clicking through to the code shouldn't lose your place in the lab.
- **Reset watches `data-state` instead of asking experiments.** The other option was a new rule: every experiment tells the site "there's something to reset now". That's code in every experiment, forever, and easy to forget. `data-state` is already where every experiment keeps its state, so the site can just look.
- **"Changed" means "different from how it started", not "something happened".** 001 goes idle → pressed → idle. After you let go it looks exactly as it started, so there's nothing to reset, and the button says so.
- **Lighting up waits 400ms; greying out doesn't.** Without the wait, every quick press on 001 would flash the reset button on and off. 400ms is longer than a tap and shorter than you'd notice on something that really changed.
- **Reset reloads, it doesn't rewind.** Building a fresh box is the same path as arriving, so it can't half-work. Asking each experiment to undo itself would be a reset function per experiment, each with its own bugs.
- **An empty beat between old and fresh (250ms).** A crossfade from "changed" to "fresh" looks like the experiment morphing. A gap reads as "gone, and back from the start". Set `--reset-gap` to 0 to see the crossfade.
- **The arrow counts its turns.** Each click adds one to `--turns` and CSS rotates by it, so every click is one more turn the same way. Flipping between two angles would spin it backwards every other click.

**Rough edges**
- Neither built experiment really has anything to reset yet. 001 is back at rest the moment you let go, so reset only lights up if you hold the button down past 400ms. It's built for experiments that stay changed, like 003's button that runs away.
- An experiment whose `data-state` changes on its own after `mount()` (an intro animation, say) will light up reset as soon as that happens, even though you didn't touch anything. The snapshot is taken too early for those.
- State that isn't in `data-state` (a value only in JavaScript, a position set straight on `style`) is invisible to reset. It still gets wiped by a reset, but it won't light the button up.
- Clicking reset with the keyboard greys the button out, and a greyed-out button can't hold focus, so focus drops back to the page. The about button does the same when you land on a planned experiment.
- Growing by width makes the browser lay the row out again every frame. Fine for a few buttons; it wouldn't be for hundreds.
- On phones it overlaps the bottom of the experiment's area. Fine for centered experiments; one that uses its bottom edge would sit under it.
- The link points at `main`. Code you haven't pushed yet gives GitHub's 404.

## Shared: the about panel

`site/about.js` + `site/about.css` — a small white window with notes on the open experiment: what it is, when it was made, the thinking behind it, what it came from, and what could come next. It opens from the toolbar's **i**, and you drag it around by its title bar. The window is in `index.html`; the text comes from an `about.html` in the experiment's own folder, fetched the first time you open the panel on it and remembered after. Only the experiment you're on is ever loaded, so this works the same at 400 experiments.

| From | To | Duration | Easing | What moves |
|---|---|---|---|---|
| closed | open | 260ms | `cubic-bezier(0.2, 1.1, 0.4, 1)` | fades in, rises 10px, scales 0.96 → 1 (a touch past, then settles) |
| open | closed | 160ms | `ease` | the reverse; it's then hidden outright, so nothing in it can be clicked or tabbed to |
| resting | picked up | 200ms | `ease` | the shadow grows: the window lifts off the page |
| any | dragged | ~53ms behind | the cursor's spring (stiffness 600, damping 32) | trails the pointer and swings ~15px past when you stop, exactly like the cursor; keeps settling after you let go |
| text arrives | — | — | none | the window is sized by its text, so it settles into place the moment the text is in |
| close X resting | hovered / focused | 250ms | `cubic-bezier(0.2, 1.1, 0.4, 1)` | the X turns a quarter turn; a grey circle fades in behind it |
| esc cap hidden | X hovered / focused | 180ms | `cubic-bezier(0.22, 1, 0.36, 1)` | a small `esc` keycap fades in and slides 8px right, out from against the X |
| esc cap shown | X left | 140ms | `ease` | tucks back against the X and fades |
| open | Esc pressed | 70ms, then the 160ms close | `ease-out` | the esc cap shows, sinks 2px and fills in, like the corner caps; the window fades out around it |

**Decisions**
- **A window, not a pop-up.** No dark backdrop, and clicking the page doesn't close it. You're meant to read it while poking at the experiment, so it stays until you close it.
- **It opens on the right, not in the middle.** The middle is where the experiment is. Opening on top of the thing you're reading about defeats the point.
- **It's sized by its text, and placed once the text is in.** Placing it first and filling it after put it half off the bottom of the screen, because it was centred while it was still 84px tall.
- **Dragged position wins from then on.** Once you've moved it, reopening puts it back where you left it. It only ever gets pulled back inside if you shrink the browser window.
- **It can't be dragged off the edge.** A window you can lose behind the edge of the screen is a window you have to reload the page to get back.
- **It drags on the cursor's spring, not its own.** Same file (`site/spring.js`), same two numbers (`--cursor-stiffness`, `--cursor-damping`). The cursor already trails the mouse; if the window followed the mouse exactly, the hand would drift across the title bar while you dragged. On the same spring, the spot you grabbed stays under the hand the whole way, and the two read as one thing being carried. No settings of its own, so the two can never drift apart: tune the cursor and the drag changes with it.
- **The edge stops where it's heading, not the window.** Fling it at an edge and it eases in and swings a touch past, instead of hitting a wall and stopping dead.
- **Grab it mid-swing and it doesn't jump.** Where you took hold is measured from where the window is drawn, and it keeps its speed and just starts following you.
- **Opening, resizing and new text don't swing it.** Those jump straight to place. Only you moving it is motion.
- **Reduced motion: no spring.** The window sticks to the pointer exactly, like it used to.
- **Switching experiments closes it.** The notes are about one experiment. Leaving it open would either show the wrong notes under a new name, or flash through five sets of notes as you scroll past five.
- **The text is fetched, not built into the page.** `index.html` would otherwise grow by a few hundred words per experiment, for text almost nobody opens.
- **Plain HTML, not Markdown.** Markdown would need a library to turn it into HTML, and this repo doesn't install anything.
- **The notes take the keyboard when it opens.** So ↑/↓ scroll what you just opened. While it's focused those keys belong to the panel, not the list; Escape hands them back.
- **No `about.html` yet says so in the panel.** A missing file is a normal state for a new experiment, not a breakage, so the button stays live and the panel says "no notes for this one yet."
- **A planned experiment greys the button out,** the same way and at the same pace as `</>`.
- **Rounded corners, not a pill.** The pill-or-circle rule is about buttons. This is a window; the close X inside it is a circle.
- **Esc is shown on the X, not in the corner.** Esc only does something while a window is open, so the bottom-left readout would be advertising a key that usually does nothing. Next to the X it shows up at the exact moment you're about to close: hover the X, and it tells you there's a key for that.
- **It only appears because you did something.** Same rule as the corner readout. Always there, it would be a label you stop seeing.
- **Drawn with the corner caps' numbers.** The outline, the bottom edge and the press all come from hints.css, so a keycap looks and sinks the same anywhere on the site.
- **The title makes room for it.** The bar's padding counts the cap, so a long name stops before it instead of the cap landing on top of it.
- **Tab isn't shown anywhere.** People who use Tab already know it, and the focus ring that moves when you press it is already its readout.
- **Clear glass over an 8px blur.** `--about-tint` is the one line that decides the look: `transparent` is clear, so the window takes its colour only from what's behind it; `rgba(255,255,255,0.6)` is tinted, a white wash over the blur. `#FFFFFF` plus `--about-glass-blur: 0` turns the whole thing off.
- **Clear was chosen over tinted knowing the cost.** Tinted is the safer-reading one. Clear looks like the real thing, and on a page this light it mostly behaves — the brightness lift keeps the flat background near-white. It only bites over the black Submit button.
- **The bright rim is what makes it read as glass.** A 1px white line just inside the top edge, like light catching the lip of a pane. Without it a see-through panel looks like a blurry hole in the page rather than an object sitting on it. This does more for the effect than the blur does.
- **Colour behind it is pushed up and lightened** (`saturate(200%) brightness(1.08)`). Blurring drains colour towards grey, and the lift is what keeps dark text readable on the clear version.
- **The blur is small on purpose.** This took three goes. 86% white *and* a 30px blur at once made the glass invisible: there's one dark shape on the whole page, and a wide blur spreads it until nothing is left. A small blur keeps enough of the shape to tint the window.
- **Alpha only does anything where there's contrast behind.** Over the flat page, 30% white and 86% white look the same. The number only shows itself over the experiment or the list, which is why it took a black button to tell them apart.
- **The ghosting is the price, and it was paid on purpose.** You can't have a panel that shows the black button behind it and hides the list behind it; both are just "things behind". Showing things won.
- **Saturation is pushed to 180% behind it.** Blurring colour drains it towards grey. Pushing it back up is what stops frosted glass looking like dirty plastic.
- **A hairline all the way round.** A part-see-through panel with no edge reads as a smudge, not an object.
- **Solid white if the browser can't blur.** Part see-through with nothing blurred behind it is just hard to read.

**Rough edges**
- The glass mostly can't be seen. The page behind it is flat `#F5F5F7` and the window opens on the right, where there's usually nothing at all behind it. It only shows when you drag it over the list or an experiment. On a site with photos or colour it would earn its keep; here it's close to decoration.
- Park the window on the list and the rows read through the prose. Raising `--about-tint` towards 1 fixes that and kills the effect everywhere else at the same time.
- Text sitting over the black Submit button is dark-on-dark and genuinely hard to read. Apple gets away with clear glass because iOS re-colours its text against what's behind it; this doesn't, and doing it properly needs JS sampling the backdrop every frame. Raising `--about-glass-lift` past `1.08` lightens what's behind and buys some of it back; `rgba(255,255,255,0.6)` on `--about-tint` buys all of it back and gives up the look.
- No edge refraction. Real Liquid Glass bends what's behind it at the rim, like a lens. That's a displacement map, not a blur, and it isn't something plain CSS does.
- Fling it hard at an edge and the swing carries it a few pixels off the screen for a split second before it pulls back (measured: 21px past the 16px margin). Same thing the cursor does at its parking spot.
- The window and the hand run on two separate frame loops. They start a fraction of a frame apart, so the very first frame of a drag can be up to ~4px out of step. Not visible at normal speed.
- The blur repaints while you drag the window. Fine for one 420px window; it's the first thing to drop if dragging ever feels heavy.
- Mobile is out of scope. It fits the screen and scrolls, but a window you drag with a finger on a 375px phone isn't really a window.
- Dragging it over the list blocks the list underneath. Normal for a window, but there's nothing to bring the list back except moving the window.
- No way to resize it. Long notes scroll inside a fixed-height window.
- Opening it from the keyboard moves focus into the notes. The close X comes before the notes, so Tab goes on out of the window to the corner links and only Shift+Tab reaches the X (and its esc cap).
- The esc cap's press is mostly felt, not seen. Esc closes the window straight away, so the sunk cap only shows during the 160ms fade-out. Slowing the close to show it off would make Esc feel sluggish, which is worse.
- The text is unstyled beyond `<p>`, `<h3>`, `<ul>` and links. An `about.html` that uses anything else gets browser defaults.

## Shared: the corner links

`site/socials.js` + `site/socials.css` — where else to find me, in the bottom right: GitHub, LinkedIn, Instagram, X, email, left to right. Light grey logos, all 24px tall, 24px from the bottom. Except GitHub's cat, they're bare line marks with no containers, all drawn with the same line thickness. On phones the row sits centered, just above the toolbar.

Every link has its own hover move (the rule is in ROADMAP.md, "Bottom right"). They also share the same base: darkens to near-black, grows a little, and shows its name above.

| From | To | Duration | Easing | What moves |
|---|---|---|---|---|
| resting | hovered / focused (all) | 300ms | `cubic-bezier(0.3, 1.3, 0.5, 1)` | logo grows to 1.12× (a touch past, then settles), over its neighbours, which stay put. Grey → near-black (plain `ease`) |
| resting | hovered / focused (all but GitHub) | 80ms wait + 200ms | `ease` | its name fades in and rises 4px above it |
| any | pressed (all) | 100ms | `ease` | squashes to 0.92× |
| **LinkedIn** resting | hovered | 300ms | same overshoot | the i's stem stands 1.2× taller from its foot; the dot rides up on it and swells 1.15× |
| **Instagram** resting | hovered | 450ms, once per hover | `ease-in-out` | shutter: lens closes to 0.35×, opens past to 1.12×, settles. The flash, not there at rest, pops out of nothing to 1.4× as it shuts and shrinks back to nothing |
| **X** resting | hovered | 300ms | same overshoot | the X flicks a half turn and lands looking the same |
| **email** resting | hovered | 300ms | same overshoot | the envelope tips its nose up 12° and lifts off up-right, like a sent letter; hangs there until you leave |
| hovered | resting (all but GitHub) | same | same | the reverse, from wherever it is. Instagram's click just stops |

**GitHub** has the big one: the cat jumps out of the circle and sits on top, and an arrow takes its place. Its moves are one 700ms timeline; percentages are of that.

| From | To | Duration | Easing | What moves |
|---|---|---|---|---|
| resting | open (hover or keyboard focus) | 0–12% | `ease-in-out` | cat in the circle: small squash (1.1 wide, 0.88 tall), feet planted |
| | | 12–30% | `ease-in-out` | stretches tall and thin (0.75 × 1.15) |
| | | 30–45% | `ease-in-out` | squashes flat (1.3 × 0.45), pushing off. The solid cat's head pokes up through the top of the circle |
| | | 45–60% | `ease-in-out` | the cat in the circle flattens to nothing; the solid one flies up 12% past its seat |
| | | 60–100% | `ease-in-out` | drops onto the circle, squashes landing (0.9 tall), wobbles, settles |
| | | 55–100% | `ease-in-out` | arrow pops in: 0 → 1.15 → 0.95 → 1 |
| | | 65–85% | `ease-out` | "github" fades in and rises 4px, above the cat |
| open | resting | same timeline backwards, 1.5× faster (~470ms) | — | from wherever it is: leave mid-jump and it turns around |

**Decisions**
- **A light grey, #A1A1A6.** A step lighter than the list: the further from the experiment, the quieter.
- **Grey, not black, small, and low.** The links are a footnote to the experiment, not part of it. Grey sits back with the list, and 24px from the bottom (the title's distance from the top) keeps them out of the toolbar's line. Hovering one brings it forward to near-black.
- **Every logo the same height, not the same box.** Each viewBox is 16 units tall and crops tight around its logo, and only the height is set, so the envelope gets to be wider than the camera instead of shrinking to fit.
- **One line thickness for all of them.** Same height on screen and same units per pixel means `--social-stroke` comes out exactly the same everywhere. Change it once and every line logo follows.
- **Just the marks, no containers.** `in` without its square, the X without its black tile, the camera and envelope as outlines. The containers made them read as app icons; bare, they read as a set. GitHub keeps its circle because the circle is its mark.
- **Drawn as if with one pen.** Everything left is a line of the same thickness, or a dot not much wider than one. Anything that's only there to look like the real logo goes, as long as what's left still can't be mistaken for something else.
- **X is two lines, one broken.** The real logo is a thick bar and a thin stroke that stops where it meets the bar. The bar was drawn as a hollow outline, the only shape in the row made of two lines side by side. Now it's one line, and the other line breaks around it: that break is the one thing that keeps it from reading as a close button.
- **Instagram's flash only exists when it fires.** At rest the camera is just its outline and lens, which still reads as Instagram. The flash comes out of nothing as the shutter shuts, which is more like a flash than a dot that was always there getting bigger.
- **LinkedIn's dot is smaller (2 units across, the line is 1.5).** It was nearly twice the line's width, which made it read as a blob above the i rather than a dot on it.
- **Email stays as it was.** A box and a V is already the least an envelope can be.
- **Drawn as code (SVG), not image files.** That's what lets them be grey, darken on hover, and move in pieces. A logo file can't do any of that.
- **They grow by scale, so nothing beside them moves.** The toolbar's buttons push their neighbours aside; here that was too busy for a row of small marks, so a hovered logo just grows over the gap.
- **LinkedIn sits up straight.** It's the "be professional" one: the i stands taller and its dot rides up with it.
- **Instagram takes a photo.** Shutter closes and opens, the flash dot fires at the shut. A keyframe animation, not a transition, because a shutter goes two ways on one property. It's short enough that cutting it off when you leave doesn't snap visibly.
- **X flicks a half turn.** Half, not quarter: it lands looking like itself, so the motion is the only thing that changed.
- **Email takes off.** Tipping the envelope up and away reads as "sent". (On Gmail's M, a flap flipping open was tried first: the M with its V turned up looked like a house.)
- **Moved here from the toolbar (GitHub).** It started as the toolbar's "view code" button. Now it's the GitHub link among the contact links, and the toolbar got a plain `</>`.
- **The cat is the GitHub logo taken apart.** The logo is a circle with a cat-shaped hole. Here it's a circle with a page-coloured cat drawn on top, so the cat can move on its own. The cat that jumps out is the same outline in the logo's colour, hidden behind the hole until it climbs out; solid on solid, so you only see it once it pokes past the edge.
- **Squash, stretch, squash.** Gather, reach, push off: the anticipation before a jump, straight from the sketch. The squash gets wider as it gets flatter, so the cat keeps its weight.
- **It flies 12% past its seat and drops back.** Without it the cat just slides to a stop on top, which reads as moving, not jumping.
- **The cat's label waits for the landing.** At 80ms it would float above empty space while the cat is still inside, so it comes in once the cat is seated under it.
- **Leaving plays the jump backwards, not a separate "out".** The cat climbs back into the circle the way it came, from whatever frame it was on. 1.5× faster because leaving shouldn't make you wait.
- **CSS draws every frame, JS only presses play.** The keyframes are CSS, sitting paused. The browser exposes each running CSS animation as an object (the Web Animations API, built in, no library), and socials.js sets its speed to 1 or −1.5. CSS on its own can only restart an animation from the start, which would snap when you leave mid-jump.
- **Keyboard focus counts as hover.** Tab to any of them and it plays, so keyboard users see the same thing.
- **New tab, except email.** Clicking through shouldn't lose your place in the lab. Email opens your mail app instead, so it needs no tab.

**Rough edges**
- The cursor's hand sits right on the logos while you hover, so you see a lot of hand. At 24px the hand is bigger than the logo.
- The cat's tail sticks out to the left of its neck when it's sitting on top. Kept it: it's a cat.
- On a phone a tap plays the hover and opens the link at the same moment, so you don't get to see it.
- Instagram's click restarts every time the mouse comes back, even if you only left for a moment.
- With reduced motion on, Instagram's flash never shows at all, since nothing fires.
- The X's break is 1.5 units of air (about 2px). Much smaller and it closes up at small sizes and the mark turns back into a plain x.
- The email address is in the page, so bots that scrape for addresses will find it.
- The cat's beats (the percentages) live inside the keyframes, not in the tune block: CSS can't put a variable there. To retime one beat, edit its percentage in socials.css.

## Shared: the keyboard readout

`site/hints.js` + `site/hints.css` — two keycaps in the bottom left corner that press themselves as you step through the list. Press ↓ and the ↓ cap goes down. Scroll down and it goes down too, which is how the corner says the wheel and the arrow key do the same thing. A word slides out from behind the caps to say what just happened: "next", "previous" or "scroll", or "first one" / "last one" when you push past an end of the list. It doesn't list the keys; it shows them being used.

| From | To | Duration | Easing | What moves |
|---|---|---|---|---|
| cap resting | held down | 70ms | `ease-out` | sinks 2px, its bottom edge collapses to nothing under it, outline and arrow go from light grey to near-black, a light fill comes in |
| held down | resting | 260ms | `cubic-bezier(0.3, 1.3, 0.5, 1)` | back up, popping a touch past before it settles; edge, colour and fill come back with it |
| held or mashed | stays down | — | — | every step pushes the release 110ms further out, so a key you're holding stays down the whole time |
| page loaded | one demo press | once, at 1400ms | as above | the ↓ cap presses itself and "next" slides out, so the corner isn't easy to miss |
| word hidden | word shown | 160ms | `cubic-bezier(0.22, 1, 0.36, 1)` | slides right from behind the ↓ cap, as far as its own width plus 8px |
| word shown | word hidden | 320ms, after 600ms with no step | `cubic-bezier(0.4, 0, 1, 1)` | slides back behind the cap, speeding up as it goes |
| one word shown | a different word shown | instant, then 160ms | as above | the old word is cut with no slide, and the new one slides out |

**Decisions**
- **A readout, not a menu.** The first version was a pop-up listing four commands in grey sentences, and reading was the whole interaction — on a site whose point is that things move. This shows the keys being used instead, so it teaches by reacting rather than by being read.
- **Not a control, so not a button.** The old version drew the caps as keys and even dipped one on hover, but hovering was what did something and pressing did nothing. The drawing promised the wrong action. Now there's nothing to operate: no Tab stop, no hover, no mouse events at all, `aria-hidden`, and a line kept off screen for screen readers instead.
- **nav.js shouts, this listens.** nav.js sends a `lab:step` event every time it steps, and this file just reflects it. The rules about when a key or a scroll counts — not while you're typing, not when an experiment has claimed the event — stay in nav.js, in one place, rather than being copied here and drifting out of step later.
- **The wheel presses the ↓ cap too.** Strictly it's a lie — you didn't touch a key. But it's the one line of the old pop-up worth keeping ("scroll: the same, with the wheel"), and showing it beats writing it. The word now tells the truth beside it: it says "scroll", not "next".
- **The word appears because you did something.** It's never on screen at rest. If it were, this would be the old pop-up again, just flatter.
- **The word outlasts the cap.** The cap is back up after 110ms, which is far too short to read anything. So the word has its own 600ms hold, and the two aren't tied together.
- **It slides from behind the caps without really being behind them.** The caps have no fill, so a word behind them would show through. Instead the word moves inside a window whose left edge touches the ↓ cap, and the window hides whatever is past that edge.
- **The caps never shift.** All the words are always there, stacked in one grid cell, so the window is always as wide as the longest word. Nothing changes size when a word comes out.
- **A replaced word is cut, not slid away.** Press ↓ then ↑ quickly and "next" vanishes as "previous" comes out. If "next" slid back at its own speed, the two words would sit on top of each other for a moment.
- **Out in 160ms, not the cap's 70ms.** Same fast-out, slow-back split, but at 70ms a word pops instead of sliding.
- **It reacts even at the end of the list.** Press ↓ on the last experiment and the cap still goes down, because you still pressed the key. A readout that reports your hand is more useful than one that reports the list.
- **At an end, the word says why nothing moved.** "next" on the last row was a lie: nothing is next. It says "last one" instead ("first one" at the top), for the keys and the wheel alike. It names where you are rather than scolding you for pressing, so it reads as an answer, not an error. nav.js says when a step hit an end (`atEnd` on `lab:step`), so this file doesn't have to count rows.
- **Fast down, slow up.** 70ms down, 260ms back. The same split as the Submit button in 001, for the same reason: going down should feel like it's under your finger; coming up is the part you actually watch.
- **The cap and its bottom edge move together.** The cap sinks by exactly the height of its own edge, and the edge collapses as it goes. If only the cap moved it would read as the whole thing sliding down the page rather than a key being pushed in.
- **Mashing keeps it down.** Each step pushes the release further out instead of starting a new press. That's what a held key does, and it's also why nothing here needs to restart a half-finished animation — which is the thing plain CSS is bad at, and the reason this didn't need GSAP.
- **One demo press on load.** Light grey caps in the furthest corner are easy to never notice. One press at 1400ms, after the list has finished arriving, says "this is a key and it does something" without a word of text. Skipped under reduced motion, where it would just be a cap changing colour for no visible reason.
- **Same keycap as the front page.** A rounded square with a thicker bottom edge. Reusing 000's drawing means a key looks like a key everywhere on the site.
- **Gone under 900px.** The list moves to a strip along the bottom at that width and this corner becomes its. A phone has no keyboard and no wheel, so there's nothing to report.

**Rough edges**
- It only reports the list. `esc` moved to the about panel's X instead (see "the about panel"), and `tab` isn't shown at all: the focus ring is its readout.
- Someone who steps before 1400ms never sees the demo: their first step cancels it, so it can't release their cap or replace their word.
- Someone who never presses anything sees one demo press and nothing else, ever. The teaching depends on them trying something first.
- The demo press is on its own timer (1400ms), not tied to the list actually finishing. Slow down `--nav-in-stagger` or add a lot of experiments and it can fire while the rows are still arriving.
- Nothing in the corner says the wheel does this too — you only find that out by scrolling and happening to look down there.
- Under reduced motion the cap changes colour but doesn't move, so the "key" idea mostly goes.
- An experiment with keys of its own (001 answers to Space and Enter) still has no way to add a cap. That's a new rule for every experiment, so it's a decision before it's a build.
- Two caps is the whole vocabulary. A third key would need a reason to be there, not just room.
- You're usually looking at the list or the experiment while you step, not this corner, so the word can come and go unread.
- Under reduced motion the word appears and disappears with no slide, and there's no demo press to introduce it.

## Shared: the cursor

`site/cursor.js` + `site/cursor.css` + `site/spring.js` — one cursor for the whole site: a circle that inverts whatever it's over, follows the mouse on a spring, and morphs into a pointing hand over anything clickable. When the mouse is off the page, it waits beside the title. Started life in 001.

| From | To | Duration | Easing | What moves |
|---|---|---|---|---|
| — | page loads | instant | — | circle starts parked left of the title; title already shifted 38px right |
| away | circle / hand | ~0.4s spring + 500ms | spring + `cubic-bezier(0.22, 1, 0.36, 1)` | circle flies from beside the title to the mouse (mouse enters window); title slides 38px back left |
| circle / hand | away | ~0.4s spring + 500ms | spring + `cubic-bezier(0.22, 1, 0.36, 1)` | circle flies back beside the title (mouse leaves window); title slides 38px right to make room |
| circle | hand | 80ms wait + 260ms | `cubic-bezier(0.3, 1.3, 0.5, 1)` | outline morphs circle → hand (slight overshoot), fingertip on the mouse tip |
| hand | circle | 260ms | `cubic-bezier(0.3, 1.3, 0.5, 1)` | outline morphs hand → circle |
| hand | hand, pressed (left button down) | 80ms | `ease-out` | the hand shrinks to 0.84 toward the fingertip |
| hand, pressed | hand (button up) | 360ms | `cubic-bezier(0.3, 2.2, 0.5, 1)` | grows back, pops a touch past full size, settles |
| circle / hand | hidden / native | 150ms | `ease` | fades out because an experiment asked |
| — | — | ~53ms behind | spring (stiffness 600, damping 32) | follows the mouse; overshoots ~15px after a fast flick, settles in ~0.4s |

Experiments ask for a shape with `data-cursor="hidden | native | circle | hand"` on an element, or `lab.setCursor(...)` from script.js (cleared automatically when the experiment leaves).

**Decisions**
- **Away means parked, not gone.** The circle is the site's signature, so it's on screen even before you touch the mouse, sitting next to the name like a logo.
- **The parking spot is just another target for the same spring.** Leaving the window doesn't animate anything new: the spring simply starts pulling toward the title instead of the mouse, so going home and coming back feel exactly like following.
- **The title moves by the circle's width plus 10px (38px).** Enough to read as "making room", not so much that the name looks shoved aside.
- **The title reacts with CSS `:has()`, not JS.** It just watches the cursor's `data-state`, so there's still one source of truth. The title's slide is a plain CSS transition, so it's interruptible: leave and come back fast and it turns around mid-slide.
- **The site owns it, not experiments.** It lives above every experiment's box, so it exists over the list, the title and everything else, and a switch never makes it vanish.
- **After every switch it re-checks what's under the mouse.** A still mouse gets the hand the moment a button appears under it.
- **It inverts with `mix-blend-mode: difference`, not with JS.** A white shape set to "difference" flips every color under it, including text, for free.
- **It follows on a spring, in JS, not a CSS transition.** A transition starts over from zero speed every time the mouse moves, so it can only lag, never overshoot. A spring keeps its speed between frames, and that leftover speed is the overshoot.
- **Stiffness 600, damping 32.** Started at 1000/45 (45ms delay, 6px overshoot), which felt too tight. Then tried 300/20 (67ms, 32px), which went too far. This lands about a third of the way between them: 53ms delay (damping ÷ stiffness), 15px overshoot, one clear swing past the mouse.
- **The spring settings live in CSS but are read by JS, every frame.** Drag the numbers in DevTools and feel the change live.
- **The spring is its own file, `site/spring.js`.** Anything that should move exactly like the cursor uses it instead of copying the maths. The about panel's drag is the first. It always reads the cursor's two numbers, so everything on it moves as one family.
- **28px circle.** Big enough to read as a shape, small enough that you can still aim with it.
- **The morph works because both shapes are built from the same 13 curves.** The circle's 13 points are spaced in proportion to how far apart they are on the hand, so each point slides straight to its partner with no twisting.
- **The hand has no corners at all.** Every point where two curves meet shares one direction, so the outline never kinks. It's 28px tall, the same as the circle.
- **The hand squishes when you press, the circle doesn't.** The squish says "you pushed something". Over empty space there's nothing to push.
- **80ms down, 360ms back up.** The same split as 001's button: down feels like it's under your finger, up is the part you watch. 80ms is also short enough that a quick click still shows.
- **0.84, much deeper than 001's 0.96.** The hand is tiny, so 4% of it is about 1px and you'd never see it.
- **It shrinks toward the fingertip.** The tip stays exactly where you're aiming.
- **80ms wait before the hand, none before the circle.** Skimming across a row of links doesn't flicker hand-circle-hand, and the hand feels like it answers your pause instead of firing the instant you touch an edge. Going back has no wait, so it never feels stuck as a hand.
- **Fingertip on the mouse, not the hand's center.** You aim with the tip of your finger.
- **SVG path, not `clip-path`.** `clip-path` left a faint hairline on screens scaled to 125%/150%/175%.
- **"Clickable" means `a[href], button:not(:disabled), [role='button'], label, select, summary`.** Disabled buttons keep the circle.
- **The system arrow is only hidden after the first mouse move.** Before that the browser hasn't said where the mouse is, so ours can't be drawn; hiding the arrow earlier would leave no cursor at all. If the script breaks, you keep the normal arrow too.

**Rough edges**
- Only a real mouse button squishes the hand. Pressing Enter or Space on a focused button doesn't.
- After a refresh or opening a link, you see the system arrow until the first mouse move, then ours flies over from the title. Browsers don't say where the mouse is until it moves, so for that moment there are two cursors.
- Going home, the spring overshoots past the parking spot, so half the circle pokes off the left edge of the screen for a split second.
- "Away" only means the mouse left the browser window. Switching apps with Alt+Tab while the mouse is over the page leaves the circle where it was.
- The delay is in time, so it grows with speed. A very fast flick can leave the circle 150px behind for a moment.
- Flick into a window edge and the overshoot pokes out before pulling back.
- Over a mid-grey (#808080) "difference" gives the same grey back, so the circle disappears. Matters over photos.
- Safari can't set an SVG path's shape from CSS, so it stays a circle there.
- Something made clickable only with JavaScript (a `div` with a click handler) needs `data-cursor="hand"`.

## Shared: the cursor tuning panel

`site/tuning.js` + `site/tuning.css` — a panel for tuning the cursor by feel, behind a little circle in the bottom left corner, with the keycaps beside it. Hover the circle and the panel peeks open; it closes a moment after the mouse leaves both. Click the circle and it stays open until you click again. **C** works like a click, and Escape closes it. Two sliders, follow delay and overshoot, change the cursor's spring live, and the about panel's drag with it. Under them are the two lines to copy into `cursor.css` once it feels right.

| From | To | Duration | Easing | What moves |
|---|---|---|---|---|
| closed | peek (hover the circle) | 220ms | `cubic-bezier(0.3, 1.2, 0.5, 1)` | grows out of the circle from 94% size and fades in, a hint past full size |
| closed / peek | pinned (click or C) | same | same | the circle's grey gets a step darker |
| peek | closed (mouse left) | waits 300ms, then 140ms | `ease` | shrinks back toward the circle and fades out |
| pinned | closed (click, C or Escape) | 140ms | `ease` | the same, with no wait |
| esc cap hidden | pinned | 120ms wait, then 180ms | `cubic-bezier(0.22, 1, 0.36, 1)` | a small `esc` keycap in the top right fades in and slides 8px left, once the window has opened |
| pinned | closed by Escape | 70ms, then the 140ms close | `ease-out` | the esc cap sinks 2px and fills in, like the corner caps; the window fades out around it |
| circle resting | hovered or open | 300ms | `cubic-bezier(0.3, 1.3, 0.5, 1)` | the two little knobs in the icon slide toward each other's ends, and it darkens on a grey circle |
| slider handle resting | held | 250ms | `cubic-bezier(0.3, 1.3, 0.5, 1)` | the white handle swells to 1.2×, a touch past, then settles |
| slider moved | new spring numbers | instant | — | the spring reads them on its next frame, so the very next mouse move feels different |

**Decisions**
- **The sliders speak feelings, not spring numbers.** Stiffness and damping don't say what you feel. Delay is damping ÷ stiffness. Overshoot comes from the "damping ratio", which is damping ÷ (2 × √stiffness). Both formulas run backwards to turn the sliders into the two numbers.
- **Moving one slider leaves the other feeling alone.** Moving delay changes both spring numbers, but overshoot stays where it is. Measured: overshoot read 31% and swung 30.6%, then stayed at 31.5% after delay moved from 53ms to 126ms.
- **Overshoot is a percentage of the jump, not pixels.** How many pixels it swings depends on how far and fast the mouse went, so no single pixel number would be true.
- **Nothing is saved.** A slider only changes the page you're on, and a reload puts `cursor.css` back in charge. The CSS stays the one place that decides the feel.
- **Hover to peek, click to keep.** A peek is for a quick try. Pinning is for the real test: open the about panel and fling it while you tune, with the mouse nowhere near the panel.
- **The 300ms wait before a peek closes.** There's an 8px gap between the circle and the panel, and the wait is what lets the mouse cross it. It also forgives a slip off the edge. Dragging a slider holds the panel open even if the mouse wanders off mid-drag; letting go outside starts the wait.
- **The very corner, with the keycaps beside it.** The keycaps already make the bottom left the "how the site works" corner, so the circle joins their row instead of floating above it. The caps moved right to make room. The circle is the same light grey, so it sits back until you go looking.
- **24px, like the corner links.** The circle's icon and the keycaps are the same height as the logos in the bottom right, with their middles on the same line, so the bottom edge reads as one row from corner to corner. At 16 and 20px they were too small to notice.
- **It grows out of the circle.** The panel scales from its bottom left corner, the one nearest the circle, so it reads as coming from there. Apple's popovers do the same.
- **Apple-style sliders.** A thin 4px track and a white circle handle with a hairline edge and a soft shadow, so it sits on the track instead of in it. The browser's own slider was thrown away (`appearance: none`) and redrawn, so Firefox and Chrome now look the same.
- **Near-black fill, not iOS blue.** Nothing else on the site is blue. `--tuning-fill: #007AFF` gives the iOS look if you want to compare.
- **C, and not Ctrl+C.** The modifier check keeps copy working. It also leaves C alone while you're typing in a text box, or if an experiment claims the key.
- **Opened from the keyboard, it takes the keyboard.** C, or Enter on the circle, puts the arrow keys on the first slider instead of the list. A mouse click leaves the keyboard where it was. Closing hands it back.
- **Under 900px wide the circle goes.** The list's strip takes the bottom of the screen there, and a phone has no cursor to tune. C still opens the panel, at the top middle.
- **Plain, not glass.** Glass barely shows on this flat page, and the numbers have to be easy to read.
- **The esc cap shows only while pinned.** That's the one state you need a key to get out of: a peek closes itself when the mouse leaves. The about panel shows its cap on hovering the X, but this panel has no X, and adding one just to hang a cap on would be a second close button. Pinning it is the thing you did, so that's when it appears.
- **Top right, in the title row.** Across from "cursor", where a window's controls usually sit. It takes its space even while hidden, so the row never jumps.
- **The same key as the about panel's.** Its size comes from `--about-esc-*` and its outline and press from hints.css, so every esc on the site looks and sinks the same.
- **It waits 120ms.** Sliding in while the window is still growing, it would get lost in the bigger move. After, it reads as its own small thing.
- **It resets once the window has faded.** Otherwise it would still be sunk on the next open, and show up already there instead of sliding in.

**Rough edges**
- The readouts are close, not exact. Measured against the real cursor: 33ms for a 30ms slider, 57ms for 53ms, 105ms for 100ms, and 91ms for 100ms at 20% overshoot. Overshoot came in up to about 1 point lower than it says at low values: 5.6% for 7%.
- The sliders only reach 20–150ms and 0–40%. If `cursor.css` holds numbers outside that, the readout is right but the handle sits at the end of its track, and touching it jumps to what the handle shows.
- At 0% it can't reach "slower than necessary": a damping so high it's sluggish with no swing, which `cursor.css` can still be set to by hand.
- Open, the panel covers the faded bottom rows of the list. The row in the middle stays clear.
- Under reduced motion the sliders appear to do nothing, because the spring is off and the cursor sticks to the mouse.
- A wheel scroll over the panel still steps the list.
- Enter and Space on the circle weren't tested with real key presses: the headless Firefox used for testing doesn't turn them into clicks on any button, the toolbar's included. The code path they take was tested directly.
- Only Firefox was tested. The Chrome half of the slider styling (`-webkit-`) is written but unchecked.
- The hand outline was generated by a script. Changing it by hand means keeping all 13 curves in the same order.

## Break it on purpose

- Click the circle in the bottom left so the panel stays open, and drag overshoot to the top while delay sits around 100ms. Then flick the mouse and fling the about panel by its title bar. Both wobble together. Then drag overshoot to 0 and delay to the bottom: the circle is nearly stuck to the mouse and stops feeling like it has any weight.
- Set `--tuning-hover-grace: 0` and try to get from the circle up into the panel. It snaps shut in the gap every time. That's what the wait is for.
- Set `--cursor-damping: 10`. The circle turns to jelly. Then try `90`: no overshoot at all, just a sluggish drag.
- Keep `--cursor-damping: 10`, open the about panel and fling it by its title bar. The window wobbles like jelly too, in step with the hand. That's the point of sharing one spring.
- Set `--cursor-press-scale: 0.5` and click things. The hand looks like it's falling into the page. Then set `--cursor-release-ease: ease` and the little pop on the way up is gone.
- Set `--cursor-morph-duration: 1200ms` and slowly hover on and off a button. You'll see the circle stretch into the palm and the thumb grow out of its side.
- Set `--stage-settle: 0ms` and scroll fast through the list. Every experiment you pass loads and flashes in for a moment. That's why it waits.
- Set `--cursor-morph-delay: 400ms` and hover a link. It feels broken, like the site didn't notice. Then `0ms` and sweep fast down the list: the hand flickers on every row.
- Set `--title-slide-duration: 1500ms`, then move the mouse out of the window and straight back in. The circle is back at the mouse long before the title has finished making room. That's why the slide is about as long as the spring's trip.
- Set `--pointer-sharpen-duration: 120ms` and step through the list. The point stops growing and just appears, which is what the first version looked like. Then try `--pointer-blunt-hold: 600ms`: it waits so long that it feels like it's lagging behind the list instead of following it.
- Set `--nav-focus-size: 7px` and hover the list. The rows turn to crumbs and the shrink stops being a nudge and becomes the whole event. Then set it to `12px`: only the weight is left, and you'll see how much of the effect was the shrink. Keep `7px` and set `--nav-number-width: 0px`, then sweep the mouse down the rows: every name wiggles sideways, which is why that box is there.
- Set `--nav-number-opacity: 0.3` and step through the list. Every row has its number back, faintly, and the counter becomes one number among many.
- Set `--nav-reel-laps: 0` and step. No full turn: the digit just rolls to the next one, and it's an odometer instead of a slot machine. Then try `3` with `--nav-reel-spin: 1500ms`: a proper pull of the lever.
- Set `--nav-reel-ease: cubic-bezier(0.2, 0.75, 0.3, 1.4)` and step. The clunk turns into a bounce, and the next digit flashes in before it settles. Then make the last number `1`: it glides to a stop and loses the machine feel.
- Set `--nav-reel-blur: 12px`. The smear turns into ghost digits stacked above and below. Then `0`: it spins clean, and looks slower than it is.
- Set `--nav-reel-shade: 0px`. Digits get sliced by the window's edge as they spin past, like a cheap clock.
- Set `--history-pause: 50ms` in site.css and scroll slowly through the list, then press Back. Every row you passed is a step, and getting back to the front takes a press per row. Then set it to `60000ms`: one Back undoes a whole minute of scrolling.
- Set `--nav-in-stagger: 300ms` and reload. Each row waits for the last one to land, and it turns into a slow queue. Then try `0ms`: the whole list moves as one block.
- Keep `--nav-in-stagger: 300ms`, then open `#005` and the front page one after the other. Slowed down you can see the wave run up the list from 005 and down it from 000: it always starts on the row you arrived on.
- Set `--github-duration: 3000ms` and hover the GitHub cat. You can watch every beat of the jump: the squash, the stretch, the push-off, the head poking out. Then leave halfway and watch it turn around.
- Set `--github-squash: 1` and `--github-stretch: 1`. No gather, no push-off: the cat just floats up out of the circle. That's what the anticipation was doing.
- Set `--github-overshoot: 0%`. It slides up and stops, like it's on a lift, instead of jumping.
- Set `--x-turn: 90deg` and hover X. It lands sideways and looks broken: that's why it's a half turn.
- Set `--instagram-shut: 0` and `--instagram-burst: 1`. The shutter slams fully shut and the flash goes solid white: a real camera, and much too loud for a footer.
- Set `--tool-grow: 20px` and hover `</>`. The pill bulges around it; once there are more buttons, you'll see them get shoved aside. Then set `--tool-grow-ease: linear`: same size change, but it stops dead instead of settling.
- Set `--stage-fade: 1200ms` and switch back and forth quickly. You'll see the old one fading under the new one.
- Set `--hints-press-hold: 900ms` and tap ↓ once. The key sticks down like it's jammed. Then `0ms`: it never visibly goes down at all, because it's released in the same breath it was pressed.
- Set `--hints-edge-height: 8px` and press ↓. The cap drops off a cliff. It's the one number that has to match in two places at once — the shelf under the key and how far the key travels — so it's the quickest way to see why those two are the same variable.
- Set `--hints-word-hold: 110ms`, the same as the cap, and tap ↓. The word flicks out and back before you can read it, which is why it has its own hold. Then set `--hints-word-out: 1500ms`: you can watch it come out from behind the cap, one letter at a time.
- Set `--hints-press-in: 600ms` and hold ↓ down. The key is still on its way down while the list has already moved on. Pressing has to beat what it causes, or it reads as a reaction to the list instead of the cause of it.
