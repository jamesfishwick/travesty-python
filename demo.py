#!/usr/bin/env python3
"""Demonstration of different order levels in travesty generation."""

from travesty import TravestyGenerator


def demo_order(order: int, seed: int = 42) -> None:
    """Generate sample output for a given order."""
    gen = TravestyGenerator()
    gen.seed = seed
    gen.out_chars = 200
    gen.pat_length = order - 1
    gen.input_file = "sample.txt"
    gen.verse = False

    print(f"\n{'=' * 60}")
    print(f"ORDER {order} (pattern length = {order} characters)")
    print(f"{'=' * 60}")

    gen.clear_freq()
    gen.fill_array()
    gen.first_pattern()
    gen.init_skip()

    while gen.char_count < gen.out_chars:
        gen.match()
        new_char = gen.write_character()
        if new_char:
            gen.new_pattern(new_char)

    print("\n")


if __name__ == "__main__":
    print("\nTravesty Generator - Order Comparison Demo")
    print("Source: Hamlet's 'To be or not to be' soliloquy")

    for order in [3, 5, 7]:
        demo_order(order)
