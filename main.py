# main.py — точка входа. Запуск: python main.py

from game import Game
from ui   import show_menu, show_game_over
import pygame


def main():
    """Запускаем игру: меню → игровой цикл → game over → повтор или выход."""
    g = Game()

    # Показываем главное меню
    if not show_menu(g.screen, g.clock, g.font_big, g.font_small):
        pygame.quit()
        return

    # Основной игровой цикл с поддержкой рестарта
    while True:
        final_score = g.run()

        # Экран конца игры
        restart = show_game_over(
            g.screen, g.clock,
            g.font_big, g.font_small,
            final_score, g.high_score
        )
        if not restart:
            break

    pygame.quit()


if __name__ == "__main__":
    main()
