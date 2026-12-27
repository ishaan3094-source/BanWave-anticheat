# BanWave: FPS Anti-Cheat Detection Lab

A top-down shooter with simulated cheats and a separate anti-cheat process that detects them. A learning project, built with AI assistance.

## Why



https://github.com/user-attachments/assets/4e96169e-83b2-4f7e-a87d-609152c961bd


I've played FPS games since I was a kid and now work in security. I wanted to explore how a cheater could be caught.

## Run it
Needs Python 3.

    python -m pip install pygame-ce
    python anticheat.py     # terminal 1
    python game.py          # terminal 2

WASD to move, mouse to aim, left click to fire, 1-5 to toggle cheats, R for a new match.

## How it works
`game.py` sends each frame to `anticheat.py` over local TCP. The anti-cheat is never told which cheats are on.

| Cheat | Detection | Events | Points |
|---|---|---|---|
| Aimbot | Turn over 12 degrees in one frame, dead centre | 3 | 2 |
| Triggerbot | Fired within 20 ms of being on target, not while the button was already held | 5 | 3 |
| Speed hack | Over 184 px/s across 0.5 s | 3 | 3 |
| Rapid fire | Shots under 198 ms apart | 3 | 3 |
| Wallhack | Followed a hidden enemy for 0.35 s | 6 | 3 |

A score of 3 bans the player.

## Limitations
- The server trusts positions sent by the game.
- Both processes run on the player's machine.
- Thresholds are starting guesses, not tuned on real data.
- Smooth aim or random delays could evade the behaviour rules.

Cheats work only inside this game. Do not use cheats in online games.
