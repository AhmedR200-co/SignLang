"""
Load the gesture CSVs and expose a code -> labels lookup.

The original script did `dict(zip(codes, labels))`, so whenever two gestures
shared a finger pattern the later row silently overwrote the earlier one and
that gesture could never be recognised - with no warning anywhere.

Here every code keeps ALL of its labels. Conflicting gestures are reported at
startup and shown on screen as candidates instead of disappearing.
"""

from __future__ import annotations

import csv
import os
from collections import defaultdict

Code = tuple[int, int, int, int, int]


class GestureMap:
    def __init__(self, rows: list[tuple[Code, str]], path: str, dropped: list[str]):
        self.path = path
        self.dropped = dropped
        self.by_code: dict[Code, list[str]] = defaultdict(list)
        self.codes_by_label: dict[str, list[Code]] = defaultdict(list)
        for code, label in rows:
            if label not in self.by_code[code]:
                self.by_code[code].append(label)
                self.codes_by_label[label].append(code)
        self.rows = rows

    # ── queries ──────────────────────────────────────────────────────────────
    def candidates(self, code: Code) -> list[str]:
        return self.by_code.get(tuple(code), [])

    def display(self, code: Code) -> str:
        return " / ".join(self.candidates(code))

    def speak(self, code: Code) -> str:
        found = self.candidates(code)
        return found[0] if found else ""

    def __len__(self) -> int:
        return len(self.by_code)

    @property
    def labels(self) -> int:
        return len(self.codes_by_label)

    def conflicts(self) -> list[tuple[Code, list[str]]]:
        return [(c, v) for c, v in sorted(self.by_code.items()) if len(v) > 1]

    def shadowed(self) -> list[str]:
        """Labels that exist in the file but lose every tie to an earlier row."""
        dead = []
        for label, codes in self.codes_by_label.items():
            for code in codes:
                if self.by_code[code][0] != label:
                    dead.append(label)
                    break
        return sorted(set(dead))

    def summary(self) -> str:
        lines = [f"  {os.path.basename(self.path)}: {self.rows_loaded} rows, "
                 f"{len(self)} distinct finger patterns, {self.labels} labels"]
        conf = self.conflicts()
        if conf:
            lines.append(f"  [!] {len(conf)} patterns carry more than one gesture:")
            for code, names in conf:
                lines.append(f"        {code} -> {' / '.join(names)}")
        if self.dropped:
            lines.append(f"  [!] {len(self.dropped)} malformed rows skipped: "
                         f"{', '.join(self.dropped[:8])}")
        return "\n".join(lines)

    rows_loaded = 0


def _parse_code(raw: str) -> Code | None:
    """'(0, 1, 1, 0, 0)' -> (0,1,1,0,0). Returns None if it is not 5 bits."""
    s = raw.strip().strip("()[]{} ")
    parts = [p.strip() for p in s.split(",")]
    if len(parts) != 5:
        return None
    try:
        vals = tuple(int(float(p)) for p in parts)
    except ValueError:
        return None
    if any(v not in (0, 1) for v in vals):
        return None
    return vals


def load_csv(path: str) -> GestureMap:
    rows: list[tuple[Code, str]] = []
    dropped: list[str] = []
    if not os.path.exists(path):
        g = GestureMap([], path, [])
        g.rows_loaded = 0
        return g

    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or "code" not in reader.fieldnames:
            raise ValueError(f"{os.path.basename(path)}: expected a 'code' column, "
                             f"found {reader.fieldnames}")
        for line_no, row in enumerate(reader, start=2):
            code = _parse_code(row.get("code") or "")
            label = (row.get("label") or "").strip()
            if code is None or not label:
                dropped.append(f"line {line_no}")
                continue
            rows.append((code, label))

    g = GestureMap(rows, path, dropped)
    g.rows_loaded = len(rows)
    return g


def load_all(paths: dict[str, str]) -> dict[str, GestureMap]:
    return {lang: load_csv(p) for lang, p in paths.items()}
