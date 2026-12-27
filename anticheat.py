"""Anti-cheat server. Run this first. It times events with its own clock."""
import json, math, socket, time
from common import *

# name: (description, events needed, points)
RULES = {"snap": ("Aim snap", 3, 2), "trigger": ("Instant fire", 5, 3),
         "speed": ("Speed hack", 3, 3), "rate": ("Rapid fire", 3, 3),
         "wall": ("Wallhack", 6, 3)}
BAN_AT = 3

class Detector:
    def __init__(self):
        self.hits = {k: 0 for k in RULES}
        self.banned = False
        self.view = self.window = None
        self.last_shot = -math.inf
        self.on_since = {}          # enemy id -> when the crosshair reached it
        self.hidden = 0.0
        self.last = None

    def flag(self, rule, info):
        if self.banned:
            return
        self.hits[rule] += 1
        print(f"[{rule}] {info}  ({self.hits[rule]}/{RULES[rule][1]})")
        score = sum(p for k, (_, need, p) in RULES.items() if self.hits[k] >= need)
        if score >= BAN_AT:
            self.banned = True
            print("*** BAN issued ***")

    def check(self, msg, now):
        me, aim, mouse = msg["me"], msg["aim"], msg["mouse"]
        dt = min(now - self.last, 0.05) if self.last else 0
        self.last = now

        # Speed: distance covered over half a second
        if self.window is None:
            self.window = [now, me, 0.0]
        else:
            start, prev, dist = self.window
            dist += math.dist(prev, me)
            self.window = [start, me, dist]
            if now - start >= 0.5:
                if dist / (now - start) > SPEED * 1.15:
                    self.flag("speed", f"{dist / (now - start):.0f} px/s")
                self.window = [now, me, 0.0]

        # Track when each visible enemy came under the crosshair
        hidden_aim = False
        for fid, x, y in msg["foes"]:
            visible = sees(me, (x, y))
            if visible and miss(me, (x, y), aim) < R:
                self.on_since.setdefault(fid, now)
            else:
                self.on_since.pop(fid, None)
            if not visible and math.dist(mouse, (x, y)) < R + 4:
                hidden_aim = True

        # Wallhack: continuous tracking only
        self.hidden = self.hidden + dt if hidden_aim else 0.0
        if self.hidden > 0.35:
            self.flag("wall", "tracked a hidden enemy")
            self.hidden = 0.0

        if msg["shot"]:
            if now - self.last_shot < COOLDOWN * 0.9:
                self.flag("rate", f"{(now - self.last_shot) * 1000:.0f} ms between shots")
            self.last_shot = now
            for fid, x, y in msg["foes"]:
                if fid in self.on_since:
                    moved = math.degrees(turn(aim, self.view if self.view is not None else aim))
                    if moved > 12 and miss(me, (x, y), aim) < 2:
                        self.flag("snap", f"{moved:.0f} degrees in one frame")
                    if now - self.on_since[fid] < 0.02 and not msg["held"]:
                        self.flag("trigger", "fired within 20 ms")
                    break
        self.view = aim

def main():
    with socket.create_server((HOST, PORT)) as server:
        print(f"Anti-cheat listening on {HOST}:{PORT}. Ctrl+C to stop.")
        while True:
            conn, _ = server.accept()
            det = Detector()
            print("--- new match ---")
            try:
                with conn, conn.makefile("r") as lines:
                    for line in lines:
                        det.check(json.loads(line), time.monotonic())
                        if det.banned:
                            conn.sendall(b"BAN\n")
            except OSError:
                pass

if __name__ == "__main__":
    main()
