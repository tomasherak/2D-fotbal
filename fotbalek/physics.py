import math
import random
import pygame
from config import SCALE


class Confetti:
    """Jednoduché částice konfet pro gólovou oslavu."""

    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2.5, 9.5) * SCALE
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - 2.0 * SCALE
        self.size = random.randint(max(4, int(5 * SCALE)), max(7, int(10 * SCALE)))
        self.color = color
        self.life = random.uniform(0.9, 1.6)

    def update(self, dt):
        self.life -= dt
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.96
        self.vy = self.vy * 0.96 + 0.14 * SCALE

    def draw(self, surf):
        if self.life <= 0:
            return
        rect = pygame.Rect(int(self.x - self.size / 2), int(self.y - self.size / 2), self.size, self.size)
        pygame.draw.rect(surf, self.color, rect, border_radius=2)


def resolve_circle_segment(obj_x, obj_y, obj_vx, obj_vy, radius, p1, p2, bounce=0.82):
    """Odraz kruhu (hráče nebo míče) od šikmé úsečky (zkosené rohy)."""
    x1, y1 = p1
    x2, y2 = p2
    sx = x2 - x1
    sy = y2 - y1
    seg_len_sq = sx * sx + sy * sy
    if seg_len_sq == 0:
        return obj_x, obj_y, obj_vx, obj_vy

    t = ((obj_x - x1) * sx + (obj_y - y1) * sy) / seg_len_sq
    t = max(0.0, min(1.0, t))
    closest_x = x1 + t * sx
    closest_y = y1 + t * sy

    dx = obj_x - closest_x
    dy = obj_y - closest_y
    dist = math.hypot(dx, dy)

    if dist < radius:
        if dist == 0:
            nx, ny = -sy / math.sqrt(seg_len_sq), sx / math.sqrt(seg_len_sq)
            dist = 0.001
        else:
            nx, ny = dx / dist, dy / dist

        overlap = radius - dist
        obj_x += nx * overlap
        obj_y += ny * overlap

        vn = obj_vx * nx + obj_vy * ny
        if vn < 0:
            obj_vx -= (1.0 + bounce) * vn * nx
            obj_vy -= (1.0 + bounce) * vn * ny

    return obj_x, obj_y, obj_vx, obj_vy


def resolve_player_player_collision(p1, p2):
    """Kolize dvou hráčů (kuliček)."""
    dx = p2.x - p1.x
    dy = p2.y - p1.y
    dist = math.hypot(dx, dy)
    min_dist = p1.radius + p2.radius

    if 0 < dist < min_dist:
        nx = dx / dist
        ny = dy / dist
        overlap = (min_dist - dist) * 0.5

        p1.x -= nx * overlap
        p1.y -= ny * overlap
        p2.x += nx * overlap
        p2.y += ny * overlap

        dvx = p2.vx - p1.vx
        dvy = p2.vy - p1.vy
        rel_vn = dvx * nx + dvy * ny

        if rel_vn < 0:
            impulse = rel_vn * 0.75
            p1.vx += impulse * nx
            p1.vy += impulse * ny
            p2.vx -= impulse * nx
            p2.vy -= impulse * ny


def resolve_player_ball_dribble(player, ball):
    """Kontakt a vedení míče hráčem."""
    dx = ball.x - player.x
    dy = ball.y - player.y
    dist = math.hypot(dx, dy)
    min_dist = player.radius + ball.radius

    if dist < min_dist:
        if dist == 0:
            nx, ny = player.aim_dir
        else:
            nx, ny = dx / dist, dy / dist

        overlap = min_dist - dist
        ball.x += nx * overlap
        ball.y += ny * overlap

        ball.vx = ball.vx * 0.65 + player.vx * 0.95 + nx * (0.9 * SCALE)
        ball.vy = ball.vy * 0.65 + player.vy * 0.95 + ny * (0.9 * SCALE)