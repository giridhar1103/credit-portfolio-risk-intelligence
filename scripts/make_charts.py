"""Draw the README charts as SVG from the published CSV files. Needs only the standard library.

Usage: python scripts/make_charts.py
"""

from __future__ import annotations

import csv
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "powerbi"
OUTPUT = ROOT / "docs" / "images"
FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

THEMES = {
    "light": {
        "surface": "#ffffff", "ink": "#191919", "muted": "#666666", "grid": "#e6e6e6",
        "blue": "#257de0", "orange": "#f47230", "empty": "#efefef",
        "ramp": ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"],
    },
    "dark": {
        "surface": "#0d1117", "ink": "#efefef", "muted": "#9c9c9c", "grid": "#262c36",
        "blue": "#338ced", "orange": "#e76624", "empty": "#1c222b",
        "ramp": ["#0e3d7e", "#0f4a96", "#1b64be", "#2370cd", "#338ced", "#6aabf1", "#b6d5f8"],
    },
}

# Column and row of each state on a tile map.
TILES = {
    "AK": (0, 0), "ME": (10, 0), "VT": (9, 1), "NH": (10, 1),
    "WA": (0, 2), "ID": (1, 2), "MT": (2, 2), "ND": (3, 2), "MN": (4, 2), "IL": (5, 2),
    "WI": (6, 2), "MI": (7, 2), "NY": (8, 2), "RI": (9, 2), "MA": (10, 2),
    "OR": (0, 3), "NV": (1, 3), "WY": (2, 3), "SD": (3, 3), "IA": (4, 3), "IN": (5, 3),
    "OH": (6, 3), "PA": (7, 3), "NJ": (8, 3), "CT": (9, 3),
    "CA": (0, 4), "UT": (1, 4), "CO": (2, 4), "NE": (3, 4), "MO": (4, 4), "KY": (5, 4),
    "WV": (6, 4), "VA": (7, 4), "MD": (8, 4), "DE": (9, 4),
    "AZ": (1, 5), "NM": (2, 5), "KS": (3, 5), "AR": (4, 5), "TN": (5, 5), "NC": (6, 5),
    "SC": (7, 5), "DC": (8, 5),
    "OK": (3, 6), "LA": (4, 6), "MS": (5, 6), "AL": (6, 6), "GA": (7, 6),
    "HI": (0, 7), "TX": (3, 7), "FL": (8, 7),
}


def rows(name: str) -> list[dict[str, str]]:
    with (DATA / f"{name}.csv").open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


class Chart:
    def __init__(self, theme: str, height: int, title: str, subtitle: str) -> None:
        self.c = THEMES[theme]
        self.height = height
        self.title = title
        self.parts: list[str] = []
        self.text(24, 36, title, size=19, weight=600)
        self.text(24, 60, subtitle, size=13.5, color="muted")

    def text(self, x, y, value, *, size=13, color="ink", anchor="start", weight=400) -> None:
        fill = self.c.get(color, color)
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{escape(str(value))}</text>'
        )

    def line(self, x1, y1, x2, y2, *, color="grid", width=1.0, dash="") -> None:
        dashed = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{self.c[color]}" stroke-width="{width}"{dashed}/>'
        )

    def path(self, points, color, dash="") -> None:
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
        dashed = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<path d="{d}" fill="none" stroke="{self.c[color]}" stroke-width="2.5" '
            f'stroke-linejoin="round" stroke-linecap="round"{dashed}/>'
        )

    def dot(self, x, y, color) -> None:
        self.parts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{self.c[color]}" '
            f'stroke="{self.c["surface"]}" stroke-width="2"/>'
        )

    def column(self, x, top, width, base, color) -> None:
        r = min(4, (base - top) / 2)
        self.parts.append(
            f'<path d="M{x:.1f} {base:.1f} V{top + r:.1f} Q{x:.1f} {top:.1f} {x + r:.1f} {top:.1f} '
            f'H{x + width - r:.1f} Q{x + width:.1f} {top:.1f} {x + width:.1f} {top + r:.1f} '
            f'V{base:.1f} Z" fill="{self.c[color]}"/>'
        )

    def box(self, x, y, width, height, fill, radius=4) -> None:
        self.parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{height:.1f}" '
            f'rx="{radius}" fill="{self.c.get(fill, fill)}"/>'
        )

    def svg(self) -> str:
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 {self.height}" '
            f'width="880" height="{self.height}" font-family="{FONT}" role="img" '
            f'aria-label="{escape(self.title)}">\n'
            f'<rect width="880" height="{self.height}" rx="10" fill="{self.c["surface"]}"/>\n'
            + "\n".join(self.parts)
            + "\n</svg>\n"
        )


def cohort_chart(theme: str) -> str:
    data = [r for r in rows("term_vintage") if r["term_months"] == "36"]
    data = [r for r in data if 2010 <= int(r["issue_year"]) <= 2018]
    chart = Chart(
        theme, 430, "Recent loans look riskier than they are",
        "36-month loans by issue year. The two lines should meet once every loan has finished.",
    )
    left, right, top, base = 64, 800, 120, 370

    def x(i: int) -> float:
        return left + 24 + i * (right - left - 48) / (len(data) - 1)

    def y(value: float) -> float:
        return base - value / 0.25 * (base - top)

    split = next(i for i, r in enumerate(data) if r["is_fully_matured"] == "false")
    chart.box(x(split) - 38, top - 8, right - x(split) + 38, base - top + 8, "empty", 6)
    chart.text((x(split) - 38 + right) / 2, top + 14, "Loans still running", size=12.5,
               color="muted", anchor="middle")
    for tick in (0, 5, 10, 15, 20, 25):
        chart.line(left, y(tick / 100), right, y(tick / 100))
        chart.text(left - 10, y(tick / 100) + 4, f"{tick}%", size=12, color="muted", anchor="end")
    for i, row in enumerate(data):
        chart.text(x(i), base + 24, row["issue_year"], size=12, color="muted", anchor="middle")
    series = [
        ("resolved_default_rate", "blue", "Defaults as a share of finished loans"),
        ("defaults_per_issued_loan", "orange", "Defaults so far as a share of all loans issued"),
    ]
    legend_x = 24
    for key, color, name in series:
        points = [(x(i), y(float(r[key]))) for i, r in enumerate(data)]
        chart.path(points, color)
        for point in points[split - 1:]:
            chart.dot(*point, color)
        chart.line(legend_x, 88, legend_x + 20, 88, color=color, width=2.5)
        chart.text(legend_x + 27, 92, name, size=12.5)
        legend_x += 300
    first = data[split]
    chart.text(x(split), y(float(first["resolved_default_rate"])) - 13,
               f"{float(first['resolved_default_rate']):.1%}", anchor="middle", weight=600)
    chart.text(x(split), y(float(first["defaults_per_issued_loan"])) + 24,
               f"{float(first['defaults_per_issued_loan']):.1%}", anchor="middle", weight=600)
    chart.text(24, 418, f"In 2016, {float(first['resolved_share']):.0%} of loans had finished. "
               "Early defaults were already in, on-time repayments were not.",
               size=12.5, color="muted")
    return chart.svg()


def split_chart(theme: str) -> str:
    summary = rows("executive_summary")[0]
    parts = rows("maturity_decomposition")
    start = 100 * float(summary["resolved_default_rate"])
    end = 100 * float(summary["matured_default_rate"])
    within = sum(float(r["within_term_change_pp"]) for r in parts)
    mix = sum(float(r["term_mix_change_pp"]) for r in parts)
    chart = Chart(
        theme, 390, "What the maturity rule really changes",
        "Default rate, from every finished loan to only loans past their full term.",
    )
    base, scale = 320, 220 / 22
    steps = [
        ("All finished loans", 0, start, "blue", f"{start:.2f}%"),
        ("Loans had time to finish", start + within, start, "orange", f"{within:.2f} pts"),
        ("Fewer 60-month loans", end, start + within, "orange", f"{mix:.2f} pts"),
        ("Past full term", 0, end, "blue", f"{end:.2f}%"),
    ]
    chart.line(48, base, 832, base)
    for i, (name, low, high, color, label) in enumerate(steps):
        x = 90 + i * 196
        top, bottom = base - high * scale, base - low * scale
        if color == "blue":
            chart.column(x, top, 112, bottom, color)
        else:
            chart.box(x, top, 112, bottom - top, color)
        chart.text(x + 56, top - 10, label, size=16, anchor="middle", weight=600)
        chart.text(x + 56, base + 24, name, size=13, color="muted", anchor="middle")
        if i < 3:
            level = top if i == 0 else bottom
            chart.line(x + 112, level, x + 196, level, color="muted", dash="3 3")
    chart.text(24, 374, "Axis starts at zero. pts = percentage points.", size=12, color="muted")
    return chart.svg()


def pricing_chart(theme: str) -> str:
    data = sorted(
        (r for r in rows("segment_economics") if r["segment_type"] == "grade"),
        key=lambda r: r["segment_value"],
    )
    chart = Chart(
        theme, 430, "Riskier grades pay more, and lose most of it",
        "Interest received and credit loss, as a share of the amount lent. Loans past full term.",
    )
    left, right, top, base = 64, 856, 120, 340

    def y(value: float) -> float:
        return base - value / 0.45 * (base - top)

    for tick in (0, 10, 20, 30, 40):
        chart.line(left, y(tick / 100), right, y(tick / 100))
        chart.text(left - 10, y(tick / 100) + 4, f"{tick}%", size=12, color="muted", anchor="end")
    legend = ((24, "blue", "Interest received"), (174, "orange", "Credit loss"))
    for legend_x, color, name in legend:
        chart.box(legend_x, 82, 12, 12, color, 3)
        chart.text(legend_x + 19, 92, name, size=12.5)
    step = (right - left) / len(data)
    for i, row in enumerate(data):
        middle = left + step * (i + 0.5)
        interest = float(row["interest_income_rate_proxy"])
        loss = float(row["net_credit_loss_rate"])
        chart.column(middle - 29, y(interest), 28, base, "blue")
        chart.column(middle + 1, y(loss), 28, base, "orange")
        chart.text(middle, base + 24, f"Grade {row['segment_value']}", anchor="middle")
        chart.text(middle, base + 48, f"{float(row['loss_to_interest_ratio']):.0%}", size=16,
                   anchor="middle", weight=600)
    chart.text(24, base + 76, "Bold: share of interest used up by credit loss. "
               "Before funding and operating costs.", size=12.5, color="muted")
    return chart.svg()


def state_chart(theme: str) -> str:
    data = {r["segment_value"]: r for r in rows("segment_performance")
            if r["segment_type"] == "state"}
    chart = Chart(
        theme, 560, "Default rate by state",
        "Loans past full term. States with fewer than 1,000 loans are left blank.",
    )
    cuts = [0.12, 0.13, 0.14, 0.15, 0.16, 0.17]
    size = 52
    for state, (column, row) in TILES.items():
        x, y = 154 + column * (size + 2), 82 + row * (size + 2)
        record = data.get(state)
        if record is None or int(record["loans"]) < 1000:
            chart.box(x, y, size, size, "empty", 5)
            chart.text(x + size / 2, y + 31, state, size=13, color="muted", anchor="middle")
            continue
        rate = float(record["default_rate"])
        level = sum(rate >= cut for cut in cuts)
        ink = "#ffffff" if (level >= 4) == (theme == "light") else "#191919"
        if theme == "dark":
            ink = "#ffffff" if level <= 3 else "#0d1117"
        chart.box(x, y, size, size, chart.c["ramp"][level], 5)
        chart.text(x + size / 2, y + 23, state, size=13, color=ink, anchor="middle", weight=600)
        chart.text(x + size / 2, y + 40, f"{100 * rate:.1f}", size=12, color=ink, anchor="middle")
    labels = ["under 12%", "12", "13", "14", "15", "16", "17% and over"]
    for i, label in enumerate(labels):
        chart.box(230 + i * 60, 526, 58, 10, chart.c["ramp"][i], 2)
        chart.text(259 + i * 60, 552, label, size=11, color="muted", anchor="middle")
    return chart.svg()


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    charts = {
        "cohorts": cohort_chart, "maturity-split": split_chart,
        "pricing": pricing_chart, "states": state_chart,
    }
    for name, draw in charts.items():
        for theme in THEMES:
            path = OUTPUT / f"{name}-{theme}.svg"
            path.write_text(draw(theme), encoding="utf-8")
            print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
