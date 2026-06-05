# ui.py — функции отрисовки интерфейса (HUD, меню, экран конца игры)

import pygame
from settings import *


def draw_hud(surface, score, lives, level, font_small, font_big):
    """
    Рисует верхнюю панель HUD: счёт слева, жизни справа, уровень по центру.
    """
    # Полупрозрачная полоска сверху
    hud_surf = pygame.Surface((SCREEN_WIDTH, 40), pygame.SRCALPHA)
    hud_surf.fill((0, 0, 30, 160))
    surface.blit(hud_surf, (0, 0))

    # Счёт
    score_text = font_small.render(f"СЧЁТ: {score:06d}", True, CYAN)
    surface.blit(score_text, (12, 8))

    # Уровень (по центру)
    level_text = font_small.render(f"УРОВЕНЬ {level}", True, YELLOW)
    lx = SCREEN_WIDTH // 2 - level_text.get_width() // 2
    surface.blit(level_text, (lx, 8))

    # Жизни (иконки сердец справа)
    for i in range(lives):
        _draw_heart(surface, SCREEN_WIDTH - 30 - i * 28, 12, RED)


def _draw_heart(surface, cx, cy, color):
    """Рисует иконку сердца (упрощённо — две окружности + треугольник)."""
    r = 7
    pygame.draw.circle(surface, color, (cx - r // 2, cy), r // 2 + 1)
    pygame.draw.circle(surface, color, (cx + r // 2, cy), r // 2 + 1)
    pts = [(cx - r + 1, cy + 2), (cx + r - 1, cy + 2), (cx, cy + r + 3)]
    pygame.draw.polygon(surface, color, pts)


def show_menu(surface, clock, font_big, font_small):
    """
    Экран главного меню. Ждёт нажатия ENTER или пробела.
    Возвращает False если пользователь закрыл окно.
    """
    waiting = True
    tick = 0
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return True

        surface.fill(DARK_PURPLE)
        # Анимированные звёздочки (простое мерцание)
        import random
        for _ in range(3):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            pygame.draw.circle(surface, WHITE, (x, y), 1)

        # Заголовок
        title = font_big.render("SPACE DEFENDER", True, CYAN)
        shadow = font_big.render("SPACE DEFENDER", True, BLUE)
        tx = SCREEN_WIDTH // 2 - title.get_width() // 2
        surface.blit(shadow, (tx + 3, 153))
        surface.blit(title,  (tx, 150))

        # Подзаголовок (мигающий)
        if (tick // 30) % 2 == 0:
            hint = font_small.render("Нажмите ENTER или ПРОБЕЛ для начала", True, WHITE)
            surface.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, 260))

        # Управление
        controls = [
            ("← →  /  A D", "Движение"),
            ("ПРОБЕЛ / ↑",   "Стрельба"),
        ]
        y = 320
        for key, action in controls:
            k_surf = font_small.render(key, True, YELLOW)
            a_surf = font_small.render(action, True, (180, 180, 180))
            surface.blit(k_surf, (SCREEN_WIDTH // 2 - 120, y))
            surface.blit(a_surf, (SCREEN_WIDTH // 2 + 10,  y))
            y += 36

        # Бегущая строка жанра
        info = font_small.render("Жанр: Аркада / Shooter  •  Pygame 2D", True, (80, 80, 120))
        surface.blit(info, (SCREEN_WIDTH // 2 - info.get_width() // 2, SCREEN_HEIGHT - 40))

        pygame.display.flip()
        tick += 1
    return True


def show_game_over(surface, clock, font_big, font_small, score, high_score):
    """
    Экран конца игры с итоговым счётом.
    Ждёт ENTER (рестарт) или ESC (выход).
    Возвращает: True → перезапуск, False → выход.
    """
    waiting = True
    tick = 0
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return True
                if event.key == pygame.K_ESCAPE:
                    return False

        # Затемнённый фон
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        # GAME OVER
        go = font_big.render("GAME OVER", True, RED)
        surface.blit(go, (SCREEN_WIDTH // 2 - go.get_width() // 2, 150))

        # Счёт
        sc = font_small.render(f"Ваш счёт:   {score:06d}", True, WHITE)
        surface.blit(sc, (SCREEN_WIDTH // 2 - sc.get_width() // 2, 250))
        hs = font_small.render(f"Рекорд:     {high_score:06d}", True, YELLOW)
        surface.blit(hs, (SCREEN_WIDTH // 2 - hs.get_width() // 2, 290))

        if (tick // 30) % 2 == 0:
            restart = font_small.render("ENTER — играть снова  |  ESC — выйти", True, CYAN)
            surface.blit(restart, (SCREEN_WIDTH // 2 - restart.get_width() // 2, 370))

        pygame.display.flip()
        tick += 1
    return False
