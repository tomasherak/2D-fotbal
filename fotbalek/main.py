import random
import sys
import pygame
from config import (
    CLUBS,
    CORNER_CUT,
    FONT_LARGE,
    FONT_MEDIUM,
    FONT_SMALL,
    FONT_TITLE,
    FPS,
    GOAL_BOTTOM,
    GOAL_H,
    GOAL_TOP,
    GOAL_W,
    HEIGHT,
    MATCH_DURATION_SECONDS,
    PITCH_BOTTOM,
    PITCH_CX,
    PITCH_CY,
    PITCH_H,
    PITCH_RIGHT,
    PITCH_W,
    PITCH_X,
    PITCH_Y,
    POST_RADIUS,
    REPLAY_BUFFER_FRAMES,
    REPLAY_SPEED,
    SCALE,
    WIDTH,
    WIN_GOALS,
)
from entities import Ball, Player, capture_frame_snapshot, draw_replay_snapshot
from physics import Confetti, resolve_player_ball_dribble, resolve_player_player_collision
from sound import SFX


def draw_pitch_and_arena(surf, club1, club2, posts, celebration_club=None):
    surf.fill((18, 22, 28))

    stand_pad = max(14, int(26 * SCALE))
    pygame.draw.rect(
        surf,
        (28, 33, 42),
        (
            PITCH_X - GOAL_W - stand_pad,
            PITCH_Y - stand_pad,
            PITCH_W + 2 * GOAL_W + 2 * stand_pad,
            PITCH_H + 2 * stand_pad,
        ),
        border_radius=max(10, int(18 * SCALE)),
    )

    banner_h = max(6, int(10 * SCALE))
    pygame.draw.rect(surf, club1["c1"], (PITCH_X, PITCH_Y - stand_pad + 3, PITCH_W // 2, banner_h))
    pygame.draw.rect(surf, club2["c1"], (PITCH_CX, PITCH_Y - stand_pad + 3, PITCH_W // 2, banner_h))
    pygame.draw.rect(surf, club1["c2"], (PITCH_X, PITCH_BOTTOM + stand_pad - banner_h - 3, PITCH_W // 2, banner_h))
    pygame.draw.rect(surf, club2["c2"], (PITCH_CX, PITCH_BOTTOM + stand_pad - banner_h - 3, PITCH_W // 2, banner_h))

    if celebration_club is not None and (pygame.time.get_ticks() // 110) % 2 == 0:
        pygame.draw.rect(
            surf,
            celebration_club["c1"],
            (
                PITCH_X - GOAL_W - stand_pad,
                PITCH_Y - stand_pad,
                PITCH_W + 2 * GOAL_W + 2 * stand_pad,
                PITCH_H + 2 * stand_pad,
            ),
            max(3, int(5 * SCALE)),
            border_radius=max(10, int(18 * SCALE)),
        )

    pygame.draw.rect(surf, (30, 128, 52), (PITCH_X, PITCH_Y, PITCH_W, PITCH_H))
    stripe_count = 10
    stripe_w = PITCH_W / stripe_count
    for i in range(stripe_count):
        if i % 2 == 0:
            pygame.draw.rect(
                surf,
                (36, 144, 60),
                (int(PITCH_X + i * stripe_w), PITCH_Y, int(stripe_w) + 1, PITCH_H),
            )

    pygame.draw.rect(surf, (22, 65, 34), (PITCH_X - GOAL_W, GOAL_TOP, GOAL_W, GOAL_H))
    pygame.draw.rect(surf, (22, 65, 34), (PITCH_RIGHT, GOAL_TOP, GOAL_W, GOAL_H))

    net_step = max(8, int(12 * SCALE))
    for gx in range(PITCH_X - GOAL_W, PITCH_X, net_step):
        pygame.draw.line(surf, (130, 155, 135), (gx, GOAL_TOP), (gx, GOAL_BOTTOM), 1)
    for gx in range(PITCH_RIGHT, PITCH_RIGHT + GOAL_W, net_step):
        pygame.draw.line(surf, (130, 155, 135), (gx, GOAL_TOP), (gx, GOAL_BOTTOM), 1)
    for gy in range(GOAL_TOP, GOAL_BOTTOM, net_step):
        pygame.draw.line(surf, (130, 155, 135), (PITCH_X - GOAL_W, gy), (PITCH_X, gy), 1)
        pygame.draw.line(surf, (130, 155, 135), (PITCH_RIGHT, gy), (PITCH_RIGHT + GOAL_W, gy), 1)

    line_col = (240, 245, 240)
    lw = max(2, int(3 * SCALE))

    pygame.draw.line(surf, line_col, (PITCH_X + CORNER_CUT, PITCH_Y), (PITCH_RIGHT - CORNER_CUT, PITCH_Y), lw)
    pygame.draw.line(surf, line_col, (PITCH_X + CORNER_CUT, PITCH_BOTTOM), (PITCH_RIGHT - CORNER_CUT, PITCH_BOTTOM), lw)

    pygame.draw.line(surf, line_col, (PITCH_X, PITCH_Y + CORNER_CUT), (PITCH_X, GOAL_TOP), lw)
    pygame.draw.line(surf, line_col, (PITCH_X, GOAL_BOTTOM), (PITCH_X, PITCH_BOTTOM - CORNER_CUT), lw)
    pygame.draw.line(surf, line_col, (PITCH_RIGHT, PITCH_Y + CORNER_CUT), (PITCH_RIGHT, GOAL_TOP), lw)
    pygame.draw.line(surf, line_col, (PITCH_RIGHT, GOAL_BOTTOM), (PITCH_RIGHT, PITCH_BOTTOM - CORNER_CUT), lw)

    pygame.draw.line(surf, line_col, (PITCH_X, PITCH_Y + CORNER_CUT), (PITCH_X + CORNER_CUT, PITCH_Y), lw + 1)
    pygame.draw.line(surf, line_col, (PITCH_RIGHT - CORNER_CUT, PITCH_Y), (PITCH_RIGHT, PITCH_Y + CORNER_CUT), lw + 1)
    pygame.draw.line(surf, line_col, (PITCH_RIGHT, PITCH_BOTTOM - CORNER_CUT), (PITCH_RIGHT - CORNER_CUT, PITCH_BOTTOM), lw + 1)
    pygame.draw.line(surf, line_col, (PITCH_X + CORNER_CUT, PITCH_BOTTOM), (PITCH_X, PITCH_BOTTOM - CORNER_CUT), lw + 1)

    pygame.draw.line(surf, (190, 215, 195), (PITCH_X, GOAL_TOP), (PITCH_X, GOAL_BOTTOM), 2)
    pygame.draw.line(surf, (190, 215, 195), (PITCH_RIGHT, GOAL_TOP), (PITCH_RIGHT, GOAL_BOTTOM), 2)

    pygame.draw.line(surf, line_col, (PITCH_CX, PITCH_Y), (PITCH_CX, PITCH_BOTTOM), lw)
    pygame.draw.circle(surf, line_col, (PITCH_CX, PITCH_CY), max(30, int(72 * SCALE)), lw)
    pygame.draw.circle(surf, line_col, (PITCH_CX, PITCH_CY), max(3, int(5 * SCALE)))

    box_w = max(55, int(115 * SCALE))
    box_h = max(130, int(280 * SCALE))
    pygame.draw.rect(surf, line_col, (PITCH_X, PITCH_CY - box_h // 2, box_w, box_h), lw)
    pygame.draw.rect(surf, line_col, (PITCH_RIGHT - box_w, PITCH_CY - box_h // 2, box_w, box_h), lw)

    pygame.draw.rect(surf, (230, 230, 235), (PITCH_X - GOAL_W, GOAL_TOP, GOAL_W, GOAL_H), lw)
    pygame.draw.rect(surf, (230, 230, 235), (PITCH_RIGHT, GOAL_TOP, GOAL_W, GOAL_H), lw)

    for px, py in posts:
        pygame.draw.circle(surf, (250, 250, 250), (px, py), POST_RADIUS)
        pygame.draw.circle(surf, (25, 25, 25), (px, py), POST_RADIUS, 2)


def draw_hud(surf, club1, club2, score1, score2, match_time, golden_goal):
    board_w = min(WIDTH - 40, int(560 * SCALE))
    board_h = max(44, int(56 * SCALE))
    bx = WIDTH // 2 - board_w // 2
    by = max(8, int(12 * SCALE))

    pygame.draw.rect(surf, (15, 18, 24), (bx, by, board_w, board_h), border_radius=12)
    pygame.draw.rect(surf, (70, 80, 95), (bx, by, board_w, board_h), 2, border_radius=12)

    badge_w = int(board_w * 0.30)
    pygame.draw.rect(surf, club1["c1"], (bx + 6, by + 6, badge_w, board_h - 12), border_radius=8)
    pygame.draw.rect(surf, club2["c1"], (bx + board_w - badge_w - 6, by + 6, badge_w, board_h - 12), border_radius=8)

    t1 = FONT_MEDIUM.render(club1["short"], True, club1["text"])
    t2 = FONT_MEDIUM.render(club2["short"], True, club2["text"])
    surf.blit(t1, t1.get_rect(center=(bx + 6 + badge_w // 2, by + board_h // 2)))
    surf.blit(t2, t2.get_rect(center=(bx + board_w - badge_w // 2 - 6, by + board_h // 2)))

    score_txt = FONT_LARGE.render(f"{score1} : {score2}", True, (255, 255, 255))
    surf.blit(score_txt, score_txt.get_rect(center=(WIDTH // 2, by + int(board_h * 0.36))))

    if golden_goal:
        time_str = "ZLATÝ GÓL!"
        time_col = (255, 210, 50)
    else:
        mins = int(match_time) // 60
        secs = int(match_time) % 60
        time_str = f"{mins:02d}:{secs:02d}"
        time_col = (255, 95, 95) if match_time <= 15 else (185, 215, 245)

    time_txt = FONT_SMALL.render(time_str, True, time_col)
    surf.blit(time_txt, time_txt.get_rect(center=(WIDTH // 2, by + int(board_h * 0.78))))

    mute_label = "ZVUKY: VYPNUTO (M)" if SFX.muted else "ZVUKY: ZAPNUTO (M)"
    hint = FONT_SMALL.render(
        f"H1: WASD + MEZERNÍK | H2: ŠIPKY + ENTER | {mute_label} | ESC: Výběr týmů",
        True,
        (170, 180, 195),
    )
    surf.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - max(14, int(20 * SCALE)))))


def draw_goal_overlay(surf, scorer_club, confetti_list, is_replay):
    for c in confetti_list:
        c.draw(surf)

    banner_w = min(WIDTH - 80, int(520 * SCALE))
    banner_h = max(62, int(86 * SCALE))
    bx = WIDTH // 2 - banner_w // 2
    by = PITCH_Y + max(16, int(28 * SCALE))

    panel = pygame.Surface((banner_w, banner_h), pygame.SRCALPHA)
    panel.fill((12, 16, 22, 215))
    surf.blit(panel, (bx, by))
    pygame.draw.rect(surf, scorer_club["c1"], (bx, by, banner_w, banner_h), 3, border_radius=14)

    headline = "GÓÓÓL!" if not is_replay else "OPAKOVANÝ ZÁBĚR"
    sub = f"Skóruje {scorer_club['name']}! (MEZERNÍK = přeskočit)"

    t_main = FONT_LARGE.render(headline, True, (255, 225, 65))
    t_sub = FONT_SMALL.render(sub, True, (235, 240, 245))
    surf.blit(t_main, t_main.get_rect(center=(WIDTH // 2, by + int(banner_h * 0.36))))
    surf.blit(t_sub, t_sub.get_rect(center=(WIDTH // 2, by + int(banner_h * 0.74))))


def draw_game_over_overlay(surf, winner_text, score1, score2):
    dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    dim.fill((10, 14, 20, 185))
    surf.blit(dim, (0, 0))

    box_w = min(WIDTH - 60, int(620 * SCALE))
    box_h = max(210, int(270 * SCALE))
    bx = WIDTH // 2 - box_w // 2
    by = HEIGHT // 2 - box_h // 2

    pygame.draw.rect(surf, (22, 28, 38), (bx, by, box_w, box_h), border_radius=18)
    pygame.draw.rect(surf, (255, 210, 60), (bx, by, box_w, box_h), 3, border_radius=18)

    t_win = FONT_TITLE.render(winner_text, True, (255, 220, 60))
    t_sc = FONT_LARGE.render(f"Konečné skóre  {score1} : {score2}", True, (245, 245, 245))
    t_act = FONT_MEDIUM.render("R / ENTER = Odveta   |   ESC = Výběr týmů", True, (175, 210, 245))

    surf.blit(t_win, t_win.get_rect(center=(WIDTH // 2, by + int(box_h * 0.28))))
    surf.blit(t_sc, t_sc.get_rect(center=(WIDTH // 2, by + int(box_h * 0.54))))
    surf.blit(t_act, t_act.get_rect(center=(WIDTH // 2, by + int(box_h * 0.80))))


def draw_club_select(surf, idx1, idx2):
    surf.fill((16, 20, 28))

    title = FONT_TITLE.render("2D FOTBÁLEK 1v1 — VÝBĚR TÝMŮ", True, (255, 255, 255))
    surf.blit(title, title.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.11))))

    subtitle = FONT_SMALL.render(
        f"Hraje se na {WIN_GOALS} góly nebo {int(MATCH_DURATION_SECONDS // 60)} minuty (při remíze Zlatý gól)",
        True,
        (175, 195, 215),
    )
    surf.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.18))))

    card_w = min(int(WIDTH * 0.36), int(420 * SCALE))
    card_h = int(HEIGHT * 0.52)
    cy = int(HEIGHT * 0.25)

    players_ui = [
        ("HRÁČ 1 (VLEVO)", idx1, WIDTH // 2 - card_w - int(35 * SCALE), "A / D = změna týmu"),
        ("HRÁČ 2 (VPRAVO)", idx2, WIDTH // 2 + int(35 * SCALE), "ŠIPKY ◄ / ► = změna týmu"),
    ]

    for label, idx, cx, ctrl_hint in players_ui:
        club = CLUBS[idx]
        pygame.draw.rect(surf, club["bg"], (cx, cy, card_w, card_h), border_radius=18)
        pygame.draw.rect(surf, club["c1"], (cx, cy, card_w, card_h), 4, border_radius=18)

        lbl_surf = FONT_MEDIUM.render(label, True, (220, 230, 240))
        surf.blit(lbl_surf, lbl_surf.get_rect(center=(cx + card_w // 2, cy + int(card_h * 0.14))))

        r = max(34, int(56 * SCALE))
        px = cx + card_w // 2
        py = cy + int(card_h * 0.44)

        ball_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(ball_surf, club["c1"], (r, r), r)
        stripe = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.polygon(stripe, club["c2"], [(0, r * 2), (r * 2, 0), (r * 2, r * 2)])
        mask = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(mask, (255, 255, 255, 255), (r, r), r)
        stripe.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        ball_surf.blit(stripe, (0, 0))
        pygame.draw.circle(ball_surf, (15, 15, 15), (r, r), r, 3)
        surf.blit(ball_surf, (px - r, py - r))

        short_txt = FONT_LARGE.render(club["short"], True, club["text"])
        surf.blit(short_txt, short_txt.get_rect(center=(px, py)))

        name_txt = FONT_LARGE.render(f"◄  {club['name']}  ►", True, (255, 255, 255))
        surf.blit(name_txt, name_txt.get_rect(center=(cx + card_w // 2, cy + int(card_h * 0.74))))

        hint_txt = FONT_SMALL.render(ctrl_hint, True, (200, 215, 230))
        surf.blit(hint_txt, hint_txt.get_rect(center=(cx + card_w // 2, cy + int(card_h * 0.89))))

    start_txt = FONT_LARGE.render("STISKNI MEZERNÍK NEBO ENTER PRO START ZÁPASU", True, (255, 225, 70))
    surf.blit(start_txt, start_txt.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.86))))

    mute_txt = "ZVUKY: VYPNUTO (M)" if SFX.muted else "ZVUKY: ZAPNUTO (M)"
    tip_txt = FONT_SMALL.render(
        f"Tip: Drž se u míče pro nabití zlaté SUPER RÁNY!  |  F11 = okno  |  {mute_txt}",
        True,
        (165, 180, 200),
    )
    surf.blit(tip_txt, tip_txt.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.93))))


def main():
    pygame.display.set_caption("2D Fotbálek 1v1")
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
    clock = pygame.time.Clock()
    is_fullscreen = True

    state = "SELECT"
    idx1 = 8
    idx2 = 0

    posts = [
        (PITCH_X, GOAL_TOP),
        (PITCH_X, GOAL_BOTTOM),
        (PITCH_RIGHT, GOAL_TOP),
        (PITCH_RIGHT, GOAL_BOTTOM),
    ]

    p1_controls = {"up": pygame.K_w, "down": pygame.K_s, "left": pygame.K_a, "right": pygame.K_d}
    p2_controls = {"up": pygame.K_UP, "down": pygame.K_DOWN, "left": pygame.K_LEFT, "right": pygame.K_RIGHT}

    player1 = Player(PITCH_CX - int(220 * SCALE), PITCH_CY, p1_controls, CLUBS[idx1])
    player2 = Player(PITCH_CX + int(220 * SCALE), PITCH_CY, p2_controls, CLUBS[idx2])
    ball = Ball()

    score1 = 0
    score2 = 0
    match_time = MATCH_DURATION_SECONDS
    golden_goal = False

    last_scorer = 0
    winner_text = ""
    celebration_timer = 0.0
    confetti_list = []
    replay_buffer = []
    replay_index = 0.0

    def finish_goal_sequence():
        nonlocal state, winner_text
        SFX.stop_goal_song()
        if score1 >= WIN_GOALS or score2 >= WIN_GOALS or golden_goal:
            winner_club = player1.club["name"] if score1 > score2 else player2.club["name"]
            winner_text = f"VYHRÁL {winner_club.upper()}!"
            state = "GAME_OVER"
            SFX.play("game_over")
        else:
            player1.reset()
            player2.reset()
            ball.reset()
            replay_buffer.clear()
            confetti_list.clear()
            state = "PLAYING"

    def start_new_match():
        nonlocal score1, score2, match_time, golden_goal, state
        player1.club = CLUBS[idx1]
        player2.club = CLUBS[idx2]
        player1.reset()
        player2.reset()
        ball.reset()
        replay_buffer.clear()
        confetti_list.clear()
        score1 = 0
        score2 = 0
        match_time = MATCH_DURATION_SECONDS
        golden_goal = False
        state = "PLAYING"
        SFX.play("start")

    while True:
        raw_dt = clock.tick(FPS) / 1000.0
        dt = min(0.05, max(0.001, raw_dt))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    is_fullscreen = not is_fullscreen
                    flags = pygame.FULLSCREEN if is_fullscreen else 0
                    screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
                    continue

                if event.key == pygame.K_m:
                    SFX.toggle_mute()
                    continue

                if state == "SELECT":
                    if event.key == pygame.K_a:
                        idx1 = (idx1 - 1) % len(CLUBS)
                        SFX.play("select")
                    elif event.key == pygame.K_d:
                        idx1 = (idx1 + 1) % len(CLUBS)
                        SFX.play("select")
                    elif event.key == pygame.K_LEFT:
                        idx2 = (idx2 - 1) % len(CLUBS)
                        SFX.play("select")
                    elif event.key == pygame.K_RIGHT:
                        idx2 = (idx2 + 1) % len(CLUBS)
                        SFX.play("select")
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        start_new_match()
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()

                elif state == "PLAYING":
                    if event.key in (pygame.K_SPACE, pygame.K_f):
                        player1.try_shoot(ball)
                    elif event.key in (pygame.K_RETURN, pygame.K_RSHIFT):
                        player2.try_shoot(ball)
                    elif event.key == pygame.K_ESCAPE:
                        state = "SELECT"

                elif state in ("GOAL_CELEBRATION", "GOAL_REPLAY"):
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE):
                        finish_goal_sequence()
                        break

                elif state == "GAME_OVER":
                    if event.key in (pygame.K_r, pygame.K_RETURN):
                        start_new_match()
                    elif event.key == pygame.K_ESCAPE:
                        state = "SELECT"

        if state == "SELECT":
            draw_club_select(screen, idx1, idx2)

        elif state == "PLAYING":
            keys = pygame.key.get_pressed()

            if not golden_goal:
                match_time -= dt
                if match_time <= 0:
                    match_time = 0.0
                    if score1 != score2:
                        winner_club = player1.club["name"] if score1 > score2 else player2.club["name"]
                        winner_text = f"VYHRÁL {winner_club.upper()}!"
                        state = "GAME_OVER"
                        SFX.play("game_over")
                    else:
                        golden_goal = True

            if state == "PLAYING":
                player1.update(keys, ball, dt)
                player2.update(keys, ball, dt)

                resolve_player_player_collision(player1, player2)
                resolve_player_ball_dribble(player1, ball)
                resolve_player_ball_dribble(player2, ball)

                goal_scored = ball.update(posts, dt)
                replay_buffer.append(capture_frame_snapshot(player1, player2, ball))
                if len(replay_buffer) > REPLAY_BUFFER_FRAMES:
                    replay_buffer.pop(0)

                if goal_scored in (1, 2):
                    if goal_scored == 1:
                        score1 += 1
                        last_scorer = 1
                    else:
                        score2 += 1
                        last_scorer = 2

                    scorer_club = player1.club if last_scorer == 1 else player2.club
                    confetti_list = [
                        Confetti(ball.x, ball.y, random.choice([scorer_club["c1"], scorer_club["c2"], (255, 225, 60)]))
                        for _ in range(55)
                    ]
                    celebration_timer = 1.35
                    state = "GOAL_CELEBRATION"
                    SFX.play("goal")

            draw_pitch_and_arena(screen, player1.club, player2.club, posts)
            ball.draw(screen)
            player1.draw(screen)
            player2.draw(screen)
            draw_hud(screen, player1.club, player2.club, score1, score2, match_time, golden_goal)

        elif state == "GOAL_CELEBRATION":
            celebration_timer -= dt
            for c in confetti_list:
                c.update(dt)

            scorer_club = player1.club if last_scorer == 1 else player2.club
            draw_pitch_and_arena(screen, player1.club, player2.club, posts, celebration_club=scorer_club)
            ball.draw(screen)
            player1.draw(screen)
            player2.draw(screen)
            draw_hud(screen, player1.club, player2.club, score1, score2, match_time, golden_goal)
            draw_goal_overlay(screen, scorer_club, confetti_list, is_replay=False)

            if celebration_timer <= 0:
                if len(replay_buffer) > 0:
                    replay_index = 0.0
                    state = "GOAL_REPLAY"
                else:
                    finish_goal_sequence()

        elif state == "GOAL_REPLAY":
            for c in confetti_list:
                c.update(dt)

            scorer_club = player1.club if last_scorer == 1 else player2.club
            draw_pitch_and_arena(screen, player1.club, player2.club, posts, celebration_club=scorer_club)

            if len(replay_buffer) > 0:
                snap_idx = max(0, min(len(replay_buffer) - 1, int(replay_index)))
                draw_replay_snapshot(screen, replay_buffer[snap_idx], player1.club, player2.club)
            else:
                ball.draw(screen)
                player1.draw(screen)
                player2.draw(screen)

            draw_hud(screen, player1.club, player2.club, score1, score2, match_time, golden_goal)
            draw_goal_overlay(screen, scorer_club, confetti_list, is_replay=True)

            replay_index += dt * 60.0 * REPLAY_SPEED
            if replay_index >= len(replay_buffer):
                finish_goal_sequence()

        elif state == "GAME_OVER":
            draw_pitch_and_arena(screen, player1.club, player2.club, posts)
            ball.draw(screen)
            player1.draw(screen)
            player2.draw(screen)
            draw_hud(screen, player1.club, player2.club, score1, score2, match_time, golden_goal)
            draw_game_over_overlay(screen, winner_text, score1, score2)

        pygame.display.flip()


if __name__ == "__main__":
    main()