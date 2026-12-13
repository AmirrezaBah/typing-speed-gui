"""Typing-test rules, scoring and local record storage."""

import math
import os
import random
import tempfile
import unicodedata
from pathlib import Path


def normalize(word):
    return unicodedata.normalize('NFC', word).replace('’', "'").casefold()


def load_words(path):
    words = Path(path).read_text(encoding='utf-8-sig').split()
    if not words:
        raise ValueError('The vocabulary file is empty.')
    words = [word.lower() for word in words]
    random.shuffle(words)
    return words


class TypingTest:
    def __init__(self, words, started_at, duration=60):
        if not words or duration <= 0:
            raise ValueError('A test needs words and a positive duration.')
        self.words = list(words)
        self.started_at = started_at
        self.duration = duration
        self.attempted = self.correct = self.characters = 0
        self.ended_at = None

    def elapsed(self, now):
        end = self.ended_at if self.ended_at is not None else now
        return min(self.duration, max(0, end - self.started_at))

    def remaining(self, now):
        return math.ceil(self.duration - self.elapsed(now)) if self.ended_at is None else 0

    def finish(self, now):
        if self.ended_at is None:
            self.ended_at = min(now, self.started_at + self.duration)

    def submit(self, word, now, separator=True):
        if self.ended_at is not None:
            return None
        if self.elapsed(now) >= self.duration:
            self.finish(now)
            return None
        word = word.strip()
        if not word:
            return None
        correct = normalize(word) == normalize(self.words[self.attempted])
        self.characters += len(word) + int(separator)
        self.attempted += 1
        self.correct += int(correct)
        if self.attempted == len(self.words):
            self.finish(now)
        return correct

    def statistics(self, now):
        accuracy = 100 * self.correct / self.attempted if self.attempted else 0
        minutes = max(1, self.elapsed(now)) / 60
        gross = self.characters / 5 / minutes
        net = max(0, gross - (self.attempted - self.correct) / minutes)
        return accuracy, gross, net


def load_scores(path):
    try:
        values = tuple(map(int, Path(path).read_text(encoding='utf-8').split()))
        if len(values) == 2 and min(values) >= 0:
            return values
    except (OSError, ValueError):
        pass
    return 0, 0


def save_scores(path, scores):
    path = Path(path)
    fd, temporary = tempfile.mkstemp(prefix='.scores-', dir=path.parent, text=True)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            stream.write(f'{scores[0]}\n{scores[1]}\n')
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)
