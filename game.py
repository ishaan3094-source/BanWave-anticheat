"""The game. WASD move, mouse aim, hold click to fire, 1-5 cheats, R new match."""
import json, math, random, select, socket, sys
import pygame
import art
from common import *

CHEATS = ["Aimbot", "Triggerbot", "Speed", "Rapid fire", "Wallhack"]
next_id = 0

def new_foe(me):
    global next_id
    while True:
        x, y = random.uniform(30, 770), random.uniform(30, 470)
        if not in_wall(x, y, R) and math.dist(me, (x, y)) > 200:
            next_id += 1
            return {"id": next_id, "x": x, "y": y,
                    "vx": random.uniform(-70, 70), "vy": random.uniform(-70, 70)}

def connect():
    try:
        return socket.create_connection((HOST, PORT))
    except OSError:
        sys.exit("Start anticheat.py first.")

def main():
    pygame.init()
    screen = pygame.display.set_mode((800, 500), pygame.SCALED | pygame.RESIZABLE)
    pygame.display.set_caption("Cheat catcher")
    font, clock = pygame.font.Font(None, 24), pygame.time.Clock()
    sock, down = None, False
    while True:
        dt = min(clock.tick(60) / 1000, 0.05)
        restart = sock is None
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return
            if e.type == pygame.KEYDOWN:
                if pygame.K_1 <= e.key <= pygame.K_5:
                    on[e.key - pygame.K_1] = not on[e.key - pygame.K_1]
                restart = restart or e.key == pygame.K_r
        if restart:
            if sock:
                sock.close()
            sock, on, me = connect(), [False] * 5, [400, 450]
            foes = [new_foe(me) for _ in range(4)]
            banned, cooldown, kills = False, 0.0, 0

        pygame.mouse.set_visible(False)
        mouse = pygame.mouse.get_pos()
        aim, shot = angle(me, mouse), False
        was_down, down = down, pygame.mouse.get_pressed()[0]
        if not banned:
            keys = pygame.key.get_pressed()
            dx = keys[pygame.K_d] - keys[pygame.K_a]
            dy = keys[pygame.K_s] - keys[pygame.K_w]
            step = SPEED * (1.8 if on[2] else 1) * dt / (math.hypot(dx, dy) or 1)
            if 10 < me[0] + dx * step < 790 and not in_wall(me[0] + dx * step, me[1], 10):
                me[0] += dx * step
            if 10 < me[1] + dy * step < 490 and not in_wall(me[0], me[1] + dy * step, 10):
                me[1] += dy * step
            for f in foes:
                for axis, v, limit in (("x", "vx", 800), ("y", "vy", 500)):
                    old = f[axis]
                    f[axis] += f[v] * dt
                    if not R < f[axis] < limit - R or in_wall(f["x"], f["y"], R):
                        f[axis], f[v] = old, -f[v]

            aim = angle(me, mouse)
            visible = [f for f in foes if sees(me, (f["x"], f["y"]))]
            cooldown -= dt
            auto = on[1] and any(miss(me, (f["x"], f["y"]), aim) < R for f in visible)
            if (pygame.mouse.get_pressed()[0] or auto) and cooldown <= 0:
                shot, cooldown = True, 0.07 if on[3] else COOLDOWN
                if on[0] and visible:       # aimbot redirects the shot
                    best = min(visible, key=lambda f: turn(angle(me, (f["x"], f["y"])), aim))
                    aim = angle(me, (best["x"], best["y"]))

        # Report this frame to the anti-cheat, including shot targets
        msg = {"me": me, "aim": aim, "mouse": mouse, "shot": shot,
               "held": down and was_down,   # button was already down
               "foes": [[f["id"], f["x"], f["y"]] for f in foes]}
        try:
            sock.sendall((json.dumps(msg) + "\n").encode())
            if select.select([sock], [], [], 0)[0]:
                banned = b"BAN" in sock.recv(4096) or banned
        except OSError:
            sys.exit("Lost connection to the anti-cheat.")

        if shot:
            struck = [f for f in foes if sees(me, (f["x"], f["y"]))
                      and miss(me, (f["x"], f["y"]), aim) < R]
            if struck:
                target = min(struck, key=lambda f: math.dist(me, (f["x"], f["y"])))
                art.burst(target["x"], target["y"])
                foes[foes.index(target)] = new_foe(me)
                kills += 1

        art.floor(screen)
        for f in foes:
            pos = (f["x"], f["y"])
            if sees(me, pos):
                art.soldier(screen, pos, angle(pos, me), (235, 80, 90))
            elif on[4]:
                pygame.draw.rect(screen, (255, 212, 59), (f["x"] - R, f["y"] - R, 2 * R, 2 * R), 2)
        art.soldier(screen, me, aim, (60, 160, 245))
        if shot:
            art.tracer(screen, me, aim)
        art.effects(screen, dt)
        art.crosshair(screen, mouse)
        art.hud(screen, font, kills, CHEATS, on, banned)
        pygame.display.flip()

if __name__ == "__main__":
    main()
