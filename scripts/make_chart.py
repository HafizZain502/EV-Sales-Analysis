"""Chart for the README: equal 7-day windows on the FICTIONAL fixture.

It illustrates the method (equal windows, partial week flagged), not a finding
about the real product. Usage: python scripts/run_queries.py && python scripts/make_chart.py
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import chart_style  # noqa: E402


def load():
    with open(ROOT / "results" / "fixture" / "equal_windows.csv", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def draw(fig, ax, t):
    rows = load()
    labels, values, colors = [], [], []
    for r in rows:
        start, end = r["window_start"][5:], r["window_end"][5:]
        full = r["window_status"] == "full"
        labels.append(f"Week {r['week_from_launch']}\n{start} to {end}" if start != end
                      else f"Week {r['week_from_launch']}\n{start} only")
        values.append(int(r["sales"]))
        colors.append(t["accent"] if full else t["exception"])
    x = range(len(rows))
    ax.bar(x, values, color=colors, width=0.6, zorder=2)
    for i, r in enumerate(rows):
        pct = r["change_vs_prev_window_pct"]
        note = f"{values[i]}" + (f"\n({float(pct):+.1f}%)" if pct else "")
        if r["window_status"] == "partial":
            note = f"{values[i]}\npartial: 1 of 7 days,\nnot compared"
        ax.text(i, values[i] + 3, note, ha="center", va="bottom", color=t["ink"], fontsize=10)
    ax.set_xticks(list(x), labels, fontsize=10)
    ax.set_ylim(0, max(values) * 1.35)
    ax.set_ylabel("Units sold in window")
    ax.set_xlabel("7-day window from launch (fixture dates, 2016)")
    ax.grid(axis="x", visible=False)
    ax.set_title("Fictional fixture: compare equal 7-day windows\nand flag the partial one", pad=12)
    fig.text(0.01, -0.09, "Synthetic test data from scripts/make_fixture.py, not the course dataset.",
             color=t["muted"], fontsize=9)


if __name__ == "__main__":
    out = ROOT / "assets"
    chart_style.save_all(draw, out, "equal-windows-fixture")
    chart_style.social_preview(out / "equal-windows-fixture.png", out / "social-preview.png",
                               "Investigating a Scooter Sales Decline",
                               "SQL Server case study with tested SQLite rewrites: dated calendar, equal windows, zero-safe growth")
    print("Wrote", *sorted(p.name for p in out.iterdir()))
