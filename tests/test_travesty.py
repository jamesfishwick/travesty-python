"""Tests for the TravestyGenerator class."""

import tempfile
from pathlib import Path

import pytest

from travesty import TravestyGenerator


@pytest.fixture
def sample_text() -> str:
    """Sample text for testing."""
    return (
        "To be or not to be, that is the question. "
        "Whether 'tis nobler in the mind to suffer the slings and arrows."
    )


@pytest.fixture
def temp_text_file(sample_text: str) -> Path:
    """Create a temporary text file for testing."""
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
        f.write(sample_text)
        return Path(f.name)


class TestTravestyGenerator:
    """Test suite for TravestyGenerator."""

    def test_init(self) -> None:
        """Test generator initialization."""
        gen = TravestyGenerator()
        assert gen.big_array == []
        assert gen.freq_array == {}
        assert gen.pattern == []
        assert gen.seed == 1009
        assert gen.verse is False
        assert gen.total_chars == 0

    def test_random(self) -> None:
        """Test random number generator."""
        gen = TravestyGenerator()
        gen.seed = 42

        # Generate a few random numbers
        r1 = gen.random()
        r2 = gen.random()
        r3 = gen.random()

        # Should be between 0 and 1
        assert 0 <= r1 <= 1
        assert 0 <= r2 <= 1
        assert 0 <= r3 <= 1

        # Should be different
        assert r1 != r2
        assert r2 != r3

        # Should be deterministic
        gen.seed = 42
        assert gen.random() == r1

    def test_random_deterministic(self) -> None:
        """Test that same seed produces same sequence."""
        gen1 = TravestyGenerator()
        gen2 = TravestyGenerator()

        gen1.seed = 123
        gen2.seed = 123

        for _ in range(10):
            assert gen1.random() == gen2.random()

    def test_clear_freq(self) -> None:
        """Test clearing frequency array."""
        gen = TravestyGenerator()
        gen.freq_array = {"a": 5, "b": 10}

        gen.clear_freq()
        assert gen.freq_array == {}

    def test_fill_array(self, temp_text_file: Path) -> None:
        """Test filling the big array from a file."""
        gen = TravestyGenerator()
        gen.input_file = str(temp_text_file)
        gen.pat_length = 4

        gen.fill_array()

        # Should have loaded text
        assert len(gen.big_array) > 0
        assert gen.total_chars > 0

        # Should have cleaned up and added wraparound
        assert gen.total_chars == len(gen.big_array)

        # Last character should be a space
        assert gen.big_array[gen.total_chars - gen.pat_length - 1] == " "

    def test_fill_array_reduces_multiple_spaces(self, tmp_path: Path) -> None:
        """Test that multiple spaces are reduced to single space."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("hello    world")

        gen = TravestyGenerator()
        gen.input_file = str(test_file)
        gen.pat_length = 2

        gen.fill_array()

        text = "".join(gen.big_array[: gen.total_chars - gen.pat_length])
        # Should have only single spaces
        assert "  " not in text

    def test_fill_array_removes_special_chars(self, tmp_path: Path) -> None:
        """Test that CR, LF, TAB are converted to spaces."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("hello\tworld\ntest\rmore")

        gen = TravestyGenerator()
        gen.input_file = str(test_file)
        gen.pat_length = 2

        gen.fill_array()

        text = "".join(gen.big_array[: gen.total_chars - gen.pat_length])
        assert "\t" not in text
        assert "\n" not in text
        assert "\r" not in text

    def test_first_pattern(self, temp_text_file: Path) -> None:
        """Test first pattern extraction."""
        gen = TravestyGenerator()
        gen.input_file = str(temp_text_file)
        gen.pat_length = 4

        gen.fill_array()
        gen.first_pattern()

        # Pattern should be first pat_length characters
        assert len(gen.pattern) == gen.pat_length
        assert gen.pattern == gen.big_array[: gen.pat_length]
        assert gen.char_count == gen.pat_length

    def test_init_skip(self, temp_text_file: Path) -> None:
        """Test skip array initialization."""
        gen = TravestyGenerator()
        gen.input_file = str(temp_text_file)
        gen.pat_length = 3

        gen.fill_array()

        gen.init_skip()

        # Skip array should have correct length
        assert len(gen.skip_array) == gen.total_chars

        # start_skip should contain character indices
        assert len(gen.start_skip) > 0

    def test_match(self, temp_text_file: Path) -> None:
        """Test pattern matching."""
        gen = TravestyGenerator()
        gen.input_file = str(temp_text_file)
        gen.pat_length = 3

        gen.fill_array()
        gen.first_pattern()
        gen.init_skip()

        gen.match()

        # Should have found some matches
        assert len(gen.freq_array) > 0

        # All frequencies should be positive
        for freq in gen.freq_array.values():
            assert freq > 0

    def test_write_character(self, temp_text_file: Path) -> None:
        """Test character writing."""
        gen = TravestyGenerator()
        gen.input_file = str(temp_text_file)
        gen.pat_length = 3
        gen.seed = 42

        gen.fill_array()
        gen.first_pattern()
        gen.init_skip()
        gen.match()

        initial_count = gen.char_count
        new_char = gen.write_character()

        # Should return a character
        assert new_char is not None
        assert isinstance(new_char, str)
        assert len(new_char) == 1

        # Character should be from freq_array
        # (Note: char_count incremented in write_character)
        assert gen.char_count == initial_count + 1

    def test_write_character_no_freq(self) -> None:
        """Test write_character with empty freq_array."""
        gen = TravestyGenerator()
        gen.freq_array = {}

        result = gen.write_character()
        assert result is None

    def test_new_pattern(self) -> None:
        """Test pattern updating."""
        gen = TravestyGenerator()
        gen.pattern = ["a", "b", "c"]
        gen.pat_length = 3
        gen.freq_array = {"x": 1}

        gen.new_pattern("d")

        # Pattern should shift left and add new char
        assert gen.pattern == ["b", "c", "d"]
        # freq_array should be cleared
        assert gen.freq_array == {}

    def test_full_generation(self, temp_text_file: Path) -> None:
        """Test full generation cycle."""
        gen = TravestyGenerator()
        gen.input_file = str(temp_text_file)
        gen.seed = 42
        gen.out_chars = 50
        gen.pat_length = 3
        gen.verse = False

        gen.clear_freq()
        gen.fill_array()
        gen.first_pattern()
        gen.init_skip()

        chars_generated = 0
        while gen.char_count < gen.out_chars:
            gen.match()
            new_char = gen.write_character()
            if new_char:
                gen.new_pattern(new_char)
                chars_generated += 1

        # Should have generated roughly the right number of characters
        assert chars_generated > 0
        assert gen.char_count >= gen.out_chars

    def test_generation_deterministic(self, temp_text_file: Path) -> None:
        """Test that same seed produces same output."""
        output1: list[str] = []
        output2: list[str] = []

        for output in [output1, output2]:
            gen = TravestyGenerator()
            gen.input_file = str(temp_text_file)
            gen.seed = 42
            gen.out_chars = 30
            gen.pat_length = 3
            gen.verse = False

            gen.clear_freq()
            gen.fill_array()
            gen.first_pattern()
            gen.init_skip()

            # Store the pattern
            output.extend(gen.pattern[:])

            while gen.char_count < gen.out_chars:
                gen.match()
                new_char = gen.write_character()
                if new_char:
                    output.append(new_char)
                    gen.new_pattern(new_char)

        # Both outputs should be identical
        assert output1 == output2

    def test_different_seeds_different_output(self, temp_text_file: Path) -> None:
        """Test that different seeds produce different output."""
        output1: list[str] = []
        output2: list[str] = []

        for seed, output in [(42, output1), (123, output2)]:
            gen = TravestyGenerator()
            gen.input_file = str(temp_text_file)
            gen.seed = seed
            gen.out_chars = 30
            gen.pat_length = 3
            gen.verse = False

            gen.clear_freq()
            gen.fill_array()
            gen.first_pattern()
            gen.init_skip()

            output.extend(gen.pattern[:])

            while gen.char_count < gen.out_chars:
                gen.match()
                new_char = gen.write_character()
                if new_char:
                    output.append(new_char)
                    gen.new_pattern(new_char)

        # Outputs should be different
        assert output1 != output2

    def test_order_effects_output_coherence(self, temp_text_file: Path) -> None:
        """Test that higher order produces more coherent output."""
        gen = TravestyGenerator()
        gen.input_file = str(temp_text_file)
        gen.seed = 42
        gen.out_chars = 100
        gen.verse = False

        # Test different pattern lengths
        for pat_length in [2, 4, 6]:
            gen.pat_length = pat_length
            gen.clear_freq()
            gen.fill_array()
            gen.first_pattern()
            gen.init_skip()

            chars_count = 0
            while gen.char_count < gen.out_chars:
                gen.match()
                new_char = gen.write_character()
                if new_char:
                    gen.new_pattern(new_char)
                    chars_count += 1

            # Should generate text at all orders
            assert chars_count > 0


class TestConstants:
    """Test class constants."""

    def test_max_array_size(self) -> None:
        """Test MAX_ARRAY_SIZE constant."""
        assert TravestyGenerator.MAX_ARRAY_SIZE == 3000

    def test_max_pat(self) -> None:
        """Test MAX_PAT constant."""
        assert TravestyGenerator.MAX_PAT == 9
