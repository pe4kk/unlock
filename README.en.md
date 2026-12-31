<img src="interface/logo.svg" width="140" alt="Unlock logo: an eye whose pupil is a keyhole">

# Unlock

[Lire en français](README.md)

A free coach for Deadlock that runs next to the game. It analyses your games by itself, finds your weak spot, sets you a goal
and learns from YouTube videos.

**See it online, even on a phone: <https://pe4kk.github.io/unlock/>**
Give your Steam name there: your games are analysed in your browser, and stay there. Your name is only used to ask deadlock-api.com for your games. If you paste a custom Steam link (`/id/name`), an online service (Cloudflare) asks Steam which player it is, and keeps nothing about you.
Only if you turn on sharing in Settings, your opinions on the instructions, your answers to the questions and your settings go through an online service (Cloudflare) to follow you across devices.

The page opens in English if your browser isn't in French. You can change the language in the Settings, top right.

## Installation (Windows)

The website is enough to review your games. The installation adds explanations **during** the game. It is still in testing.

1. Download [installer.bat](https://pe4kk.github.io/unlock/installer.bat), one small file.
2. Double-click it. If Python, a free program, is missing, it offers to install it.
3. The page opens. In the Settings, top right, "All set?" tells you what's left to set up.

Windows may show a warning, because this file isn't signed: that's normal for a small fan project, and all the code can be read
here. If Windows refuses to open it, don't lower your security: use the website.

Unlock then starts with Windows, without a window. The "Unlock" icon on the desktop opens the page. In the Settings you can pick
your heroes, turn off the pop-up, update and stop Unlock. You can uninstall it from the Start menu.

Everything is in `C:\Users\<you>\DeadlockCoach`: `programme` is replaced at each update, `donnees` (settings, history) never is.
If something goes wrong: `donnees\journal.txt`.

## During the game: a pop-up at each death

It says what went wrong between your previous death and this one: alone on their side, a lot of unspent souls, already
low on health, farming too slowly, too far from your team's fights. Two settings, only once:

1. Steam > right-click Deadlock > Properties > Launch options: type `-condebug`. The game then keeps a log, where Unlock reads
   your match number.
2. In Deadlock, video options: choose "borderless windowed". A pop-up can't show on top of real full screen.

Good to know:

- The pop-up arrives **about 35 seconds after the death**: that is the delay of the spectator broadcast.
- It never takes the mouse or the keyboard, and goes away by itself. To turn it off or move it: the Settings.
- **Not every game is broadcast**: on 31 December 2026, 9 out of 14 were, sometimes after a one-minute wait. Without a broadcast there is no
  pop-up; the game is analysed afterwards, as usual.
- It only talks about what has already happened to you, never about where enemies are now. Valve hasn't published a rule on
  this kind of tool for Deadlock (checked on 31 December 2026), and the Steam agreement lets it act against anything that gives an unfair
  advantage. Nobody can promise zero risk: it's up to you, especially in ranked games.

## What it does

- **Games**: reads your history, then each new game. If one is still missing after 10 minutes, open it in your history in Deadlock.
- **Profile**: compares you with your teammates in the same games, which cancels out wins and losses.
- **Review**: for each game, says what was really missing and leads to the tip that answers it.
- **Deaths**: where, how many against how many, who was around, and the main cause.
- **Tips**: lane, macro, fights and your heroes. Your 3 priorities first, each tip with its diagram.
- **Goal**: only one, over 5 games, based on your habits.
- **Notebook**: every note taken by an AI in each video, with the exact moment. The English version of these notes is translated by an AI.

## Limits

- The data shows neither aim nor the abilities used.
- Positions are corrected, but remain off by more than 35 m in about 2 to 3% of cases (9,614 positions checked).
- Unlock compares you with your teammates, taking the heroes into account, not yet with the same hero at your level.
- The AI can be wrong about a video: open the link before adopting a rule.

## Privacy and security

- The coach doesn't modify the game and doesn't read its memory. It reads the game log, the spectator broadcast, Steam's recent web
  cache (every 30 seconds, to find your finished games), your launch options and your Steam account number.
- Unlock is a fan project, not affiliated with Valve. Its logo is inspired by Deadlock's.
- On the online page, the Python code runs in the browser with [Pyodide](https://pyodide.org) (MPL 2.0 licence).
- The images come from deadlock-api.com and belong to Valve. The fonts are free: Barlow, Limelight, Outfit, IBM Plex Sans and Trocchi (OFL licence).
- The games come from <https://deadlock-api.com>, a community service independent of Valve: it receives your Steam account number,
  your match numbers and their download code. They are public there.
- "Update" downloads and runs the code from this GitHub repository.

## For those who code

The code, comments and other documents are in French. Tests: `py -m unittest`. Translations: `interface/anglais/` (see the top of `traduction.py`).
