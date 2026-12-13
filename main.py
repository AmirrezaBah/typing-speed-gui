"""Bilingual, 60-second Tkinter typing-speed challenge."""

import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from typing_test import TypingTest, load_words, load_scores, save_scores

ROOT_COLOR = '#C7D9DD'
TEXT_AREA_COLOR = '#EEF1DA'
BUTTON_COLOR = '#ADB2D4'
LABEL_FONT = ('Courier', 14, 'bold')
TEXT_FONT = ('Courier', 20, 'bold')
BUTTON_FONT = ('Courier', 12, 'bold')
FILES = {'EN': 'words_to_type_english.txt', 'FR': 'words_to_type_french.txt'}


class TypingApp:
    def __init__(self, root, base_dir=None, clock=time.monotonic):
        self.root = root
        self.clock = clock
        self.base_dir = Path(base_dir) if base_dir is not None else Path(__file__).resolve().parent
        self.score_path = self.base_dir / 'scores.txt'
        self.best = load_scores(self.score_path)
        self.words = []
        self.ranges = []
        self.session = None
        self.after_id = None
        root.title('Typing Speed Test GUI')
        root.config(bg=ROOT_COLOR, padx=20, pady=20)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        self.text = tk.Text(root, bg=TEXT_AREA_COLOR, font=TEXT_FONT, width=36,
                            height=10, wrap='word', padx=20, pady=20)
        self.text.grid(row=0, column=0, rowspan=7, sticky='nsew', padx=10, pady=10)
        self.text.tag_config('current', background='#1fd92d')
        self.text.tag_config('correct', foreground='#0096FF')
        self.text.tag_config('incorrect', foreground='#D70040')
        self.text.insert('1.0', 'Choose English or French to begin.')
        self.text.config(state='disabled')
        tk.Label(root, text='Type here (Space or Enter):', font=LABEL_FONT,
                 bg=ROOT_COLOR).grid(row=7, column=0, sticky='w', padx=10)
        self.entry = tk.Entry(root, font=TEXT_FONT, bg=TEXT_AREA_COLOR, state='disabled')
        self.entry.grid(row=8, column=0, sticky='ew', padx=10, pady=10)
        self.entry.bind('<space>', self.submit)
        self.entry.bind('<Return>', self.submit)
        for event in ('<<Paste>>', '<<PasteSelection>>', '<Shift-Insert>'):
            self.entry.bind(event, lambda event: 'break')

        self.timer = tk.StringVar(value='60')
        self.correct = tk.StringVar(value='0')
        self.accuracy = tk.StringVar(value='0.00%')
        self.gross = tk.StringVar(value='0.0')
        self.net = tk.StringVar(value='0.0')
        self.best_text = tk.StringVar(value=f'{self.best[0]} / {self.best[1]}')
        for row, (label, variable) in enumerate((('Time left (s)', self.timer),
                ('Correct words', self.correct), ('Accuracy', self.accuracy),
                ('Gross WPM', self.gross), ('Net WPM', self.net),
                ('Best gross / net', self.best_text))):
            tk.Label(root, text=label, bg=ROOT_COLOR, font=LABEL_FONT).grid(
                row=row, column=1, sticky='w', padx=10)
            tk.Label(root, textvariable=variable, bg=TEXT_AREA_COLOR, width=13).grid(
                row=row, column=2, sticky='e', padx=10)
        self.en = tk.Button(root, text='English', bg=BUTTON_COLOR, command=lambda: self.choose('EN'))
        self.fr = tk.Button(root, text='Français', bg=BUTTON_COLOR, command=lambda: self.choose('FR'))
        self.en.grid(row=6, column=1, sticky='ew', padx=10)
        self.fr.grid(row=6, column=2, sticky='ew', padx=10)
        self.start_button = tk.Button(root, text='Start', font=BUTTON_FONT, bg='#0f9f1a',
                                      state='disabled', command=self.start)
        self.start_button.grid(row=8, column=1, sticky='ew', padx=10)
        tk.Button(root, text='Restart', font=BUTTON_FONT, bg='#9F0F0F', fg='white',
                  command=self.restart).grid(row=8, column=2, sticky='ew', padx=10)
        self.status = tk.StringVar(value='Select a language to load the words.')
        tk.Label(root, textvariable=self.status, bg=ROOT_COLOR, wraplength=680,
                 justify='left').grid(row=9, column=0, columnspan=3, sticky='w', padx=10)
        root.protocol('WM_DELETE_WINDOW', self.close)

    def active(self):
        return self.session is not None and self.session.ended_at is None

    def cancel_timer(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def restart(self):
        self.cancel_timer()
        self.session = None
        self.words = []
        self.ranges = []
        self.entry.config(state='normal')
        self.entry.delete(0, 'end')
        self.entry.config(state='disabled')
        self.text.config(state='normal')
        self.text.delete('1.0', 'end')
        self.text.insert('1.0', 'Choose English or French to begin.')
        self.text.config(state='disabled')
        self.timer.set('60')
        self.correct.set('0')
        self.accuracy.set('0.00%')
        self.gross.set('0.0')
        self.net.set('0.0')
        self.start_button.config(state='disabled')
        self.en.config(state='normal')
        self.fr.config(state='normal')
        self.status.set('Select a language to load the words.')

    def choose(self, language):
        if self.active():
            return
        try:
            words = load_words(self.base_dir / FILES[language])
        except (OSError, ValueError) as error:
            messagebox.showerror('Vocabulary unavailable', str(error), parent=self.root)
            return
        self.restart()
        self.words = words
        self.text.config(state='normal')
        self.text.delete('1.0', 'end')
        for word in words:
            start = self.text.index('end-1c')
            self.text.insert('end-1c', word)
            end = self.text.index('end-1c')
            self.ranges.append((start, end))
            self.text.insert('end-1c', ' ')
        self.text.config(state='disabled')
        self.highlight(0)
        self.start_button.config(state='normal')
        self.status.set('Press Start, then type each highlighted word.')

    def highlight(self, index):
        self.text.tag_remove('current', '1.0', 'end')
        if index < len(self.ranges):
            start, end = self.ranges[index]
            self.text.tag_add('current', start, end)
            self.text.see(start)

    def start(self):
        if not self.words or self.session is not None:
            return
        self.session = TypingTest(self.words, self.clock())
        self.entry.config(state='normal')
        self.entry.focus_set()
        self.start_button.config(state='disabled')
        self.en.config(state='disabled')
        self.fr.config(state='disabled')
        self.status.set('Type the highlighted word, then press Space or Enter.')
        self.tick()

    def update_stats(self, now):
        accuracy, gross, net = self.session.statistics(now)
        self.correct.set(str(self.session.correct))
        self.accuracy.set(f'{accuracy:.2f}%')
        self.gross.set(f'{gross:.1f}')
        self.net.set(f'{net:.1f}')

    def tick(self):
        self.after_id = None
        if not self.active():
            return
        now = self.clock()
        if self.session.remaining(now) == 0:
            self.finish(now)
        else:
            self.timer.set(str(self.session.remaining(now)))
            self.update_stats(now)
            self.after_id = self.root.after(100, self.tick)

    def submit(self, event=None):
        if not self.active():
            return 'break'
        now = self.clock()
        index = self.session.attempted
        correct = self.session.submit(self.entry.get(), now, getattr(event, 'keysym', '') == 'space')
        self.entry.delete(0, 'end')
        if correct is not None:
            self.text.tag_add('correct' if correct else 'incorrect', *self.ranges[index])
            self.highlight(self.session.attempted)
            self.update_stats(now)
        if self.session.ended_at is not None:
            self.finish(now)
        return 'break'

    def finish(self, now):
        self.cancel_timer()
        self.session.finish(now)
        self.entry.delete(0, 'end')
        self.entry.config(state='disabled')
        self.text.tag_remove('current', '1.0', 'end')
        self.timer.set('0')
        self.update_stats(now)
        _, gross, net = self.session.statistics(now)
        best = max(self.best[0], int(gross)), max(self.best[1], int(net))
        self.status.set('Round complete. Choose a language or Restart to play again.')
        if best != self.best:
            self.best = best
            self.best_text.set(f'{best[0]} / {best[1]}')
            try:
                save_scores(self.score_path, best)
            except OSError as error:
                self.status.set(f'Round complete. Could not save records: {error}')
        self.en.config(state='normal')
        self.fr.config(state='normal')

    def close(self):
        self.cancel_timer()
        self.root.destroy()


def main():
    root = tk.Tk()
    TypingApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
