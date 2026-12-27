"""Settings and geometry shared by the game and the anti-cheat."""
import math

HOST, PORT = "127.0.0.1", 5055
SPEED, COOLDOWN, R = 160, 0.22, 14
WALLS = [(180, 90, 40, 190), (380, 230, 180, 40), (610, 80, 40, 170), (250, 390, 170, 40)]

def in_wall(x, y, pad=0):
    return any(wx - pad < x < wx + w + pad and wy - pad < y < wy + h + pad
               for wx, wy, w, h in WALLS)

def sees(a, b):
    """True if no wall blocks the line from a to b."""
    return not any(in_wall(a[0] + (b[0] - a[0]) * i / 40, a[1] + (b[1] - a[1]) * i / 40)
                   for i in range(1, 40))

def angle(a, b):
    return math.atan2(b[1] - a[1], b[0] - a[0])

def turn(a, b):
    return abs(math.atan2(math.sin(a - b), math.cos(a - b)))

def miss(me, foe, aim):
    """How far the shot line passes from the enemy."""
    dx, dy = foe[0] - me[0], foe[1] - me[1]
    if dx * math.cos(aim) + dy * math.sin(aim) < 0:
        return math.inf
    return abs(dx * math.sin(aim) - dy * math.cos(aim))
