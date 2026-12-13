import tempfile
import unittest
from pathlib import Path

from typing_test import TypingTest, load_words, load_scores, save_scores


class TypingTests(unittest.TestCase):
    def test_scoring(self):
        session = TypingTest(['hello', 'world', 'test'], 0)
        self.assertTrue(session.submit('hello', 10))
        self.assertFalse(session.submit('wrong', 20))
        session.finish(60)
        accuracy, gross, net = session.statistics(100)
        self.assertEqual(accuracy, 50)
        self.assertAlmostEqual(gross, 2.4)
        self.assertAlmostEqual(net, 1.4)

    def test_empty_submission(self):
        session = TypingTest(['hello'], 0)
        self.assertIsNone(session.submit('  ', 1))
        self.assertEqual(session.attempted, 0)
        self.assertEqual(session.statistics(1), (0, 0, 0))

    def test_deadline(self):
        session = TypingTest(['hello'], 10)
        self.assertEqual(session.remaining(10), 60)
        self.assertEqual(session.remaining(69.99), 1)
        self.assertIsNone(session.submit('hello', 70))
        self.assertEqual(session.attempted, 0)
        self.assertEqual(session.elapsed(100), 60)
        self.assertEqual(session.remaining(100), 0)

    def test_last_word_and_early_finish(self):
        session = TypingTest(['one', 'one'], 0)
        self.assertTrue(session.submit('one', 5))
        self.assertTrue(session.submit('one', 12, separator=False))
        self.assertEqual(session.ended_at, 12)
        self.assertIsNone(session.submit('one', 13))
        self.assertAlmostEqual(session.statistics(60)[1], 7)

    def test_french_accents(self):
        session = TypingTest(['jusqu’à', 'école'], 0)
        self.assertTrue(session.submit("JUSQU'À", 1))
        self.assertTrue(session.submit('e\u0301cole', 2))

    def test_net_is_nonnegative(self):
        session = TypingTest(['longword'], 0)
        session.submit('x', 30)
        self.assertEqual(session.statistics(30)[2], 0)

    def test_vocabulary(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'words.txt'
            path.write_text('École\n\nHello\n', encoding='utf-8-sig')
            self.assertCountEqual(load_words(path), ['école', 'hello'])
            path.write_text(' \n')
            with self.assertRaises(ValueError):
                load_words(path)

    def test_scores(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'scores.txt'
            self.assertEqual(load_scores(path), (0, 0))
            for invalid in ('broken', '1', '-1\n5', '1\n2\n3'):
                path.write_text(invalid)
                self.assertEqual(load_scores(path), (0, 0))
            save_scores(path, (42, 33))
            self.assertEqual(load_scores(path), (42, 33))
            self.assertEqual(list(path.parent.iterdir()), [path])


if __name__ == '__main__':
    unittest.main()
