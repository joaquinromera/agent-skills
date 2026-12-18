"""Small HTML helpers: escaping, a sliver of Markdown, and element building.

Every piece of text from the review passes through esc() or inline() before
it reaches the page, so agent-written content can't inject markup.
"""
import html
import re

TOKEN = re.compile(r"`(?P<code>[^`]+)`"
                   r"|\[(?P<label>[^\]]+)\]\((?P<url>https?://[^)\s]+)\)"
                   r"|\*\*(?P<bold>[^*]+)\*\*"
                   r"|\b(?P<ref>F\d+)\b")
PARAGRAPH_BREAK = re.compile(r"\n\s*\n")


def esc(text):
    return html.escape("" if text is None else str(text), quote=True)


def inline(text):
    """Escaped text with `code`, **bold**, [links](https://...) and F12 finding links."""
    return TOKEN.sub(render_token, esc(text))


def render_token(match):
    if match["code"] is not None:
        return f"<code>{match['code']}</code>"
    if match["url"] is not None:
        return f'<a href="{match["url"]}">{match["label"]}</a>'
    if match["bold"] is not None:
        return f"<strong>{match['bold']}</strong>"
    return f'<a class="ref" href="#{match["ref"]}">{match["ref"]}</a>'


def plain_text(text):
    """The words of a text without its Markdown markers, for places that can't hold markup."""
    return TOKEN.sub(lambda match: match["code"] or match["label"] or match["bold"] or match["ref"], str(text or ""))


def prose(text):
    """Paragraphs split by blank lines; a block of "- " lines becomes a list."""
    chunks = PARAGRAPH_BREAK.split(str(text or "").strip())
    return "".join(block(chunk) for chunk in chunks if chunk.strip())


def block(chunk):
    lines = [line.strip() for line in chunk.strip().splitlines()]
    if all(line.startswith("- ") for line in lines):
        return tag("ul", "".join(tag("li", inline(line[2:])) for line in lines))
    return tag("p", inline(" ".join(lines)))


def tag(name, body="", **attrs):
    """<name attrs>body</name>; class_ becomes class, data_x becomes data-x, None drops."""
    rendered = "".join(f' {key.rstrip("_").replace("_", "-")}="{esc(value)}"'
                       for key, value in attrs.items() if value is not None)
    return f"<{name}{rendered}>{body}</{name}>"


def badge(text, kind):
    return tag("span", esc(text), class_=f"badge badge-{kind}")


def section(anchor, title, body, intro=""):
    head = tag("h2", esc(title)) + (tag("p", inline(intro), class_="intro") if intro else "")
    return tag("section", head + body, id=anchor)
