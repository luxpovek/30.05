# game.py — основной класс Game с игровым циклом

import pygame
import random
from settings import *
from player import Player, Bullet
from enemy  import Enemy, Particle, StarBackground
from ui     import draw_hud, show_menu, show_game_over


class Game:
    """
    Главный класс игры. Содержит игровой цикл и управляет всеми подсистемами.
    Жизненный цикл: __init__ → show_menu → run (loop) → show_game_over → run / quit
    """

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        # Шрифты
        self.font_big   = pygame.font.SysFont("Arial", 52, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 26)

        self.high_score = 0
        self.running    = True

        self.background = StarBackground()
        self.load_assets()

    # ── Загрузка ресурсов ────────────────────────────
    def load_assets(self):
        """Загружаем звуки, если они есть. Иначе используем заглушки."""
        # Попытка загрузить звуки (опционально — игра работает и без них)
        pygame.mixer.init()
        self._sounds = {}
        # Звуков нет в проекте, но структура готова:
        # self._sounds['shoot'] = pygame.mixer.Sound('assets/sounds/shoot.wav')

    def _play(self, name):
        """Воспроизводим звук по имени, если он загружен."""
        if name in self._sounds:
            self._sounds[name].play()

    # ── Инициализация нового раунда ─────────────────
    def new_game(self):
        """Сбрасывает все игровые объекты для нового раунда."""
        # Группы спрайтов
        self.all_sprites   = pygame.sprite.Group()
        self.enemies_group = pygame.sprite.Group()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets  = pygame.sprite.Group()
        self.particles      = pygame.sprite.Group()

        # Создаём игрока, передаём ему группы для создания пуль
        self.player = Player(self.all_sprites, self.player_bullets)
        self.all_sprites.add(self.player)

        self.score       = 0
        self.level       = 1
        self.spawn_timer = 0
        self.spawn_rate  = SPAWN_RATE_BASE

    # ── 1. ОБРАБОТКА СОБЫТИЙ ────────────────────────
    def handle_events(self):
        """Обрабатываем системные события (закрытие окна, клавиши)."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False

    # ── 2. ОБНОВЛЕНИЕ СОСТОЯНИЯ ─────────────────────
    def update(self):
        """Обновляем все объекты, коллизии и логику сложности."""
        # Обновляем фон и все спрайты
        self.background.update()
        self.all_sprites.update()
        self.particles.update()

        # Спаун врагов
        self._spawn_enemy()

        # Коллизии: пули игрока → враги
        self._check_player_bullets_vs_enemies()

        # Коллизии: пули врагов → игрок
        self._check_enemy_bullets_vs_player()

        # Коллизии: враги → игрок (таран)
        self._check_enemies_vs_player()

        # Нарастание сложности
        self._update_difficulty()

        # Проверка конца игры
        if self.player.lives <= 0:
            self.running = False

    def _spawn_enemy(self):
        """Периодически создаём врагов. Тип зависит от уровня."""
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_rate:
            self.spawn_timer = 0
            # На высоких уровнях чаще появляются более сильные враги
            max_type = min(2, self.level // 2)  # тип 0/1/2
            enemy_type = random.randint(0, max_type)
            speed = ENEMY_SPEED_BASE + (self.level - 1) * 0.3
            enemy = Enemy(
                enemy_type, speed,
                self.all_sprites, self.enemy_bullets
            )
            self.all_sprites.add(enemy)
            self.enemies_group.add(enemy)

    def _check_player_bullets_vs_enemies(self):
        """Пули игрока бьют по врагам. Создаём частицы взрыва."""
        hits = pygame.sprite.groupcollide(
            self.enemies_group,
            self.player_bullets,
            False,  # враги не удаляются автоматически (зависит от HP)
            True    # пуля удаляется при попадании
        )
        for enemy, bullets in hits.items():
            if enemy.take_damage():
                # Взрыв
                self._explode(enemy.rect.centerx, enemy.rect.centery,
                              Enemy.COLORS[enemy.enemy_type])
                self.score += SCORE_PER_ENEMY * (enemy.enemy_type + 1)
                if self.score > self.high_score:
                    self.high_score = self.score
                enemy.kill()

    def _check_enemy_bullets_vs_player(self):
        """Вражеские пули попадают в игрока."""
        hits = pygame.sprite.spritecollide(
            self.player, self.enemy_bullets, True,
            pygame.sprite.collide_rect
        )
        if hits:
            self.player.hit()
            self._explode(self.player.rect.centerx,
                          self.player.rect.centery, CYAN)

    def _check_enemies_vs_player(self):
        """Таран: враг касается игрока напрямую."""
        hits = pygame.sprite.spritecollide(
            self.player, self.enemies_group, True,
            pygame.sprite.collide_rect
        )
        if hits:
            self.player.hit()
            for enemy in hits:
                self._explode(enemy.rect.centerx, enemy.rect.centery,
                              Enemy.COLORS[enemy.enemy_type])

    def _explode(self, x, y, color):
        """Создаём PARTICLE_COUNT частиц в точке (x, y) с заданным цветом."""
        for _ in range(PARTICLE_COUNT):
            p = Particle(x, y, color)
            self.all_sprites.add(p)
            self.particles.add(p)

    def _update_difficulty(self):
        """
        Нарастание сложности: каждые SCORE_LEVEL_UP очков —
        новый уровень, уменьшаем интервал спауна и увеличиваем скорость.
        """
        new_level = max(1, self.score // SCORE_LEVEL_UP + 1)
        if new_level > self.level:
            self.level = new_level
            # Ускоряем существующих врагов
            speed = ENEMY_SPEED_BASE + (self.level - 1) * 0.3
            for enemy in self.enemies_group:
                enemy.speed = speed
            # Уменьшаем интервал спауна (но не меньше минимума)
            self.spawn_rate = max(
                SPAWN_RATE_MIN,
                SPAWN_RATE_BASE - (self.level - 1) * 7
            )

    # ── 3. ОТРИСОВКА ────────────────────────────────
    def draw(self):
        """Рисуем фон → спрайты → HUD → выводим кадр."""
        self.screen.fill(DARK_PURPLE)
        self.background.draw(self.screen)

        self.all_sprites.draw(self.screen)
        self.particles.draw(self.screen)

        draw_hud(self.screen, self.score, self.player.lives,
                 self.level, self.font_small, self.font_big)

        pygame.display.flip()

    # ── ГЛАВНЫЙ ЦИКЛ ────────────────────────────────
    def run(self):
        """
        Основной игровой цикл: tick → handle_events → update → draw.
        clock.tick(FPS) вызывается первым — ограничивает частоту кадров
        и возвращает точное время дельты для плавного движения.
        """
        self.running = True
        self.new_game()

        while self.running:
            self.clock.tick(FPS)      # ① ограничиваем FPS
            self.handle_events()      # ② обрабатываем события
            self.update()             # ③ обновляем состояние
            self.draw()               # ④ рисуем кадр

        return self.score
