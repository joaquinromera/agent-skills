"""The top of the report: title, verdict, contents, assessment and acceptance criteria."""
import proof_view
from html_bits import badge, esc, inline, prose, section, tag

VERDICT_LABEL = {"ship": "Ship", "ship-after-fixes": "Ship after fixes", "do-not-ship": "Don't ship"}
GROUP_TEXT = {
    "introduced": ("Problems this change introduces",
                   "Confirmed by a validator, and caused or made worse by this change."),
    "pre-existing": ("Pre-existing problems",
                     "Confirmed, but already there before this change. Not caused by it: fix separately."),
    "unresolved": ("Unresolved",
                   "Neither proven nor disproved, even after a second, fresh attempt. "
                   "Each says what evidence would settle it."),
    "refuted": ("Refuted", "Raised by a reviewer and disproved. Kept so you can see why they aren't problems."),
}
GOAL_LABEL = {"yes": "goal met", "partly": "goal partly met", "no": "goal not met", "unclear": "goal unclear"}


def page_header(review, groups):
    target, assessment = review["target"], review["assessment"]
    verdict = assessment.get("verdict", "")
    refs = (f"{target['base_ref']} @ {target['merge_base'][:10]} → head {target['head_sha'][:10]} · "
            f"{len(target.get('changed_files') or [])} files · {len(target.get('commits') or [])} commits")
    body = (tag("div", esc(f"Verified review · {target['repo']}"), class_="eyebrow")
            + tag("h1", title_html(review)) + tag("div", esc(refs), class_="refs")
            + tag("div", esc(VERDICT_LABEL.get(verdict, verdict)), class_=f"verdict verdict-{verdict}")
            + tag("div", count_chips(groups), class_="counts"))
    return tag("header", body, class_="hero")


def page_title(review):
    pr = review["assessment"].get("pr") or {}
    return f"PR #{pr['number']}: {pr.get('title', '')}" if pr.get("number") else review["target"]["label"]


def title_html(review):
    pr = review["assessment"].get("pr") or {}
    text = esc(page_title(review))
    return tag("a", text, href=pr["url"]) if pr.get("url") else text


def count_chips(groups):
    return "".join(count_chip(name, len(items)) for name, items in groups.items())


def count_chip(name, count):
    attrs = {"href": f"#{name}"} if count else {}
    return tag("a" if count else "span", f"{count} {esc(name)}", class_=f"count status-{name}", **attrs)


def assessment_section(review, ctx):
    assessment = review["assessment"]
    goal_badge = badge(GOAL_LABEL.get(assessment.get("goal_met"), "goal ?"), f"goal-{assessment.get('goal_met')}")
    goal = tag("div", tag("h3", "Goal " + goal_badge) + prose(assessment.get("goal"))
               + prose(assessment.get("goal_notes")), class_="goal")
    criteria = criteria_block(review["criteria"], ctx)
    return section("assessment", "Assessment", prose(assessment.get("summary")) + goal + criteria)


def criteria_block(criteria, ctx):
    if not criteria:
        return ""
    rows = "".join(criterion_item(criterion, ctx) for criterion in criteria)
    return tag("div", tag("h3", "Acceptance criteria") + tag("ol", rows, class_="criteria"), class_="criteria-block")


def criterion_item(criterion, ctx):
    gap = tag("span", " → " + inline(criterion["finding"]), class_="gap") if criterion.get("finding") else ""
    head = (badge(criterion.get("status"), f"crit-{criterion.get('status')}") + inline(criterion.get("text"))
            + gap + tag("div", "Source: " + inline(criterion.get("source")), class_="meta"))
    note = prose(criterion.get("note"))
    return tag("li", head + note + proof_view.evidence(criterion["id"], criterion.get("evidence"), ctx, False),
               id=criterion["id"])
