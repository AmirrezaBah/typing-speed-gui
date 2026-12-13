# Typing Speed GUI

A bilingual Python desktop typing-speed test built with Tkinter. It features randomized English and French vocabulary, a 60-second challenge, live word-level feedback, gross and net WPM, accuracy, and persistent personal records.

## Features

- 422 English and 459 French vocabulary entries, shuffled for each new round.
- Position-based highlighting, including repeated words.
- Live countdown based on a monotonic clock.
- Blue feedback for correct words and red feedback for incorrect words.
- Case-insensitive word matching, including Unicode normalization and straight/curly apostrophe equivalence.
- Live accuracy, gross WPM, net WPM and local best scores.
- Reliable restart, timeout handling and automatic completion when all words have been submitted.

## Getting started

Python 3.10 or later is recommended. No third-party Python packages are needed. Tkinter must be installed with Python, and a graphical desktop is required. On Debian/Ubuntu, install it with `sudo apt install python3-tk` if necessary.

```bash
git clone https://github.com/AmirrezaBah/typing-speed-gui.git
cd typing-speed-gui
python main.py
```

## How to play

1. Select English or French.
2. Click **Start** to begin the 60-second test.
3. Type each highlighted word and submit it with Space or Enter.
4. Review the live statistics and final scores. Select a language for a new round, or use **Restart** to reset the interface.

Blank submissions are ignored. Input after the deadline and unsubmitted text are not counted. The round also ends if the vocabulary is exhausted. Common paste shortcuts are disabled, but this is not a competitive anti-cheat system.

## Scoring

Let C be the number of submitted characters (including Space delimiters, but not Enter), A the number of attempted words, K the number of correct words, and M the elapsed time in minutes. The time denominator has a one-second minimum to avoid division by zero for immediate submissions.

- Word accuracy = 100 × K / A (zero if there are no attempts).
- Gross WPM = C / (5 × M).
- Net WPM = max(0, Gross WPM − (A − K) / M).

Only the final submitted text is counted; corrected keystrokes and unsubmitted text do not contribute. The standard five-character word convention is used, with a penalty of one standardized word per incorrect submission. The scores are not intended to match every third-party typing-test methodology.

Personal gross and net WPM records are maintained independently, truncated to whole numbers and stored in `scores.txt` beside the application. Missing or invalid score files start at zero. The file is generated locally and excluded from Git. Old records use the original two-number format, but records from the earlier scoring algorithm are not directly comparable; delete the local file if you want to start fresh. Concurrent instances are not coordinated.

## Project structure

| File | Purpose |
| --- | --- |
| `main.py` | Tkinter interface, countdown and word highlighting |
| `typing_test.py` | Test state, word matching, scoring and score storage |
| `words_to_type_english.txt` | Original English vocabulary |
| `words_to_type_french.txt` | Original French vocabulary |
| `test_typing.py` | Eight logic and persistence regression tests |
| `test_gui.py` | Two Tkinter smoke tests |

## Testing

```bash
python -m unittest -v
```

The GUI tests are skipped if a graphical display is unavailable. On Linux with Xvfb installed, run the complete suite in a virtual display:

```bash
xvfb-run -a python -m unittest -v
```

Tests use temporary vocabulary files and a controllable clock, so they do not modify personal records or require waiting for a full minute.

## Limitations

This is a local educational typing test, not a standardized typing certification tool. Vocabulary lists are the original project assets. Results depend on the vocabulary, scoring conventions and chosen submission method. No online leaderboard or account system is included.

## Author

Amirreza Bahmani
