"""
Output formatting (pretty reports, JSON, histograms).
"""

from dataclasses import asdict
from typing import Dict, List
import json

from .core import Result, SUCCESS_METER_WIDTH


# ANSI color codes
class C:
    RESET = "\033[0m"
    BOLD = "\033[1m"

    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    GRAY = "\033[90m"


USE_COLOR = True


def color(text: object, code: str) -> str:
    """Apply ANSI color code to text if USE_COLOR is enabled."""
    if not USE_COLOR:
        return str(text)
    return f"{code}{text}{C.RESET}"


def box(title: str) -> str:
    """Draw a box around a title."""
    # Title may include ANSI; length is "good enough" visually.
    line = "═" * (len(title) + 2)
    return f"\n╔{line}╗\n║ {title} ║\n╚{line}╝\n"


def _bar(current: int, maximum: int, width: int = 22) -> str:
    """Render a progress bar."""
    if maximum <= 0:
        maximum = 1
    filled = int(round((current / maximum) * width))
    filled = max(0, min(width, filled))
    return "█" * filled + "░" * (width - filled)


def _count_map(values: List[int]) -> Dict[int, int]:
    """Create a frequency map of values."""
    m: Dict[int, int] = {}
    for v in values:
        m[v] = m.get(v, 0) + 1
    return m


def render_pool_with_explosions(pool_desc: List[int], explosion_rolls: List[int]) -> str:
    """
    Color-code dice in the pool:
    - Exploded dice (originating from explosion rolls) are magenta.
    - Natural 10s (non-exploded) are yellow.
    - All other non-exploded dice are cyan.

    Uses a value->count multiset map of explosion_rolls; for equal values, any instance may be marked.
    """
    exploded_counts = _count_map(explosion_rolls)
    parts: List[str] = ["["]

    for idx, v in enumerate(pool_desc):
        is_exploded = exploded_counts.get(v, 0) > 0
        if is_exploded:
            exploded_counts[v] -= 1
            parts.append(color(str(v), C.MAGENTA + C.BOLD))
        else:
            if v == 10:
                parts.append(color(str(v), C.YELLOW + C.BOLD))
            else:
                parts.append(color(str(v), C.CYAN))

        if idx != len(pool_desc) - 1:
            parts.append(", ")
    parts.append("]")
    return "".join(parts)


def format_report(title: str, result: Result, *, show_explosion_details: bool = True) -> str:
    """Format a complete dice roll report."""
    lines: List[str] = []

    lines.append(box(color(title, C.BOLD + C.CYAN)))

    # Explosion indicator
    if result.exploded:
        boom = color("💥 EXPLOSIONS: ON", C.MAGENTA + C.BOLD)
    else:
        boom = color("⦿ EXPLOSIONS: OFF", C.GRAY)
    lines.append(boom)

    # Solver note
    if result.mode == "fast":
        lines.append(color("⚡ Fast mode: heuristic solver", C.CYAN))
    elif result.mode == "smart":
        lines.append(color("🔧 Smart mode: heuristic + repair pass", C.CYAN))
    elif result.mode == "strict":
        lines.append(color("✓ Strict mode: exact solver", C.GREEN))
    elif result.mode == "exact":
        if result.used_exact_solver:
            lines.append(color("✓ Exact solver: finished", C.GREEN))
        elif result.timed_out:
            lines.append(color("⏱ Exact solver: timed out → heuristic fallback", C.MAGENTA + C.BOLD))
        else:
            lines.append(color("ⓘ Exact mode: pool too large, using heuristic", C.MAGENTA))
    lines.append("")

    # Dice pool
    lines.append(color("Dice Pool:", C.BLUE + C.BOLD))
    if result.exploded and result.explosion_rolls:
        pool_str = render_pool_with_explosions(result.dice_final_sorted, result.explosion_rolls)
        legend = (
            f"  Legend: {color('original', C.CYAN)}  "
            f"{color('10', C.YELLOW + C.BOLD)}  "
            f"{color('exploded', C.MAGENTA + C.BOLD)}"
        )
        lines.append(f"  {pool_str}")
        lines.append(legend)
    else:
        pool_str = render_pool_with_explosions(result.dice_final_sorted, [])
        legend = f"  Legend: {color('10', C.YELLOW + C.BOLD)}  {color('other', C.CYAN)}"
        lines.append(f"  {pool_str}")
        lines.append(legend)
    lines.append("")

    achieved = len(result.successes)
    maxb = result.max_success_bound

    # Totals
    lines.append(color("Totals:", C.BLUE + C.BOLD))
    lines.append(f"  Total Dice: {color(len(result.dice_final_sorted), C.YELLOW)}")
    lines.append(f"  Sum of Dice: {color(result.total_sum, C.YELLOW)}")
    if result.threshold != 10:
        lines.append(f"  Threshold: {color(result.threshold, C.CYAN)}")
    lines.append(f"  Max Success Boundary (floor(total/{result.threshold})): {color(maxb, C.YELLOW)}")
    lines.append(f"  Overfill (wasted pips): {color(result.overfill, C.CYAN)}")

    # Status
    if achieved == maxb:
        status = color("OPTIMAL (hit theoretical ceiling)", C.GREEN + C.BOLD)
    else:
        status = color("Optimality not guaranteed (below ceiling)", C.MAGENTA + C.BOLD) if not result.verified_optimal else color(
            "OPTIMAL (verified by solver)", C.GREEN + C.BOLD
        )
    lines.append(f"  Status: {status}")
    lines.append("")

    # Success meter
    meter = _bar(achieved, maxb, width=SUCCESS_METER_WIDTH)
    lines.append(color("Success Meter:", C.GREEN + C.BOLD))
    lines.append(f"  [{color(meter, C.GREEN)}]  {color(achieved, C.GREEN + C.BOLD)} / {color(maxb, C.YELLOW)}")
    lines.append("")

    # Explosion details (post only)
    if result.exploded and show_explosion_details:
        lines.append(color("Explosion Rolls:", C.MAGENTA + C.BOLD))
        lines.append(f"  {color(str(sorted(result.explosion_rolls, reverse=True)), C.MAGENTA)}")
        lines.append("")

    # Success list
    lines.append(color(f"Successes ({achieved}):", C.GREEN + C.BOLD))
    for idx, combo in enumerate(result.successes, start=1):
        combo_sum = sum(combo)
        lines.append(
            f"  {color(f'#{idx:02d}', C.GREEN)} {combo}  "
            f"(sum={color(combo_sum, C.GREEN)})"
        )

    # Remainders (COUNT)
    lines.append("")
    lines.append(color("Remainders:", C.RED + C.BOLD))
    lines.append(f"  {color(str(result.remainders), C.RED)}")
    lines.append(f"  Remainder Dice Count: {color(result.remainder_count, C.RED + C.BOLD)}")

    return "\n".join(lines)


def format_json(result: Result) -> str:
    """Format result as JSON."""
    data = asdict(result)
    return json.dumps(data, indent=2)


def render_histogram(success_counts: List[int], width: int = 50) -> str:
    """
    Render ASCII histogram of success count distribution.
    """
    if not success_counts:
        return ""

    # Build distribution
    distribution: Dict[int, int] = {}
    for count in success_counts:
        distribution[count] = distribution.get(count, 0) + 1

    min_val = min(distribution.keys())
    max_val = max(distribution.keys())
    max_freq = max(distribution.values())

    lines: List[str] = []
    lines.append(color("Distribution Histogram:", C.BLUE + C.BOLD))

    for val in range(min_val, max_val + 1):
        freq = distribution.get(val, 0)
        if max_freq > 0:
            bar_len = int((freq / max_freq) * width)
        else:
            bar_len = 0

        bar = "█" * bar_len
        pct = (freq / len(success_counts)) * 100
        lines.append(
            f"  {color(f'{val:3d}', C.CYAN)}: {color(bar, C.GREEN)} "
            f"{color(freq, C.YELLOW)} ({color(f'{pct:5.2f}%', C.GRAY)})"
        )

    return "\n".join(lines)
