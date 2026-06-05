# enemy.py — классы врагов и визуальных эффектов (частицы)

import pygame
import random
import math
from settings import *
from player import Bullet


class Enemy(pygame.sprite.Sprite):
    """
    Вражеский корабль.
    Движется вниз и иногда стреляет в сторону игрока.
    Внешний вид зависит от типа (0, 1, 2).
    """

    COLORS = [RED, ORANGE, PURPLE]  # цвет по типу

    def __init__(self, enemy_type, speed, all_sprites, enemy_bullets):
        super().__init__()
        self.enemy_type    = enemy_type % len(self.COLORS)
        self.speed         = speed
        self.all_sprites   = all_sprites
        self.enemy_bullets = enemy_bullets
        self.hp            = enemy_type + 1   # тип 0 → 1 HP, тип 2 → 3 HP

        self.image = self._build_surface()
        self.rect  = self.image.get_rect(
            x=random.randint(10, SCREEN_WIDTH - ENEMY_WIDTH - 10),
            bottom=0
        )
        # Горизонтальное виляние
        self.wobble_angle  = random.uniform(0, math.pi * 2)
        self.wobble_amp    = random.randint(0, 30)

    def _build_surface(self):
        """Строим спрайт врага из примитивов в зависимости от типа."""
        surf  = pygame.Surface((ENEMY_WIDTH, ENEMY_HEIGHT), pygame.SRCALPHA)
        color = self.COLORS[self.enemy_type]
        w, h  = ENEMY_WIDTH, ENEMY_HEIGHT

        if self.enemy_type == 0:
            # Простой треугольный враг
            pts = [(w//2, h-2), (2, 2), (w-2, 2)]
            pygame.draw.polygon(surf, color, pts)
            pygame.draw.polygon(surf, WHITE, pts, 1)
            pygame.draw.circle(surf, YELLOW, (w//2, h//2), 5)
        elif self.enemy_type == 1:
            # Ромбовидный враг
            pts = [(w//2, h-2), (w-2, h//2), (w//2, 2), (2, h//2)]
            pygame.draw.polygon(surf, color, pts)
            pygame.draw.polygon(surf, WHITE, pts, 1)
            pygame.draw.circle(surf, RED, (w//2, h//2), 6)
        else:
            # Тяжёлый враг — квадрат с деталями
            pygame.draw.rect(surf, color, (4, 4, w-8, h-8), border_radius=4)
            pygame.draw.rect(surf, WHITE, (4, 4, w-8, h-8), 1, border_radius=4)
            pygame.draw.rect(surf, YELLOW, (w//2-6, h//2-4, 12, 8), border_radius=2)
            # Пушки
            pygame.draw.rect(surf, WHITE, (2, h-10, 6, 8))
            pygame.draw.rect(surf, WHITE, (w-8, h-10, 6, 8))
        return surf

    def shoot(self, player_x):
        """Стреляем пулей в направлении игрока."""
        bullet = Bullet(
            self.rect.centerx, self.rect.bottom,
            color=RED, speed=ENEMY_BULLET_SPEED, damage=1
        )
        self.all_sprites.add(bullet)
        self.enemy_bullets.add(bullet)

    def update(self):
        """Двигаемся вниз с горизонтальным вилянием; иногда стреляем."""
        self.rect.y += self.speed
        self.wobble_angle += 0.05
        self.rect.x += int(math.sin(self.wobble_angle) * self.wobble_amp * 0.05)
        # Удерживаем в пределах экрана по X
        self.rect.x = max(0, min(self.rect.x, SCREEN_WIDTH - ENEMY_WIDTH))

        # Случайный выстрел
        if random.random() < ENEMY_SHOOT_CHANCE:
            self.shoot(self.rect.centerx)

        # Враг улетел за нижний край
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

    def take_damage(self):
        """Возвращает True если враг уничтожен."""
        self.hp -= 1
        return self.hp <= 0


class Particle(pygame.sprite.Sprite):
    """
    Частица взрыва. Разлетается из точки (x, y) со случайной скоростью.
    Исчезает через PARTICLE_LIFE кадров.
    """

    def __init__(self, x, y, color):
        super().__init__()
        size = random.randint(3, 8)
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(
            self.image, color,
            (size // 2, size // 2), size // 2
        )
        self.rect     = self.image.get_rect(center=(x, y))
        angle         = random.uniform(0, math.pi * 2)
        speed         = random.uniform(1.5, 5)
        self.vel_x    = math.cos(angle) * speed
        self.vel_y    = math.sin(angle) * speed
        self.lifetime = PARTICLE_LIFE
        self._x       = float(x)   # субпиксельная позиция для плавности
        self._y       = float(y)

    def update(self):
        """Двигаем частицу и уменьшаем прозрачность по мере угасания."""
        self._x += self.vel_x
        self._y += self.vel_y
        self.vel_y += 0.1   # небольшая «гравитация» для красоты
        self.rect.center = (int(self._x), int(self._y))
        self.lifetime -= 1
        # Угасание: альфа от 255 до 0
        alpha = int(255 * self.lifetime / PARTICLE_LIFE)
        self.image.set_alpha(max(0, alpha))
        if self.lifetime <= 0:
            self.kill()


class StarBackground:
    """
    Двухслойный звёздный фон (parallax).
    Вызывается вне спрайтовой системы — рисуется первым, до всего остального.
    """

    def __init__(self):
        self._init_stars()

    def _init_stars(self):
        # Дальний слой (медленный, мелкие звёзды)
        self.layer1 = [
            [random.randint(0, SCREEN_WIDTH),
             random.randint(0, SCREEN_HEIGHT),
             random.randint(1, 2)]
            for _ in range(STAR_COUNT)
        ]
        # Ближний слой (быстрый, крупные звёзды)
        self.layer2 = [
            [random.randint(0, SCREEN_WIDTH),
             random.randint(0, SCREEN_HEIGHT),
             random.randint(2, 3)]
            for _ in range(STAR_COUNT // 2)
        ]

    def update(self):
        """Прокручиваем оба слоя вниз с разной скоростью."""
        for star in self.layer1:
            star[1] += STAR_SPEED_1
            if star[1] > SCREEN_HEIGHT:
                star[1] = 0
                star[0] = random.randint(0, SCREEN_WIDTH)
        for star in self.layer2:
            star[1] += STAR_SPEED_2
            if star[1] > SCREEN_HEIGHT:
                star[1] = 0
                star[0] = random.randint(0, SCREEN_WIDTH)

    def draw(self, surface):
        """Рисуем звёзды на переданной поверхности."""
        for star in self.layer1:
            pygame.draw.circle(surface, (80, 80, 120), (star[0], star[1]), star[2])
        for star in self.layer2:
            pygame.draw.circle(surface, STAR_COLOR, (star[0], star[1]), star[2])
