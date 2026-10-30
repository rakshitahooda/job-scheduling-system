"""Text-based charts for the terminal."""

from __future__ import annotations

from typing import Iterable, List

from scheduler import Interval


def ascii_gantt(intervals: List[Interval], chosen: Iterable[Interval] = (), width: int = 48) -> str:
    """Draw intervals as bars. Chosen ones are solid (█), the rest light (░)."""
    if not intervals:
        return "(no jobs)"
    lo = min(i.start for i in intervals)
    hi = max(i.end for i in intervals)
    scale = width / (hi - lo)
    chosen_ids = {i.id for i in chosen}
    label_w = max(len(i.id) for i in intervals)

    lines = []
    for iv in sorted(intervals, key=lambda i: (i.start, i.end)):
        a = int((iv.start - lo) * scale)
        b = max(a + 1, int((iv.end - lo) * scale))
        picked = iv.id in chosen_ids
        bar = ("█" if picked else "░") * (b - a)
        mark = "*" if picked else " "
        lines.append(f"{iv.id:>{label_w}} {mark}|{' ' * a}{bar}{' ' * (width - b)}| [{iv.start},{iv.end})")
    axis = f"{'':>{label_w}}  {lo}{' ' * (width - len(str(lo)) - len(str(hi)) + 1)}{hi}"
    lines.append(axis)
    lines.append("* = selected")
    return "\n".join(lines)
