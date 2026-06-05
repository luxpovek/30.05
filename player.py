# player.py — класс игрока (космический корабль)

import pygame
import random
from settings import *


class Bullet(pygame.sprite.Sprite):
    """Пуля игрока: летит вверх с постоянной скоростью."""

    def __init__(self, x, y, color=CYAN, speed=-BULLET_SPEED, damage=1):
        super().__init__()
        self.image = pygame.Surface((4, 14), pygame.SRCALPHA)
        # Рисуем светящуюся пулю
        pygame.draw.rect(self.image, color, (1, 0, 2, 14), border_radius=2)
        pygame.draw.rect(self.image, WHITE, (1, 0, 2, 4), border_radius=1)
        self.rect   = self.image.get_rect(centerx=x, bottom=y)
        self.speed  = speed
        self.damage = damage

    def update(self):
        """Двигаем пулю и удаляем за границами экрана."""
        self.rect.y += self.speed
        if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Player(pygame.sprite.Sprite):
    """
    Главный персонаж — космический корабль.
    Управление: A/D или стрелки ← → для движения, ПРОБЕЛ — выстрел.
    """

    def __init__(self, all_sprites, bullets_group):
        super().__init__()
        self.all_sprites   = all_sprites
        self.bullets_group = bullets_group

        # Рисуем корабль процедурно (без внешних файлов)
        self.image = self._build_ship_surface()
        self.rect  = self.image.get_rect(
            centerx=SCREEN_WIDTH // 2,
            bottom=SCREEN_HEIGHT - 20
        )

        self.speed          = PLAYER_SPEED
        self.lives          = PLAYER_LIVES
        self.shoot_timer    = 0       # счётчик кулдауна стрельбы
        self.invincible     = 0       # кадров неуязвимости после удара
        self.score          = 0

    # ── Построение спрайта ──────────────────────────
    def _build_ship_surface(self):
        """Создаёт поверхность корабля из примитивов pygame."""
        surf = pygame.Surface((PLAYER_WIDTH, PLAYER_HEIGHT), pygame.SRCALPHA)
        w, h = PLAYER_WIDTH, PLAYER_HEIGHT
        # Основной корпус
        body_pts = [(w//2, 2), (w-6, h-8), (w//2, h-14), (6, h-8)]
        pygame.draw.polygon(surf, CYAN, body_pts)
        pygame.draw.polygon(surf, WHITE, body_pts, 2)
        # Левое крыло
        left_pts = [(6, h-8), (0, h-2), (w//2-4, h-6)]
        pygame.draw.polygon(surf, BLUE, left_pts)
        # Правое крыло
        right_pts = [(w-6, h-8), (w, h-2), (w//2+4, h-6)]
        pygame.draw.polygon(surf, BLUE, right_pts)
        # Кокпит
        pygame.draw.ellipse(surf, WHITE, (w//2-5, 10, 10, 14))
        pygame.draw.ellipse(surf, CYAN,  (w//2-3, 12, 6, 9))
        # Сопло
        pygame.draw.rect(surf, ORANGE, (w//2-4, h-6, 8, 6), border_radius=2)
        return surf

    # ── Управление ──────────────────────────────────
    def handle_input(self):
        """Читаем клавиатуру и двигаем корабль, не выходя за экран."""
        keys = pygame.key.get_pressed()
        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and self.rect.left > 0:
            self.rect.x -= self.speed
        if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed
        # Стрельба по пробелу с кулдауном
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and self.shoot_timer <= 0:
            self._shoot()
            self.shoot_timer = SHOOT_COOLDOWN

    def _shoot(self):
        """Создаём пулю от позиции корабля."""
        bullet = Bullet(self.rect.centerx, self.rect.top)
        self.all_sprites.add(bullet)
        self.bullets_group.add(bullet)

    # ── Получение урона ─────────────────────────────
    def hit(self):
        """Игрок получает удар. Временная неуязвимость после потери жизни."""
        if self.invincible > 0:
            return
        self.lives -= 1
        self.invincible = 90  # 1.5 секунды неуязвимости при 60 FPS

    # ── Обновление ──────────────────────────────────
    def update(self):
        """Вызывается каждый кадр: ввод, таймеры, мигание при неуязвимости."""
        self.handle_input()
        if self.shoot_timer > 0:
            self.shoot_timer -= 1
        if self.invincible > 0:
            self.invincible -= 1
            # Мигаем: каждые 5 кадров делаем спрайт полупрозрачным
            alpha = 100 if (self.invincible // 5) % 2 == 0 else 255
            self.image.set_alpha(alpha)
        else:
            self.image.set_alpha(255)
