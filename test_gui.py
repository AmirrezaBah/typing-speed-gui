"""Tkinter smoke tests; skipped when a display is unavailable."""

import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from main import TypingApp


class GuiTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f'Tk display unavailable: {error}')
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name)
        (self.path / 'words_to_type_english.txt').write_text('one\none\ntwo\n')
        (self.path / 'words_to_type_french.txt').write_text('école\njusqu’à\n', encoding='utf-8')
        self.now = 100.0
        self.app = TypingApp(self.root, self.path, lambda: self.now)
        self.addCleanup(self.app.close)
        self.root.update()

    def test_round_and_restart(self):
        app = self.app
        self.assertEqual(app.entry.cget('state'), 'disabled')
        with patch('typing_test.random.shuffle', lambda words: None):
            app.choose('EN')
        self.assertEqual(app.ranges, [('1.0', '1.3'), ('1.4', '1.7'), ('1.8', '1.11')])
        app.start()
        self.assertEqual(app.timer.get(), '60')
        self.now = 110
        app.entry.insert(0, 'one')
        app.submit(SimpleNamespace(keysym='space'))
        self.assertEqual(tuple(map(str, app.text.tag_ranges('correct'))), ('1.0', '1.3'))
        self.assertEqual(tuple(map(str, app.text.tag_ranges('current'))), ('1.4', '1.7'))
        app.entry.insert(0, 'wrong')
        app.submit(SimpleNamespace(keysym='space'))
        self.assertEqual(app.accuracy.get(), '50.00%')
        self.now = 120
        app.entry.insert(0, 'two')
        app.submit(SimpleNamespace(keysym='Return'))
        self.assertFalse(app.active())
        self.assertIsNone(app.after_id)
        self.assertEqual(app.correct.get(), '2')
        self.assertTrue((self.path / 'scores.txt').exists())
        best = app.best
        app.restart()
        self.assertEqual(app.timer.get(), '60')
        self.assertEqual(app.accuracy.get(), '0.00%')
        self.assertEqual(app.best, best)

    def test_timeout_and_cancellation(self):
        app = self.app
        app.choose('FR')
        app.start()
        self.now = 160
        app.cancel_timer()
        app.tick()
        self.assertFalse(app.active())
        self.assertEqual(app.timer.get(), '0')
        self.assertEqual(app.entry.cget('state'), 'disabled')
        self.assertEqual(app.gross.get(), '0.0')
        app.choose('EN')
        app.start()
        self.assertIsNotNone(app.after_id)
        app.restart()
        self.assertIsNone(app.after_id)
        self.assertIsNone(app.session)


if __name__ == '__main__':
    unittest.main()
