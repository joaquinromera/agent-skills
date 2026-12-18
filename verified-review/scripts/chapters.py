"""What the report page is made of: chapters, gathered into groups for the sidebar."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Chapter:
    """One screenful of the report. `anchor` is an id inside `body`; links to the chapter use it."""
    anchor: str
    label: str
    body: str
    short: str = ""    # in front of the label in the sidebar, for example "F3"
    marker: str = ""   # colours the sidebar dot, for example "dot-red"


@dataclass(frozen=True)
class Group:
    key: str
    nav_title: str
    chapters: tuple
    heading: str = ""        # HTML above the group's chapters when the page is read as one piece
    eyebrow: str = ""        # text above each chapter when the page is read one chapter at a time
    fold_summary: str = ""   # when set, the group is collapsed behind this text


def in_reading_order(groups):
    return [chapter for group in groups for chapter in group.chapters]
