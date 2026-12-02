"""Checks every experiment folder against the contract in AGENTS.md.

    py check.py

Prints what's wrong and exits with 1 if anything is. Nothing to install.

Two kinds of finding:
  ERROR  the contract is broken. Fix it before committing.
  warn   probably a problem, but a script can't be sure. Read it and decide.
"""

import re
import sys
from pathlib import Path

REPO = Path(__file__).parent
FILES = ["markup.html", "style.css", "script.js", "about.html", "README.md"]
README_PARTS = ["States", "Decisions", "Rough edges"]  # in this order

errors = []
warnings = []


def error(where, message):
    errors.append(f"ERROR  {where}: {message}")


def warn(where, message):
    warnings.append(f"warn   {where}: {message}")


def read(path):
    return path.read_text(encoding="utf-8")


def strip_comments(text, kind):
    """Removes comments, so a rule mentioned in a comment doesn't count as breaking it."""
    if kind == "html":
        return re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    if kind == "js":
        # "//" comments, but not the "//" inside "https://"
        text = re.sub(r"(?<!:)//[^\n]*", "", text)
    return text


# ---------- the list in site/experiments.js ----------

def listed_experiments():
    """Returns [(number, folder or None)] from site/experiments.js."""
    text = strip_comments(read(REPO / "site" / "experiments.js"), "js")
    entries = []
    for entry in re.findall(r"\{[^{}]*\}", text):
        number = re.search(r'number:\s*"([^"]*)"', entry)
        folder = re.search(r'folder:\s*"([^"]*)"', entry)
        if number:
            entries.append((number.group(1), folder.group(1) if folder else None))
    return entries


def check_list(entries, folders):
    where = "site/experiments.js"
    numbers = [number for number, _ in entries]
    for number in numbers:
        if not re.fullmatch(r"\d{3}", number):
            error(where, f'number "{number}" is not three digits')
        if numbers.count(number) > 1:
            error(where, f'number "{number}" is used more than once')
    if numbers != sorted(numbers):
        error(where, "the entries are not in number order")

    listed = set()
    for number, folder in entries:
        if folder is None:
            continue  # a planned one: shows as "coming soon"
        listed.add(folder)
        if not folder.startswith(number + "-"):
            error(where, f'folder "{folder}" does not start with its number "{number}"')
        if folder not in folders:
            error(where, f'folder "{folder}" is listed but does not exist')
    for folder in sorted(folders - listed):
        error(folder, "this folder is not in site/experiments.js, so the site can't reach it")


# ---------- one experiment folder ----------

def check_folder(folder):
    path = REPO / folder
    if not re.fullmatch(r"\d{3}-[a-z0-9]+(-[a-z0-9]+)*", folder):
        error(folder, "name should be three digits, a dash, then lowercase words joined by dashes")

    missing = [name for name in FILES if not (path / name).is_file()]
    for name in missing:
        error(folder, f"{name} is missing")
    extras = [p.name for p in path.iterdir() if p.is_file() and p.name not in FILES]
    if extras:
        warn(folder, f"extra files next to the five: {', '.join(sorted(extras))}")

    if "markup.html" not in missing:
        check_markup(folder, read(path / "markup.html"))
    if "style.css" not in missing:
        check_style(folder, read(path / "style.css"))
    if "script.js" not in missing:
        check_script(folder, read(path / "script.js"))
    if "about.html" not in missing:
        check_about(folder, read(path / "about.html"))
    if "README.md" not in missing:
        check_readme(folder, read(path / "README.md"))
    if "markup.html" not in missing and "style.css" not in missing:
        check_habits(folder, path)


def check_markup(folder, text):
    where = f"{folder}/markup.html"
    html = strip_comments(text, "html")
    for tag in ["html", "head", "body", "link", "script"]:
        if re.search(rf"<{tag}[\s>]", html, flags=re.I):
            error(where, f"has a <{tag}> tag. It should be just the experiment's elements")
    if re.search(r"\sstyle\s*=", html, flags=re.I):
        warn(where, "has an inline style=. Values he might tune belong in style.css")


def check_style(folder, text):
    where = f"{folder}/style.css"
    css = strip_comments(text, "css")

    first_rule = re.match(r"\s*:host\s*\{([^}]*)\}", css)
    if not first_rule:
        error(where, "should start with the :host block of tunable values")
    else:
        for declaration in first_rule.group(1).split(";"):
            if declaration.strip() and not declaration.strip().startswith("--"):
                warn(where, f'the tunables block has something that is not a variable: "{declaration.strip()}"')

    # "cursor:" as a property, not as part of a longer name like "--cursor-size:"
    if re.search(r"(?<![\w-])cursor\s*:", css):
        error(where, 'sets "cursor:". Use data-cursor on the element or lab.setCursor()')
    if re.search(r"@import|@font-face", css):
        error(where, "loads a font or another stylesheet. Fonts load in index.html")
    if re.search(r":root\b", css):
        error(where, "uses :root. Inside an experiment's box it's :host")


def check_script(folder, text):
    where = f"{folder}/script.js"
    js = strip_comments(text, "js")

    if not re.search(r"^export\s+(async\s+)?function\s+mount\s*\(", js, flags=re.M):
        error(where, "does not export a function called mount")

    found = re.search(r"document\s*\.\s*(querySelector(All)?|getElementById|getElementsBy\w+)", js)
    if found:
        error(where, f"uses document.{found.group(1)}. Look inside the box instead: root.querySelector")

    # Listeners on window or document must be removable by the site.
    for call in re.finditer(r"\b(window|document)\s*\.\s*addEventListener\s*\(", js):
        rest = js[call.end():call.end() + 400]
        if "signal" not in rest.split(");")[0]:
            line = js.count("\n", 0, call.start()) + 1
            warn(where, f"near line {line}: a listener on {call.group(1)} with no {{ signal: lab.signal }}")

    # Anything started must be stopped in the cleanup function.
    pairs = [("requestAnimationFrame", "cancelAnimationFrame"),
             ("setInterval", "clearInterval"),
             ("setTimeout", "clearTimeout")]
    for start, stop in pairs:
        if re.search(rf"\b{start}\s*\(", js) and not re.search(rf"\b{stop}\s*\(", js):
            warn(where, f"calls {start} but never {stop}. Stop it in mount()'s cleanup function")


def check_about(folder, text):
    where = f"{folder}/about.html"
    html = strip_comments(text, "html")
    for tag in ["html", "head", "body", "h1", "h2", "script", "link"]:
        if re.search(rf"<{tag}[\s>]", html, flags=re.I):
            error(where, f"has a <{tag}> tag. Sections are <h3>, and it's just the content")

    opening = re.findall(r'<(\w+)([^>]*)>', html)[:2]
    classes = [re.search(r'class="([^"]*)"', attrs) for _, attrs in opening]
    classes = [found.group(1) if found else "" for found in classes]
    if classes[:1] != ["about-lede"]:
        error(where, 'should open with <p class="about-lede">')
    elif classes[1:2] != ["about-date"]:
        error(where, 'the second element should be <p class="about-date">')


def check_readme(folder, text):
    where = f"{folder}/README.md"
    lines = text.splitlines()

    if not lines or not lines[0].startswith(f"# {folder[:3]}"):
        error(where, f'the first line should be the title, starting "# {folder[:3]}"')

    headings = [line[3:].strip().lower() for line in lines if line.startswith("## ")]
    wanted = [part.lower() for part in README_PARTS]
    for part in wanted:
        if part not in headings:
            error(where, f'no "## {part.capitalize()}" section')
    present = [heading for heading in headings if heading in wanted]
    if sorted(present, key=wanted.index) != present:
        error(where, f"sections should be in this order: {', '.join(README_PARTS)}")

    # The one-liner: some text between the title and the first section.
    before_sections = "\n".join(lines[1:]).split("\n## ")[0].strip()
    if not before_sections:
        error(where, "no one-line description under the title")


def check_habits(folder, path):
    """The "Do" list in AGENTS.md. A script can only guess at these, so they warn."""
    where = f"{folder}/style.css"
    css = strip_comments(read(path / "style.css"), "css")
    html = strip_comments(read(path / "markup.html"), "html")
    js = strip_comments(read(path / "script.js"), "js") if (path / "script.js").is_file() else ""

    moves = re.search(r"\b(transition|animation)(-[a-z-]+)?\s*:|@keyframes", css) or "requestAnimationFrame" in js
    if moves and "prefers-reduced-motion" not in css + js:
        warn(where, "something moves, but nothing respects prefers-reduced-motion")

    focusable = re.search(r"<(button|a|input|select|textarea)[\s>]|tabindex", html, flags=re.I)
    if focusable and ":focus-visible" not in css:
        warn(where, "has something you can tab to, but no :focus-visible style")

    # Buttons are circles or pills. Only looks at rules that plainly target a button.
    for rule in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        selector, body = rule.group(1), rule.group(2)
        if not re.search(r"(^|[\s,>+~])button\b|\.btn\b", selector):
            continue
        radius = re.search(r"border-radius\s*:\s*([^;]+)", body)
        if radius and not re.search(r"999px|50%|var\(", radius.group(1)):
            warn(where, f'"{selector.strip()}" has border-radius {radius.group(1).strip()}. Buttons are 999px')


# ---------- run ----------

def main():
    folders = {p.name for p in REPO.iterdir() if p.is_dir() and re.match(r"\d", p.name)}
    check_list(listed_experiments(), folders)
    for folder in sorted(folders):
        check_folder(folder)

    for line in warnings + errors:
        print(line)
    summary = f"{len(folders)} experiments checked: {len(errors)} errors, {len(warnings)} warnings"
    print(("\n" if errors or warnings else "") + summary)
    return 1 if errors else 0


if __name__ == "__main__":
    # Windows consoles default to an encoding that can't print "→" or "’".
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
