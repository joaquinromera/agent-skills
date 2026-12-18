"""Line numbers inside a hunk, counted the way git shows them."""


def numbered_lines(hunk):
    """[(kind, old_no, new_no, text)], with None where a side has no line."""
    old, new, rows = hunk["old_start"], hunk["new_start"], []
    for kind, text in hunk["lines"]:
        on_old, on_new = kind in (" ", "-"), kind in (" ", "+")
        rows.append((kind, old if on_old else None, new if on_new else None, text))
        old, new = old + on_old, new + on_new
    return rows


def has_line(hunk, side, number):
    column = 1 if side == "old" else 2
    return any(row[column] == number for row in numbered_lines(hunk))
