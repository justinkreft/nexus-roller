"""
Dice rolling and explosion mechanics.
"""

from typing import List
import random

from .core import DIE_SIDES


def roll_d10(n: int, rng: random.Random) -> List[int]:
    """Roll n ten-sided dice."""
    return [rng.randint(1, DIE_SIDES) for _ in range(n)]


def resolve_explosions(current_pool: List[int], rng: random.Random) -> List[int]:
    """
    Explosion rule:
    - For each natural 10 in the current pool, roll one additional die.
    - If any exploded die is also a natural 10, it triggers another roll (chain).
    Returns ONLY the additional dice produced (not including current_pool).
    """
    additional: List[int] = []
    queue = current_pool.count(10)

    while queue > 0:
        new_rolls = roll_d10(queue, rng)
        additional.extend(new_rolls)
        queue = new_rolls.count(10)

    return additional
