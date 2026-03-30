#!/usr/bin/env python3
"""
A Travesty Generator
Kenner/O'Rourke, 5/9/84
Python translation from Pascal

Based on Brian Hayes' article in Scientific American, November 1983.
Scans a text and generates an n-order simulation of its letter combinations.
For order n, the relation of output to input is exactly:
    "Any pattern n characters long in the output has occurred somewhere
     in the input, and at about the same frequency."
"""

import sys
from typing import Dict, List, Optional


class TravestyGenerator:
    """Generates literary travesties using Markov-like patterns."""

    MAX_ARRAY_SIZE = 3000  # Maximum number of text chars
    MAX_PAT = 9  # Maximum pattern length

    def __init__(self) -> None:
        self.big_array: List[str] = []
        self.freq_array: Dict[str, int] = {}
        self.start_skip: Dict[str, int] = {}
        self.pattern: List[str] = []
        self.skip_array: List[int] = []
        self.out_chars: int = 0
        self.pat_length: int = 0
        self.char_count: int = 0
        self.verse: bool = False
        self.near_end: bool = False
        self.total_chars: int = 0
        self.seed: int = 1009
        self.input_file: str = ""

    def random(self) -> float:
        """Simple random number generator from original Pascal."""
        result = self.seed / 1009
        self.seed = (31 * self.seed + 11) % 1009
        return result

    def in_params(self) -> None:
        """Obtains user's instructions."""
        while True:
            try:
                self.seed = int(input("Enter a Seed (1..1000) for the randomizer: "))
                if 1 <= self.seed <= 1000:
                    break
                print("Seed must be between 1 and 1000")
            except ValueError:
                print("Please enter a valid integer")

        while True:
            try:
                self.out_chars = int(input("Number of characters to be output? "))
                if self.out_chars > 0:
                    break
                print("Must be positive")
            except ValueError:
                print("Please enter a valid integer")

        while True:
            try:
                order = int(input(f"What order? <2-{self.MAX_PAT}>: "))
                if 2 <= order <= self.MAX_PAT:
                    self.pat_length = order - 1
                    break
                print(f"Order must be between 2 and {self.MAX_PAT}")
            except ValueError:
                print("Please enter a valid integer")

        while True:
            in_file = input("Name of input file? ")
            try:
                with open(in_file, encoding="utf-8", errors="ignore"):
                    # Just test if we can open it
                    pass
                self.input_file = in_file
                break
            except FileNotFoundError:
                print(f'File "{in_file}" not found. Please try again.')

        response = input("Prose or Verse? <p/v>: ").lower()
        self.verse = response == "v"

    def clear_freq(self) -> None:
        """Clears frequency array."""
        self.freq_array = {}

    def fill_array(self) -> None:
        """
        Moves textfile from disk into big_array, cleaning it up and
        reducing any run of blanks to one blank. Then copies to end of
        array a string of its opening characters as long as the pattern,
        in effect wrapping the end to the beginning.
        """
        with open(self.input_file, encoding="utf-8", errors="ignore") as f:
            text = f.read()

        # Cleanup: convert CR, LF, TAB to spaces
        text = text.replace("\r", " ").replace("\n", " ").replace("\t", " ")

        # Reduce multiple spaces to single space
        cleaned = []
        prev_blank = False
        for ch in text:
            if ch == " ":
                if not prev_blank:
                    cleaned.append(ch)
                    prev_blank = True
            else:
                cleaned.append(ch)
                prev_blank = False

            if len(cleaned) >= self.MAX_ARRAY_SIZE - self.MAX_PAT:
                break

        self.big_array = cleaned
        self.total_chars = len(self.big_array)

        # Ensure ends with space
        if self.big_array and self.big_array[-1] != " ":
            self.big_array.append(" ")
            self.total_chars += 1

        # Copy front to back for wraparound
        for i in range(self.pat_length):
            if i < len(self.big_array):
                self.big_array.append(self.big_array[i])

        self.total_chars = len(self.big_array)
        print(f"Characters read, plus wraparound = {self.total_chars:4}")

    def first_pattern(self) -> None:
        """
        The first n-1 characters of the input file are placed in the
        Pattern array. The Pattern is written at the head of output.
        """
        self.pattern = self.big_array[: self.pat_length]
        self.char_count = self.pat_length
        self.near_end = False

        if self.verse:
            print(" ", end="")  # Align first line

        for ch in self.pattern:
            print(ch, end="")

    def init_skip(self) -> None:
        """
        The i-th entry of skip_array contains the smallest index j > i
        such that big_array[j] = big_array[i]. Thus skip_array links
        together all identical characters in big_array. start_skip
        contains the index of the first occurrence of each character.
        """
        # Initialize start_skip with total_chars + 1 for all possible characters
        self.start_skip = {}

        # Build skip array from end to beginning
        self.skip_array = [self.total_chars + 1] * self.total_chars

        for j in range(self.total_chars - 1, -1, -1):
            ch = self.big_array[j]
            self.skip_array[j] = self.start_skip.get(ch, self.total_chars + 1)
            self.start_skip[ch] = j

    def match(self) -> None:
        """
        Checks big_array for strings that match pattern; for each match
        found, notes following character and increments its count in
        freq_array.
        """
        if not self.pattern:
            return

        ch1 = self.pattern[0]
        i = self.start_skip.get(ch1, self.total_chars + 1) - 1

        while i + self.pat_length + 1 < self.total_chars:
            j = 0
            found = True

            while found and j < self.pat_length:
                if self.big_array[i + j + 1] != self.pattern[j]:
                    found = False
                else:
                    j += 1

            if found:
                # Note next char and increment freq_array
                nxt_ch = self.big_array[i + self.pat_length + 1]
                self.freq_array[nxt_ch] = self.freq_array.get(nxt_ch, 0) + 1

            # Skip to next matching position
            if i + 1 < len(self.skip_array):
                i = self.skip_array[i + 1] - 1
            else:
                break

    def write_character(self) -> Optional[str]:
        """
        The next character is written. It is chosen at random from
        characters accumulated in freq_array during last scan of input.
        """
        if not self.freq_array:
            return None

        # Sum counts in freq_array
        total = sum(self.freq_array.values())

        # Choose character by successive subtractions
        toss = int(total * self.random()) + 1

        for ch, freq in sorted(self.freq_array.items()):
            toss -= freq
            if toss <= 0:
                new_char = ch
                break
        else:
            # Fallback if we somehow don't find a character
            new_char = list(self.freq_array.keys())[0]

        # Write character (skip pipe character)
        if new_char != "|":
            print(new_char, end="")

        self.char_count += 1

        # Line breaking logic
        if self.char_count % 50 == 0:
            self.near_end = True

        if self.verse and new_char == "|":
            print()  # New line

        if self.near_end and new_char == " ":
            print()
            if self.verse:
                print("     ", end="")
            self.near_end = False

        return new_char

    def new_pattern(self, new_char: str) -> None:
        """
        Removes the first character of the pattern and appends the
        character just printed. freq_array is zeroed in preparation
        for a new scan.
        """
        self.pattern = self.pattern[1:] + [new_char]
        self.clear_freq()

    def run(self) -> None:
        """Main program execution."""
        self.clear_freq()
        self.in_params()
        self.fill_array()
        self.first_pattern()
        self.init_skip()

        while self.char_count < self.out_chars:
            self.match()
            new_char = self.write_character()
            if new_char:
                self.new_pattern(new_char)

        print()  # Final newline


def main() -> None:
    """Entry point for the travesty generator."""
    generator = TravestyGenerator()
    try:
        generator.run()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nError: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
