import math
import pygame
from config import (
    BALL_FRICTION,
    BALL_MAX_SPEED,
    BALL_RADIUS,
    CORNER_CUT,
    FONT_BADGE,
    GOAL_BOTTOM,
    GOAL_TOP,
    GOAL_W,
    KICK_RANGE,
    NORMAL_SHOT_SPEED,
    PITCH_BOTTOM,
    PITCH_CX,
    PITCH_CY,
    PITCH_RIGHT,
    PITCH_X,
    PITCH_Y,
    PLAYER_ACCEL,
    PLAYER_FRICTION,
    PLAYER_MAX_SPEED,
    PLAYER_RADIUS,
    POST_RADIUS,
    POWERSHOT_CHARGE_TIME,
    POWER_SHOT_SPEED,
    SCALE,
)
from physics import resolve_circle_segment
from sound import SFX


def create_diagonal_segments():
    return [
        ((PITCH_X, PITCH_Y + CORNER_CUT), (PITCH_X + CORNER_CUT, PITCH_Y)),
        ((PITCH_RIGHT - CORNER_CUT, PITCH_Y), (PITCH_RIGHT, PITCH_Y + CORNER_CUT)),
        ((PITCH_RIGHT, PITCH_BOTTOM - CORNER_CUT), (PITCH_RIGHT - CORNER_CUT, PITCH_BOTTOM)),
        ((PITCH_X + CORNER_CUT, PITCH_BOTTOM), (PITCH_X, PITCH_BOTTOM - CORNER_CUT)),
    ]


CORNER_SEGMENTS = create_diagonal_segments()


def draw_player_visual(surf, x, y, radius, club, aim_dir, charge_timer, powershot_ready, kick_flash):
    ix, iy = int(x), int(y)

    if charge_timer > 0.08:
        ratio = min(1.0, charge_timer / POWERSHOT_CHARGE_TIME)
        ring_r = radius + max(4, int(6 * SCALE))
        if powershot_ready:
            pulse = int(3 * SCALE * math.sin(pygame.time.get_ticks() * 0.02))
            pygame.draw.circle(surf, (255, 215, 0), (ix, iy), max(4, ring_r + pulse), max(2, int(4 * SCALE)))
            pygame.draw.circle(surf, (255, 110, 20), (ix, iy), max(4, ring_r + int(4 * SCALE) + pulse), 2)
        else:
            rect = pygame.Rect(ix - ring_r, iy - ring_r, ring_r * 2, ring_r * 2)
            pygame.draw.arc(surf, (255, 230, 90), rect, -math.pi / 2, -math.pi / 2 + 2 * math.pi * ratio, 3)

    if kick_flash > 0:
        pygame.draw.circle(surf, (255, 255, 255), (ix, iy), radius + max(3, int(5 * SCALE)), 2)

    ball_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(ball_surf, club["c1"], (radius, radius), radius)

    stripe_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    pygame.draw.polygon(
        stripe_surf,
        club["c2"],
        [(0, radius * 2), (radius * 2, 0), (radius * 2, radius * 2)],
    )
    mask = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(mask, (255, 255, 255, 255), (radius, radius), radius)
    stripe_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    ball_surf.blit(stripe_surf, (0, 0))

    pygame.draw.circle(ball_surf, (15, 15, 15), (radius, radius), radius, max(2, int(3 * SCALE)))
    surf.blit(ball_surf, (ix - radius, iy - radius))

    txt = FONT_BADGE.render(club["short"], True, club["text"])
    txt_shadow = FONT_BADGE.render(club["short"], True, (0, 0, 0))
    surf.blit(txt_shadow, txt_shadow.get_rect(center=(ix + 1, iy + 1)))
    surf.blit(txt, txt.get_rect(center=(ix, iy)))

    ax = ix + int(aim_dir[0] * (radius + max(5, int(8 * SCALE))))
    ay = iy + int(aim_dir[1] * (radius + max(5, int(8 * SCALE))))
    pygame.draw.circle(surf, (255, 255, 255), (ax, ay), max(2, int(3 * SCALE)))


def draw_ball_visual(surf, x, y, radius, trail, power_trail):
    total = max(1, len(trail))
    for idx, pt in enumerate(trail):
        tx, ty, is_power = pt[0], pt[1], pt[2]
        ratio = (idx + 1) / total
        r = max(2, int(radius * 0.65 * ratio))
        color = (255, 175, 40) if is_power else (215, 235, 255)
        pygame.draw.circle(surf, color, (int(tx), int(ty)), r)

    ix, iy = int(x), int(y)
    if power_trail > 0:
        pygame.draw.circle(surf, (255, 140, 20), (ix, iy), radius + max(3, int(4 * SCALE)))

    pygame.draw.circle(surf, (250, 250, 250), (ix, iy), radius)
    pygame.draw.circle(surf, (20, 20, 20), (ix, iy), radius, 2)


class Player:
    def __init__(self, x, y, controls, club):
        self.start_x = x
        self.start_y = y
        self.x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.radius = PLAYER_RADIUS
        self.controls = controls
        self.club = club
        self.aim_dir = (1.0, 0.0) if x < PITCH_CX else (-1.0, 0.0)
        self.charge_timer = 0.0
        self.powershot_ready = False
        self.kick_flash = 0.0

    def reset(self):
        self.x = float(self.start_x)
        self.y = float(self.start_y)
        self.vx = 0.0
        self.vy = 0.0
        self.aim_dir = (1.0, 0.0) if self.start_x < PITCH_CX else (-1.0, 0.0)
        self.charge_timer = 0.0
        self.powershot_ready = False
        self.kick_flash = 0.0

    def update(self, keys, ball, dt):
        ix, iy = 0.0, 0.0
        if keys[self.controls["up"]]:
            iy -= 1.0
        if keys[self.controls["down"]]:
            iy += 1.0
        if keys[self.controls["left"]]:
            ix -= 1.0
        if keys[self.controls["right"]]:
            ix += 1.0

        mag = math.hypot(ix, iy)
        if mag > 0:
            ix /= mag
            iy /= mag
            self.aim_dir = (ix, iy)

        self.vx += ix * PLAYER_ACCEL
        self.vy += iy * PLAYER_ACCEL

        speed = math.hypot(self.vx, self.vy)
        if speed > PLAYER_MAX_SPEED:
            self.vx = (self.vx / speed) * PLAYER_MAX_SPEED
            self.vy = (self.vy / speed) * PLAYER_MAX_SPEED

        self.x += self.vx
        self.y += self.vy
        self.vx *= PLAYER_FRICTION
        self.vy *= PLAYER_FRICTION

        if abs(self.vx) < 0.015:
            self.vx = 0.0
        if abs(self.vy) < 0.015:
            self.vy = 0.0

        margin_goal = max(10, int(18 * SCALE))
        if self.x - self.radius < PITCH_X - margin_goal:
            self.x = PITCH_X - margin_goal + self.radius
            self.vx = max(0.0, self.vx)
        if self.x + self.radius > PITCH_RIGHT + margin_goal:
            self.x = PITCH_RIGHT + margin_goal - self.radius
            self.vx = min(0.0, self.vx)
        if self.y - self.radius < PITCH_Y:
            self.y = PITCH_Y + self.radius
            self.vy = max(0.0, self.vy)
        if self.y + self.radius > PITCH_BOTTOM:
            self.y = PITCH_BOTTOM - self.radius
            self.vy = min(0.0, self.vy)

        for seg in CORNER_SEGMENTS:
            self.x, self.y, self.vx, self.vy = resolve_circle_segment(
                self.x, self.y, self.vx, self.vy, self.radius, seg[0], seg[1], bounce=0.35
            )

        dist_to_ball = math.hypot(ball.x - self.x, ball.y - self.y)
        if dist_to_ball <= KICK_RANGE + max(6, int(12 * SCALE)):
            self.charge_timer = min(POWERSHOT_CHARGE_TIME, self.charge_timer + dt)
            if self.charge_timer >= POWERSHOT_CHARGE_TIME:
                self.powershot_ready = True
        else:
            self.charge_timer = max(0.0, self.charge_timer - dt * 1.4)
            if self.charge_timer < POWERSHOT_CHARGE_TIME:
                self.powershot_ready = False

        if self.kick_flash > 0:
            self.kick_flash = max(0.0, self.kick_flash - dt)

    def try_shoot(self, ball):
        dist = math.hypot(ball.x - self.x, ball.y - self.y)
        if dist <= KICK_RANGE:
            dx, dy = self.aim_dir
            norm = math.hypot(dx, dy)
            if norm == 0:
                dx, dy = 1.0, 0.0
            else:
                dx /= norm
                dy /= norm

            if self.powershot_ready:
                power = POWER_SHOT_SPEED
                ball.power_trail = 0.65
                SFX.play("powershot")
            else:
                power = NORMAL_SHOT_SPEED
                ball.power_trail = 0.0
                SFX.play("kick")

            ball.vx = dx * power + self.vx * 0.2
            ball.vy = dy * power + self.vy * 0.2

            if dist < self.radius + ball.radius + 2:
                ball.x = self.x + dx * (self.radius + ball.radius + 2)
                ball.y = self.y + dy * (self.radius + ball.radius + 2)

            self.charge_timer = 0.0
            self.powershot_ready = False
            self.kick_flash = 0.16

    def draw(self, surf):
        draw_player_visual(
            surf,
            self.x,
            self.y,
            self.radius,
            self.club,
            self.aim_dir,
            self.charge_timer,
            self.powershot_ready,
            self.kick_flash,
        )


class Ball:
    def __init__(self):
        self.x = float(PITCH_CX)
        self.y = float(PITCH_CY)
        self.vx = 0.0
        self.vy = 0.0
        self.radius = BALL_RADIUS
        self.trail = []
        self.power_trail = 0.0

    def reset(self):
        self.x = float(PITCH_CX)
        self.y = float(PITCH_CY)
        self.vx = 0.0
        self.vy = 0.0
        self.trail.clear()
        self.power_trail = 0.0

    def update(self, posts, dt):
        if self.power_trail > 0:
            self.power_trail = max(0.0, self.power_trail - dt)

        speed = math.hypot(self.vx, self.vy)
        if speed > BALL_MAX_SPEED:
            self.vx = (self.vx / speed) * BALL_MAX_SPEED
            self.vy = (self.vy / speed) * BALL_MAX_SPEED

        self.x += self.vx
        self.y += self.vy
        self.vx *= BALL_FRICTION
        self.vy *= BALL_FRICTION

        if abs(self.vx) < 0.012:
            self.vx = 0.0
        if abs(self.vy) < 0.012:
            self.vy = 0.0

        if math.hypot(self.vx, self.vy) > 0.9 * SCALE:
            self.trail.append((self.x, self.y, self.power_trail > 0))
            if len(self.trail) > 16:
                self.trail.pop(0)
        elif self.trail:
            self.trail.pop(0)

        if self.y - self.radius < PITCH_Y:
            self.y = PITCH_Y + self.radius
            self.vy = abs(self.vy) * 0.85
        elif self.y + self.radius > PITCH_BOTTOM:
            self.y = PITCH_BOTTOM - self.radius
            self.vy = -abs(self.vy) * 0.85

        for seg in CORNER_SEGMENTS:
            self.x, self.y, self.vx, self.vy = resolve_circle_segment(
                self.x, self.y, self.vx, self.vy, self.radius, seg[0], seg[1], bounce=0.85
            )

        in_goal_y = (GOAL_TOP + self.radius * 0.3) < self.y < (GOAL_BOTTOM - self.radius * 0.3)
        if not in_goal_y:
            if self.x - self.radius < PITCH_X:
                self.x = PITCH_X + self.radius
                self.vx = abs(self.vx) * 0.85
            elif self.x + self.radius > PITCH_RIGHT:
                self.x = PITCH_RIGHT - self.radius
                self.vx = -abs(self.vx) * 0.85
        else:
            if self.x < PITCH_X:
                if self.y - self.radius < GOAL_TOP:
                    self.y = GOAL_TOP + self.radius
                    self.vy = abs(self.vy) * 0.55
                elif self.y + self.radius > GOAL_BOTTOM:
                    self.y = GOAL_BOTTOM - self.radius
                    self.vy = -abs(self.vy) * 0.55
                if self.x - self.radius < PITCH_X - GOAL_W:
                    self.x = PITCH_X - GOAL_W + self.radius
                    self.vx = abs(self.vx) * 0.35

            if self.x > PITCH_RIGHT:
                if self.y - self.radius < GOAL_TOP:
                    self.y = GOAL_TOP + self.radius
                    self.vy = abs(self.vy) * 0.55
                elif self.y + self.radius > GOAL_BOTTOM:
                    self.y = GOAL_BOTTOM - self.radius
                    self.vy = -abs(self.vy) * 0.55
                if self.x + self.radius > PITCH_RIGHT + GOAL_W:
                    self.x = PITCH_RIGHT + GOAL_W - self.radius
                    self.vx = -abs(self.vx) * 0.35

        for px, py in posts:
            dx = self.x - px
            dy = self.y - py
            dist = math.hypot(dx, dy)
            min_d = self.radius + POST_RADIUS
            if 0 < dist < min_d:
                nx = dx / dist
                ny = dy / dist
                self.x = px + nx * min_d
                self.y = py + ny * min_d
                vn = self.vx * nx + self.vy * ny
                if vn < 0:
                    self.vx -= 1.8 * vn * nx
                    self.vy -= 1.8 * vn * ny
                    SFX.play("post")

        if self.x + self.radius < PITCH_X and GOAL_TOP < self.y < GOAL_BOTTOM:
            return 2
        if self.x - self.radius > PITCH_RIGHT and GOAL_TOP < self.y < GOAL_BOTTOM:
            return 1
        return 0

    def draw(self, surf):
        draw_ball_visual(surf, self.x, self.y, self.radius, self.trail, self.power_trail)


def capture_frame_snapshot(player1, player2, ball):
    return {
        "p1": (
            player1.x,
            player1.y,
            player1.aim_dir,
            player1.charge_timer,
            player1.powershot_ready,
            player1.kick_flash,
        ),
        "p2": (
            player2.x,
            player2.y,
            player2.aim_dir,
            player2.charge_timer,
            player2.powershot_ready,
            player2.kick_flash,
        ),
        "ball": (ball.x, ball.y, list(ball.trail), ball.power_trail),
    }


def draw_replay_snapshot(surf, snap, club1, club2):
    p1x, p1y, p1_aim, p1_ch, p1_ps, p1_kf = snap["p1"]
    p2x, p2y, p2_aim, p2_ch, p2_ps, p2_kf = snap["p2"]
    bx, by, b_trail, b_pt = snap["ball"]

    draw_ball_visual(surf, bx, by, BALL_RADIUS, b_trail, b_pt)
    draw_player_visual(surf, p1x, p1y, PLAYER_RADIUS, club1, p1_aim, p1_ch, p1_ps, p1_kf)
    draw_player_visual(surf, p2x, p2y, PLAYER_RADIUS, club2, p2_aim, p2_ch, p2_ps, p2_kf)