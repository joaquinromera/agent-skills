"""The frame around the chapters: top bar, sidebar, and each chapter's previous and next links."""
from chapters import in_reading_order
from html_bits import esc, tag

MENU_BUTTON = tag("button", "☰", id="menu-toggle", class_="icon-btn", type="button", aria_label="Show contents")
LAYOUT_BUTTON = tag("button", "One page", id="layout-toggle", class_="text-btn", type="button")


def topbar(title_html, subtitle, verdict_class, verdict_label):
    title = tag("div", title_html + tag("small", esc(subtitle)), class_="topbar-title")
    verdict = tag("span", esc(verdict_label), class_=f"verdict {verdict_class}")
    return tag("header", MENU_BUTTON + title + verdict + LAYOUT_BUTTON, class_="topbar")


def layout(groups):
    chapters = tag("main", chapters_html(groups), id="content", class_="content")
    return tag("div", sidebar(groups) + chapters, class_="layout")


def sidebar(groups):
    return tag("nav", "".join(nav_group(group) for group in groups), id="sidebar", class_="sidebar",
               aria_label="Contents")


def nav_group(group):
    links = "".join(nav_link(chapter) for chapter in group.chapters)
    if group.fold_summary:
        return tag("details", tag("summary", esc(group.nav_title), class_="nav-group") + links, class_="nav-fold")
    return tag("div", esc(group.nav_title), class_="nav-group") + links


def nav_link(chapter):
    short = tag("span", esc(chapter.short), class_="nav-id") if chapter.short else ""
    dot = tag("span", class_=f"nav-dot {chapter.marker}".strip())
    return tag("a", dot + tag("span", short + esc(chapter.label), class_="nav-text"),
               href=f"#{chapter.anchor}", class_="nav-link", data_chapter=chapter.anchor)


def chapters_html(groups):
    neighbours = neighbours_of(in_reading_order(groups))
    return "".join(group_html(group, neighbours) for group in groups)


def neighbours_of(order):
    return {chapter.anchor: (before, after)
            for before, chapter, after in zip([None, *order], order, [*order[1:], None])}


def group_html(group, neighbours):
    count = len(group.chapters)
    chapters = "".join(chapter_html(chapter, eyebrow(group, number, count), *neighbours[chapter.anchor])
                       for number, chapter in enumerate(group.chapters, 1))
    if group.fold_summary:
        chapters = tag("details", tag("summary", esc(group.fold_summary)) + chapters, class_="fold")
    heading = tag("div", group.heading, id=group.key, class_="group-head") if group.heading else ""
    return heading + chapters


def eyebrow(group, number, count):
    if not group.eyebrow:
        return ""
    return group.eyebrow + (f" · {number} of {count}" if count > 1 else "")


def chapter_html(chapter, eyebrow_text, before, after):
    head = tag("div", esc(eyebrow_text), class_="chapter-eyebrow") if eyebrow_text else ""
    return tag("div", head + chapter.body + footer(before, after), class_="chapter", data_chapter=chapter.anchor)


def footer(before, after):
    return tag("footer", step_link(before, "prev") + step_link(after, "next"), class_="chapter-foot")


def step_link(chapter, direction):
    if chapter is None:
        return tag("span")
    name = " ".join(filter(None, [chapter.short, chapter.label]))
    text = f"← {name}" if direction == "prev" else f"{name} →"
    return tag("a", esc(text), href=f"#{chapter.anchor}", rel=direction, class_="btn")
