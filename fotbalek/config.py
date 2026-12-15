import pygame

pygame.init()

info = pygame.display.Info()
WIDTH = max(800, info.current_w)
HEIGHT = max(600, info.current_h)
FPS = 60

SCALE = min(WIDTH / 1280.0, HEIGHT / 720.0)

FONT_TITLE = pygame.font.SysFont("arial", max(20, int(46 * SCALE)), bold=True)
FONT_LARGE = pygame.font.SysFont("arial", max(18, int(34 * SCALE)), bold=True)
FONT_MEDIUM = pygame.font.SysFont("arial", max(15, int(24 * SCALE)), bold=True)
FONT_SMALL = pygame.font.SysFont("arial", max(13, int(18 * SCALE)), bold=True)
FONT_BADGE = pygame.font.SysFont("arial", max(11, int(15 * SCALE)), bold=True)

CLUBS = [
    {"name": "Real Madrid", "short": "RMA", "c1": (245, 245, 245), "c2": (218, 175, 45), "text": (25, 35, 85), "bg": (28, 36, 68)},
    {"name": "Bayern", "short": "FCB", "c1": (210, 20, 35), "c2": (245, 245, 245), "text": (255, 255, 255), "bg": (95, 18, 28)},
    {"name": "Dortmund", "short": "BVB", "c1": (250, 215, 15), "c2": (20, 20, 20), "text": (20, 20, 20), "bg": (55, 50, 15)},
    {"name": "Barcelona", "short": "BAR", "c1": (165, 20, 60), "c2": (15, 55, 135), "text": (250, 215, 40), "bg": (45, 20, 65)},
    {"name": "Man City", "short": "MCI", "c1": (108, 171, 221), "c2": (255, 255, 255), "text": (20, 35, 65), "bg": (32, 62, 92)},
    {"name": "Man United", "short": "MUN", "c1": (205, 20, 25), "c2": (20, 20, 20), "text": (250, 215, 40), "bg": (85, 18, 22)},
    {"name": "Arsenal", "short": "ARS", "c1": (220, 20, 30), "c2": (245, 245, 245), "text": (255, 255, 255), "bg": (92, 22, 28)},
    {"name": "Liverpool", "short": "LIV", "c1": (185, 15, 30), "c2": (240, 195, 55), "text": (255, 255, 255), "bg": (80, 15, 24)},
    {"name": "Baník Ostrava", "short": "FCB", "c1": (15, 75, 175), "c2": (245, 245, 245), "text": (255, 255, 255), "bg": (18, 48, 105)},
    {"name": "PSG", "short": "PSG", "c1": (18, 35, 75), "c2": (210, 25, 40), "text": (255, 255, 255), "bg": (20, 30, 62)},
    {"name": "Inter Milán", "short": "INT", "c1": (15, 70, 165), "c2": (18, 18, 22), "text": (255, 255, 255), "bg": (18, 38, 78)},
    {"name": "AC Milán", "short": "ACM", "c1": (200, 20, 30), "c2": (18, 18, 20), "text": (255, 255, 255), "bg": (72, 18, 22)},
]

PITCH_X = int(WIDTH * 0.12)
PITCH_Y = int(HEIGHT * 0.145)
PITCH_W = WIDTH - 2 * PITCH_X
PITCH_H = HEIGHT - int(HEIGHT * 0.21)
PITCH_RIGHT = PITCH_X + PITCH_W
PITCH_BOTTOM = PITCH_Y + PITCH_H
PITCH_CX = PITCH_X + PITCH_W // 2
PITCH_CY = PITCH_Y + PITCH_H // 2

GOAL_W = max(24, int(58 * SCALE))
GOAL_H = max(80, int(185 * SCALE))
GOAL_TOP = PITCH_CY - GOAL_H // 2
GOAL_BOTTOM = PITCH_CY + GOAL_H // 2
CORNER_CUT = max(16, int(38 * SCALE))
POST_RADIUS = max(6, int(8 * SCALE))

PLAYER_RADIUS = max(12, int(24 * SCALE))
BALL_RADIUS = max(8, int(14 * SCALE))

PLAYER_ACCEL = 0.46 * SCALE
PLAYER_FRICTION = 0.895
PLAYER_MAX_SPEED = 4.35 * SCALE

BALL_FRICTION = 0.984
BALL_MAX_SPEED = 13.5 * SCALE

KICK_RANGE = PLAYER_RADIUS + BALL_RADIUS + max(8, int(18 * SCALE))
NORMAL_SHOT_SPEED = 7.4 * SCALE
POWER_SHOT_SPEED = 11.8 * SCALE
POWERSHOT_CHARGE_TIME = 1.6

WIN_GOALS = 3
MATCH_DURATION_SECONDS = 180.0
REPLAY_BUFFER_FRAMES = 150
REPLAY_SPEED = 0.5