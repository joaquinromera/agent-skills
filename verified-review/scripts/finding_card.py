"""One finding as a card: the claim, the verdict, where it came from, and the proof."""
import proof_checks
import proof_view
from finding_groups import status_of
from html_bits import badge, esc, inline, prose, tag

PROOF_TITLE = {"confirmed": "Why it holds", "refuted": "Why it doesn't hold",
               "unresolved": "What was established"}
ORIGIN_LABEL = {"introduced": "introduced by this change", "worsened": "made worse by this change",
                "pre-existing": "pre-existing, not caused by this change", "unknown": "origin unknown"}


def finding_card(finding, ctx):
    fid = finding["id"]
    parts = [card_head(finding, ctx), claim(finding),
             titled("Impact", prose(finding.get("impact"))),
             titled(PROOF_TITLE[finding["verdict"]], proof_view.steps(fid, finding.get("logic"))),
             origin(finding), proof_view.figures(fid, finding.get("diagrams"), ctx),
             titled("Recommendation", prose(finding.get("recommendation"))),
             titled("What would settle it", prose(finding.get("missing"))),
             proof_view.evidence(fid, finding.get("evidence"), ctx), attempts(finding.get("attempts"))]
    return tag("article", "".join(parts), id=fid, class_=f"finding status-{status_of(finding)}")


def card_head(finding, ctx):
    title = tag("h3", tag("span", esc(finding["id"]), class_="fid") + inline(finding["title"]))
    raisers = ", ".join(esc(raiser) for raiser in finding.get("raised_by") or [])
    meta = tag("div", f"Raised by {raisers}" + locations(finding.get("locations"), ctx), class_="meta")
    return tag("header", title + tag("div", badges(finding), class_="badges") + meta)


def badges(finding):
    verdict, origin_name = finding["verdict"], finding.get("origin")
    parts = [badge(finding["severity"], f"sev-{finding['severity']}"), badge(verdict, f"verdict-{verdict}")]
    if verdict != "refuted" and origin_name in ORIGIN_LABEL:
        parts.append(badge(ORIGIN_LABEL[origin_name], f"origin-{origin_name}"))
    return "".join(parts)


def locations(items, ctx):
    links = [location_link(item, ctx) for item in items or []]
    return tag("span", " · " + ", ".join(links), class_="locations") if links else ""


def location_link(item, ctx):
    first, last = proof_checks.line_range(item.get("lines")) or (1, 1)
    url = ctx.links.code(ctx.code.sha(item.get("at")), item["file"], first, last)
    text = tag("code", esc(f"{item['file']}:{first}-{last}"))
    return tag("a", text, href=url) if url else text


def claim(finding):
    body = tag("blockquote", inline(finding["claim"]), class_="claim")
    if finding.get("restated_claim"):
        body += tag("p", tag("strong", "What actually holds: ") + inline(finding["restated_claim"]))
    return titled("Claim as raised", body)


def origin(finding):
    if finding["verdict"] == "refuted" or not finding.get("origin_logic"):
        return ""
    label = ORIGIN_LABEL.get(finding.get("origin"), "origin")
    return titled(f"Origin: {label}", proof_view.steps(finding["id"], finding["origin_logic"]))


def attempts(items):
    if not items:
        return ""
    trail = " → ".join(f"{attempt_label(item)}: {item.get('verdict', '?')}" for item in items)
    return tag("p", esc(f"Validation attempts: {trail}"), class_="attempts")


def attempt_label(item):
    """"opus at xhigh effort"; a review recorded before models were shows its effort only."""
    effort = f"{item.get('effort', '?')} effort"
    return f"{item['model']} at {effort}" if item.get("model") else effort


def titled(title, body):
    return tag("div", tag("h4", esc(title)) + body, class_="part") if body else ""
