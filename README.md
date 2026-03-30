# Travesty Generator (Python)

A Python translation of Hugh Kenner and Joseph O'Rourke's 1984 "Travesty Generator" originally published in [_Byte_ Magazine](https://archive.org/details/byte-magazine-1984-11/page/n129).

This program generates literary "travesties" or parodic versions of literary texts using n-order Markov chains. The statistical distribution of any n-length string of characters in the output matches the distribution in the original text.

## What It Does

The Travesty Generator analyzes patterns in source text and generates new text that maintains the same statistical character distributions. For example, given Shakespeare as input, it produces text that "sounds like" Shakespeare but is actually meaningless - a literary travesty.

Based on Brian Hayes' article in _Scientific American_ (November 1983), the algorithm ensures:
> "Any pattern n characters long in the output has occurred somewhere in the input, and at about the same frequency."

## Installation

Requires Python 3.6 or higher. No external dependencies needed.

```bash
git clone <this-repo>
cd travesty-python
chmod +x travesty.py
```

## Usage

### Basic Usage

```bash
python travesty.py
```

Or make it executable:

```bash
./travesty.py
```

### Interactive Prompts

The program will ask you for:

1. **Seed** (1-1000): Random number generator seed for reproducible results
2. **Output length**: Number of characters to generate
3. **Order** (2-9): Pattern length (higher = more coherent, lower = more chaotic)
4. **Input file**: Path to your source text file
5. **Mode** (prose/verse):
   - Prose: ~50 character line breaks
   - Verse: Respects line breaks marked with `|` in input

### Example Session

```
Enter a Seed (1..1000) for the randomizer: 42
Number of characters to be output? 500
What order? <2-9>: 5
Name of input file? shakespeare.txt
Prose or Verse? <p/v>: p
Characters read, plus wraparound =  1247
[generated text appears here...]
```

## Order Parameter Explained

The "order" determines pattern length and greatly affects output quality:

- **Order 2-3**: Chaotic, word-like fragments
- **Order 4-5**: Recognizable words, nonsensical sentences (good for surreal poetry)
- **Order 6-7**: More coherent phrases (best for poetry experimentation)
- **Order 8-9**: Nearly quotes original text

For poetry writing, try **order 5-6** for the sweet spot between coherence and creativity.

## Preparing Input Text

### Prose Mode

Any plain text file works. The program automatically:

- Converts tabs, carriage returns, and line feeds to spaces
- Reduces multiple spaces to single spaces

### Verse Mode

For poetry that respects line structure:

1. Add `|` at the end of each line in your input
2. Select "v" when prompted for Prose/Verse
3. Output will break at original line boundaries

Example input for verse mode:

```
To be, or not to be, that is the question:|
Whether 'tis nobler in the mind to suffer|
The slings and arrows of outrageous fortune,|
```

## Sample Input Files

Create a sample file to experiment:

```bash
echo "The quick brown fox jumps over the lazy dog. The dog was not amused by the quick fox. The brown fox was very quick indeed." > sample.txt
python travesty.py
# Use: seed=42, output=200, order=5, file=sample.txt, mode=p
```

## For Poetry Writing

### Suggested Workflow

1. **Collect source material**: Gather poems or prose you admire
2. **Experiment with order**: Try different values (4-7 works well)
3. **Generate variations**: Run multiple times with different seeds
4. **Extract gems**: Pick interesting phrases and fragments
5. **Edit & refine**: Use generated text as creative prompts

### Tips

- Mix multiple poets by concatenating their works into one input file
- Lower order (3-4) for experimental/surreal poetry
- Higher order (6-7) for more readable pastiche
- Use verse mode with `|` markers for line-aware generation
- Same seed = reproducible output (useful for revisiting good results)

## Technical Details

- Maximum input size: 3,000 characters
- Maximum pattern length: 9 characters
- Uses skip array optimization for efficient pattern matching
- Simple linear congruential random number generator (matches original)

## Differences from Original Pascal

- Uses Python dictionaries instead of ASCII-indexed arrays
- Dynamic string handling vs fixed arrays
- UTF-8 support (gracefully handles non-ASCII)
- More flexible file handling
- Interactive error handling and validation

## Original Source

This is a faithful translation of the Pascal program published in:

- Kenner, Hugh and O'Rourke, Joseph. "A Travesty Generator for Micros." _Byte Magazine_, November 1984.

## License

This translation maintains the spirit of the original 1984 publication. The algorithm itself is based on Brian Hayes' public domain work from _Scientific American_.

## Further Reading

- Hayes, Brian. "A Progress Report on the Fine Art of Turning Literature into Drivel." _Scientific American_, November 1983.
- Original article: <https://archive.org/details/byte-magazine-1984-11/page/n129>
