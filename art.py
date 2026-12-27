"""Drawing only. Nothing here affects gameplay or detection."""
import math, random
import pygame
from common import R, WALLS

sparks = []

def burst(x, y):
    for _ in range(18):
        a, s = random.uniform(0, math.tau), random.uniform(60, 220)
        sparks.append([x, y, math.cos(a) * s, math.sin(a) * s, 0.4])

def floor(screen):
    screen.fill((18, 24, 36))
    for x in range(0, 801, 40):
        pygame.draw.line(screen, (30, 40, 58), (x, 0), (x, 500))
    for y in range(0, 501, 40):
        pygame.draw.line(screen, (30, 40, 58), (0, y), (800, y))
    for x, y, w, h in WALLS:
        pygame.draw.rect(screen, (8, 11, 18), (x + 6, y + 8, w, h), border_radius=6)
        pygame.draw.rect(screen, (70, 86, 115), (x, y, w, h), border_radius=6)
        pygame.draw.rect(screen, (125, 148, 185), (x, y, w, h), 2, border_radius=6)

def soldier(screen, pos, facing, body):
    x, y = pos
    c, s = math.cos(facing), math.sin(facing)
    at = lambda f, side: (x + c * f - s * side, y + s * f + c * side)
    pygame.draw.circle(screen, (8, 11, 18), (x + 4, y + 6), R)
    for side in (-10, 10):                                   # shoulders
        pygame.draw.circle(screen, [v * 0.6 for v in body], at(-2, side), 7)
    pygame.draw.line(screen, (20, 22, 28), at(4, 6), at(24, 6), 6)   # weapon
    pygame.draw.circle(screen, body, pos, R - 2)
    pygame.draw.circle(screen, [v * 0.75 for v in body], at(-2, 0), 8)  # helmet
    pygame.draw.line(screen, (230, 250, 255), at(5, -5), at(5, 5), 3)   # visor

def tracer(screen, start, aim):
    c, s = math.cos(aim), math.sin(aim)
    muzzle = (start[0] + c * 26 - s * 6, start[1] + s * 26 + c * 6)
    end = (start[0] + c * 900, start[1] + s * 900)
    pygame.draw.line(screen, (255, 190, 70), muzzle, end, 3)
    pygame.draw.line(screen, (255, 255, 220), muzzle, end, 1)
    pygame.draw.circle(screen, (255, 230, 120), muzzle, 7)

def effects(screen, dt):
    for p in sparks:
        p[0] += p[2] * dt
        p[1] += p[3] * dt
        p[4] -= dt
        if p[4] > 0:
            pygame.draw.circle(screen, (255, 140, 90), (p[0], p[1]), max(1, p[4] * 10))
    sparks[:] = [p for p in sparks if p[4] > 0]

def crosshair(screen, pos):
    x, y = pos
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        pygame.draw.line(screen, (90, 255, 190), (x + dx * 4, y + dy * 4),
                         (x + dx * 11, y + dy * 11), 2)

def hud(screen, font, kills, cheats, on, banned):
    pygame.draw.rect(screen, (8, 11, 18), (8, 8, 110, 28), border_radius=6)
    screen.blit(font.render(f"Kills  {kills}", True, "white"), (18, 14))
    x = 8
    for i, (name, active) in enumerate(zip(cheats, on)):
        label = font.render(f"{i + 1} {name}", True, "white")
        w = label.get_width() + 16
        pygame.draw.rect(screen, (194, 37, 92) if active else (40, 50, 70),
                         (x, 468, w, 24), border_radius=6)
        screen.blit(label, (x + 8, 472))
        x += w + 6
    if banned:
        big = pygame.font.Font(None, 64).render("BANNED", True, (255, 90, 130))
        box = big.get_rect(center=(400, 250))
        pygame.draw.rect(screen, (8, 11, 18), box.inflate(50, 40), border_radius=10)
        screen.blit(big, box)
        small = font.render("Press R for a new match", True, "white")
        screen.blit(small, small.get_rect(center=(400, 295)))
