from __future__ import annotations

import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Circle

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "FHAM_Elsevier_SPIC" / "04_GRAPHICAL_ABSTRACT"
UPLOAD = ROOT / "submission" / "SPIC_revision_2026-11" / "graphical_abstract"
CONTROLLED = ROOT / "results" / "mapping_comparison_controlled_raw.csv"
STRESS = ROOT / "results" / "mapping_comparison_stress_raw.csv"
FAMILIES = ROOT / "results" / "message_family_coverage_raw.csv"
ARTICLE = ROOT / "submission" / "SPIC_revision_2026-11" / "revised" / "source" / "FHAM_SPIC_article.tex"

NAVY = "#17324D"
BLUE = "#2878B5"
TEAL = "#168A87"
PALE = "#EAF2F8"
PALE_GREEN = "#E7F3EF"
INK = "#22313F"
MUTED = "#586B7A"
BORDER = "#C8D5DF"
WHITE = "#FFFFFF"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def box(ax, xy, width, height, face=WHITE, edge=BORDER, radius=0.12, lw=0.8):
    patch = FancyBboxPatch(
        xy, width, height,
        boxstyle=f"round,pad=0.03,rounding_size={radius}",
        linewidth=lw, edgecolor=edge, facecolor=face, zorder=0,
    )
    ax.add_patch(patch)
    return patch


def label(ax, x, y, text, size=7.5, color=INK, weight="normal", ha="center", va="center"):
    # The canvas is deliberately compact; scale typographic point sizes so
    # long panel headings and evidence labels remain inside their own panels.
    ax.text(x, y, text, fontsize=size * 0.62, color=color, weight=weight,
            ha=ha, va=va, family="Arial", zorder=5)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    UPLOAD.mkdir(parents=True, exist_ok=True)

    controlled = pd.read_csv(CONTROLLED)
    stress = pd.read_csv(STRESS)
    families = pd.read_csv(FAMILIES)
    controlled_200 = controlled.loc[controlled["length"].eq(200), "fham_success"]
    stress_200 = stress.loc[stress["length"].eq(200), "fham_success"]
    family_200 = families.loc[families["length"].eq(200)].groupby("family")["success"].agg(["sum", "count"])

    if (len(controlled_200), int(controlled_200.sum())) != (40, 40):
        raise ValueError("Controlled B=2/length-200 evidence no longer matches 40/40.")
    if (len(stress_200), int(stress_200.sum())) != (219, 163):
        raise ValueError("Stress B=2/length-200 evidence no longer matches 163/219.")
    expected = {
        "uniform_bytes": (40, 40),
        "printable_ascii": (40, 40),
        "natural_text": (40, 5),
        "adversarial_repeated": (40, 0),
    }
    for family, pair in expected.items():
        row = family_200.loc[family]
        if (int(row["count"]), int(row["sum"])) != pair:
            raise ValueError(f"Message-family evidence changed for {family}.")

    controlled_rate = 100 * controlled_200.mean()
    stress_rate = 100 * stress_200.mean()
    family_rates = {
        "uniform_bytes": 100 * family_200.loc["uniform_bytes", "sum"] / family_200.loc["uniform_bytes", "count"],
        "printable_ascii": 100 * family_200.loc["printable_ascii", "sum"] / family_200.loc["printable_ascii", "count"],
        "natural_text": 100 * family_200.loc["natural_text", "sum"] / family_200.loc["natural_text", "count"],
        "adversarial_repeated": 100 * family_200.loc["adversarial_repeated", "sum"] / family_200.loc["adversarial_repeated", "count"],
    }

    fig, ax = plt.subplots(figsize=(6.0, 2.4), dpi=300)
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    ax.set_xlim(0, 12.5)
    ax.set_ylim(0, 5.0)
    ax.axis("off")
    fig.subplots_adjust(left=0.015, right=0.985, top=0.985, bottom=0.025)

    label(ax, 0.25, 4.72, "Bounded assignment for fixed-cover image steganography", 13, NAVY, "bold", "left")

    # Three aligned panels give the problem, measured evidence, and communication boundary.
    panel_y, panel_h = 0.67, 3.66
    box(ax, (0.20, panel_y), 3.90, panel_h, WHITE)
    box(ax, (4.27, panel_y), 4.05, panel_h, PALE)
    box(ax, (8.49, panel_y), 3.81, panel_h, WHITE)

    # Panel 1: schematic bounded, injective assignment.
    label(ax, 0.38, 4.04, "1  INTRA-COVER ASSIGNMENT", 8.1, NAVY, "bold", "left")
    label(ax, 0.62, 3.66, "message values", 7.0, MUTED, "normal", "left")
    label(ax, 2.70, 3.66, "distinct hash locations", 7.0, MUTED, "normal", "left")
    left_x, right_x = 0.98, 3.18
    ys = [3.16, 2.48, 1.80]
    for i, y in enumerate(ys, 1):
        ax.add_patch(Circle((left_x, y), 0.21, facecolor=PALE, edgecolor=BLUE, lw=1.1, zorder=3))
        ax.add_patch(Circle((right_x, y), 0.21, facecolor=PALE_GREEN, edgecolor=TEAL, lw=1.1, zorder=3))
        label(ax, left_x, y, rf"$m_{i}$", 8.2, NAVY, "bold")
        label(ax, right_x, y, rf"$p_{i}$", 8.2, NAVY, "bold")
    # Faint lines denote candidate edges; colored arrows show one illustrative injective choice.
    for a, b in [(0, 0), (0, 1), (1, 0), (1, 1), (1, 2), (2, 1), (2, 2)]:
        ax.plot([left_x + 0.23, right_x - 0.23], [ys[a], ys[b]], color=BORDER, lw=0.75, zorder=1)
    for a, b in [(0, 0), (1, 2), (2, 1)]:
        ax.add_patch(FancyArrowPatch((left_x + 0.25, ys[a]), (right_x - 0.25, ys[b]),
                                     arrowstyle="-|>", mutation_scale=8, lw=1.35,
                                     color=BLUE, connectionstyle="arc3,rad=0.0", zorder=2))
    label(ax, 2.15, 1.17, r"$|\alpha_j-h(p)|\leq B$  |  minimize  $\sum_j |\delta_j|$", 7.2, NAVY, "bold")
    label(ax, 2.15, 0.87, "Each message occurrence uses one location", 6.8, MUTED)

    # Panel 2: values calculated from archived trial-level CSVs.
    label(ax, 4.48, 4.04, "2  MEASURED FEASIBILITY", 8.1, NAVY, "bold", "left")
    label(ax, 4.50, 3.70, "B = 2  |  200 symbols", 7.2, MUTED, "normal", "left")
    bar_x, bar_w, bar_h = 5.70, 1.48, 0.32
    for y, name, rate, count in [
        (3.14, "Controlled covers", controlled_rate, "40/40"),
        (2.56, "Stress covers", stress_rate, "163/219"),
    ]:
        label(ax, 4.53, y + 0.12, name, 7.1, INK, "bold", "left")
        box(ax, (bar_x, y - 0.03), bar_w, bar_h, WHITE, BORDER, radius=0.06, lw=0.6)
        ax.add_patch(FancyBboxPatch((bar_x, y - 0.03), bar_w * rate / 100, bar_h,
                                    boxstyle="round,pad=0.02,rounding_size=0.06",
                                    linewidth=0, facecolor=TEAL if rate > 90 else BLUE, zorder=2))
        label(ax, 7.28, y + 0.12, f"{rate:.1f}% ({count})", 7.0, NAVY, "bold", "left")
    label(ax, 4.53, 2.05, "200-symbol message families", 7.1, INK, "bold", "left")
    family_lines = [
        f"Uniform bytes / printable ASCII: {family_rates['uniform_bytes']:.0f}%",
        f"Templated text: {family_rates['natural_text']:.1f}%",
        f"Repeated byte: {family_rates['adversarial_repeated']:.0f}%",
    ]
    for i, text in enumerate(family_lines):
        label(ax, 4.58, 1.70 - 0.30 * i, text, 6.9, MUTED, "normal", "left")

    # Panel 3: unchanged cover and protected external reconstruction record.
    label(ax, 8.70, 4.04, "3  COMMUNICATION BOUNDARY", 8.1, NAVY, "bold", "left")
    box(ax, (8.75, 3.03), 1.55, 0.73, PALE, BLUE)
    label(ax, 9.525, 3.47, "Shared cover", 7.5, NAVY, "bold")
    label(ax, 9.525, 3.22, "pixels unchanged", 6.6, MUTED)
    box(ax, (8.75, 1.86), 1.55, 0.91, PALE_GREEN, TEAL)
    label(ax, 9.525, 2.51, "External record", 7.1, NAVY, "bold")
    label(ax, 9.525, 2.26, "locations + residuals", 6.2, MUTED)
    label(ax, 9.525, 2.02, "AES-GCM protected", 6.2, TEAL, "bold")
    box(ax, (11.20, 2.40), 0.90, 0.85, WHITE, BORDER)
    label(ax, 11.65, 2.93, "Receiver", 7.4, NAVY, "bold")
    label(ax, 11.65, 2.65, "message", 7.0, MUTED)
    for y in [3.38, 2.28]:
        ax.add_patch(FancyArrowPatch((10.33, y), (11.14, 2.82), arrowstyle="-|>",
                                     mutation_scale=8, lw=1.2, color=BLUE,
                                     connectionstyle="arc3,rad=0.0", zorder=2))
    label(ax, 10.39, 1.43, "The receiver uses both the shared cover and the protected record", 6.6, MUTED)

    # Footer: guard against confusing assignment feasibility with channel recovery.
    label(ax, 6.25, 0.31,
          "Assignment feasibility on the original cover is distinct from exact recovery after channel changes.",
          7.2, NAVY, "bold")

    png = OUT / "FHAM_SPIC_Graphical_Abstract.png"
    pdf = OUT / "FHAM_SPIC_Graphical_Abstract.pdf"
    fig.savefig(png, dpi=300, facecolor=WHITE)
    fig.savefig(pdf, facecolor=WHITE, metadata={"Title": "Bounded assignment for fixed-cover image steganography"})
    plt.close(fig)

    caption = ("FHAM assigns message symbols to distinct nearby hash locations in an unchanged cover; "
               "measured feasibility depends on the cover codebook and symbol multiplicities.\n"
               "Creation disclosure: The layout and plotting script were prepared with assistance from "
               "OpenAI ChatGPT (Codex; GPT-6, OpenAI); the chart was rendered reproducibly with "
               "Matplotlib from archived CSV data. No generative image model or third-party artwork was used.")
    (OUT / "FHAM_SPIC_Graphical_Abstract_Caption.txt").write_text(caption + "\n", encoding="utf-8")
    provenance = {
        "purpose": "Graphical abstract for the revised SPIC manuscript.",
        "generated_by": "scripts/create_spic_graphical_abstract.py",
        "method": "Matplotlib vector diagram; no generative image model or third-party imagery.",
        "dimensions_px": list(plt.imread(png).shape[1::-1]),
        "dpi": 300,
        "source_files": {
            str(p.relative_to(ROOT)): sha256(p)
            for p in [CONTROLLED, STRESS, FAMILIES, ARTICLE]
        },
        "results": {
            "condition": "B=2, message length 200",
            "controlled": {"successes": int(controlled_200.sum()), "trials": int(len(controlled_200)), "percent": round(controlled_rate, 2)},
            "stress": {"successes": int(stress_200.sum()), "trials": int(len(stress_200)), "percent": round(stress_rate, 2)},
            "families_percent": {k: round(v, 2) for k, v in family_rates.items()},
        },
    }
    (OUT / "FHAM_SPIC_Graphical_Abstract.provenance.json").write_text(
        json.dumps(provenance, indent=2) + "\n", encoding="utf-8")

    for name in [png.name, pdf.name, "FHAM_SPIC_Graphical_Abstract_Caption.txt"]:
        (UPLOAD / name).write_bytes((OUT / name).read_bytes())
    print(json.dumps({"png": str(png), "pdf": str(pdf), "controlled": controlled_rate,
                      "stress": stress_rate, "families": family_rates}, indent=2))


if __name__ == "__main__":
    main()
