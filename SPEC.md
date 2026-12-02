# Structure spec

How to keep this repo easy to work in as it goes from 2 experiments to 50.
Written 2026-12-02 from a read-through of every file. Seven steps, in order.
Each one is its own piece of work and leaves the site working.

Nothing here adds a framework, a build step or a package. That rule stays.

## What's already right

Leave these alone.

- One list (`site/experiments.js`), one folder per experiment, five files each.
- Each experiment sealed in its own box, with the site cleaning up after it.
- No circular imports in `site/`. Loading, failed loads and fast stepping are
  handled well in `stage.js`.
- Tunables at the top of every CSS file.

## What will hurt as it grows

- **Nothing checks the rules.** The contract is 8 rules plus a README shape,
  enforced by memory. At 2 experiments that works. At 20 it won't.
- **The same helper is copied 7 times.** `readSetting` (reads a CSS variable
  as a number) lives in seven files, each slightly different.
- **One broken corner can blank the site.** Some modules grab their elements
  the moment they're imported. If one is missing, nothing after it starts,
  including the list.
- **`lab` has soft spots.** The about panel's drag wipes an experiment's
  cursor choice. An experiment with an intro can't say "this is my resting
  state". An `async mount()` loses its cleanup without a word.
- **`index.html` is 276 lines**, most of it markup for five widgets. The list
  builds its own markup in JS; the others don't. Two patterns for one job.
- **The list only steps by one.** Fine for 6 rows, slow for 50.
- **Visitors can get a mix of old and new files** after a push, because
  nothing tells the browser a file changed.

## The steps

### 1. A safety net — done 2026-12-02

- `check.py`: checks every experiment folder against the contract. Errors
  for rules a script can be sure about, warnings for ones it can only guess.
- `.githooks/pre-commit`: runs it before every commit.
- `.github/workflows/check.yml`: GitHub runs it on every push, plus the
  credit-line check, so a computer without the hooks set up still gets caught.
- `.gitattributes`: one kind of line ending on every computer.
- `.gitignore`: keeps Python's and macOS's junk files out.

Done when: `py check.py` prints 0 errors, and a deliberately broken folder
fails it.

### 2. One home for shared helpers

New file `site/settings.js` with the one `readSetting` (understands `ms` and
`s`, warns when a value isn't a number), plus `isTypingIn`, `folderUrl` and
`addressFor`, which are each written twice today. Delete the copies.

Done when: each of those is defined exactly once in `site/`.

### 3. One way to start a module

Every site module exports `start()` and finds its elements inside it.
`main.js` starts each one inside a try/catch (run it, and if it throws, log
it and carry on), so a broken socials corner can't stop the list.
While there: the list tells `main.js` how it was stepped directly, instead of
through a flag that only works because two things happen in a lucky order.

Done when: deleting any one widget's markup from `index.html` breaks only
that widget.

### 4. A firmer `lab`

- Cursor choices are kept per owner, so the about panel's drag can't erase
  an experiment's.
- `lab.setCursor("typo")` warns instead of silently doing nothing.
- `lab.settled()`: "this is my resting state now". Removes the rule that an
  intro can't touch `data-state`.
- An `async mount()` gets a clear console warning.
- A failed `mount()` no longer re-runs the script's top-level code on retry.

Done when: AGENTS.md's contract describes all of it and `check.py` knows the
new rules.

### 5. Put `index.html` on a diet

Each widget's markup moves next to its module, built in JS the way the list
already does. Stack order (`z-index`) and the 900px phone breakpoint, now
spread over 5–7 files, get one commented block in `site.css`.

Done when: `index.html` is about 60 lines and each widget is two files, not
two files plus a chunk of a third.

### 6. A list that works at 50

Home / End jump to the ends. Typing a number jumps to it. Tags per line in
`experiments.js` (already in ROADMAP.md for the dashboard) land here, so the
dashboard has something to filter.

Done when: any experiment is reachable in three keypresses.

### 7. Going live properly

- `.nojekyll`: stops GitHub turning the docs into public pages.
- One version number in `stage.js`, added to every experiment file request
  and bumped on push, so visitors never get stale files. The site's own
  modules can't get this without a build step; say so in the README.
- A page description for link previews.
- Docs: fix the README line that says local and live behave the same, and
  reword "one commit per component" to match how commits are really made.

Done when: a change pushed to GitHub shows on a normal reload within minutes.

## Not doing

- **A test framework.** `check.py` plus looking at it in Firefox is the right
  size for this repo.
- **TypeScript or a linter.** Both need npm.
- **Splitting experiments into their own repos.** Only when one outgrows the
  three rules at the top of AGENTS.md.
