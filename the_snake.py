"""Игра «Змейка» на Python с использованием Pygame.

Реализация по принципам ООП: базовый класс GameObject,
дочерние классы Apple и Snake, основной игровой цикл в main().
"""

from random import choice

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Центральная точка экрана:
CENTER_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Маппинг клавиш на направления (стрелки + WASD):
KEY_DIRECTIONS = {
    pygame.K_UP: UP,
    pygame.K_w: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_s: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_a: LEFT,
    pygame.K_RIGHT: RIGHT,
    pygame.K_d: RIGHT,
}

# Противоположные направления (запрет разворота на 180°):
OPPOSITE_DIRECTIONS = {
    UP: DOWN,
    DOWN: UP,
    LEFT: RIGHT,
    RIGHT: LEFT,
}

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 20

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс для игровых объектов.

    Атрибуты:
        position: позиция объекта на игровом поле (кортеж координат).
        body_color: цвет объекта (RGB-кортеж).
    """

    def __init__(
        self,
        position=CENTER_POSITION,
        body_color=BOARD_BACKGROUND_COLOR,
    ):
        """Инициализирует базовые атрибуты объекта.

        Args:
            position: начальная позиция на игровом поле.
            body_color: цвет объекта.
        """
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Абстрактный метод отрисовки объекта.

        Переопределяется в дочерних классах.
        """
        pass


class Apple(GameObject):
    """Класс, описывающий яблоко на игровом поле.

    Яблоко появляется в случайной свободной клетке и перемещается
    после того, как змейка его съест.

    Атрибуты:
        body_color: цвет яблока (красный).
        position: текущая позиция яблока на поле.
    """

    def __init__(self, snake_positions=None):
        """Инициализирует яблоко со случайной позицией.

        Args:
            snake_positions: список позиций змейки, чтобы избежать
                появления яблоки на теле змейки.
        """
        super().__init__(body_color=APPLE_COLOR)
        self.randomize_position(snake_positions)

    def randomize_position(self, snake_positions=None):
        """Устанавливает случайную позицию яблока на игровом поле.

        Позиция выбирается так, чтобы яблоко не оказалось на теле змейки.

        Args:
            snake_positions: список координат сегментов змейки для
                исключения занятых клеток.
        """
        if snake_positions is None:
            snake_positions = []

        occupied = set(snake_positions)

        # Формируем множество всех свободных клеток.
        all_cells = {
            (x * GRID_SIZE, y * GRID_SIZE)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
        }
        free_cells = list(all_cells - occupied)

        if free_cells:
            self.position = choice(free_cells)
        else:
            # Если свободных клеток нет (змейка заполнила всё поле),
            # ставим яблоко в центр.
            self.position = CENTER_POSITION

    def draw(self):
        """Отрисовывает яблоко на игровом поле."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Класс, описывающий змейку.

    Змейка управляется игроком, двигается по игровому полю,
    растёт при поедании яблок и сбрасывается при самоукусе.

    Атрибуты:
        length: текущая длина змейки.
        positions: список координат всех сегментов змейки.
        direction: текущее направление движения.
        next_direction: следующее направление (после нажатия клавиши).
        body_color: цвет змейки (зелёный).
        last: позиция последнего сегмента для затирания следа.
    """

    def __init__(self):
        """Инициализирует змейку в начальном состоянии."""
        super().__init__(
            position=CENTER_POSITION,
            body_color=SNAKE_COLOR,
        )
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def get_head_position(self):
        """Возвращает координаты головы змейки.

        Returns:
            Кортеж координат (x, y) первого элемента списка positions.
        """
        return self.positions[0]

    def update_direction(self):
        """Обновляет направление движения на next_direction, если задано."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Обновляет позицию змейки на одну ячейку.

        Вычисляет новую позицию головы с учётом направления и границ поля.
        Вставляет новую голову в начало списка positions.
        Если длина списка превышает self.length, удаляет последний элемент.
        """
        head = self.get_head_position()
        dx, dy = self.direction

        # Новая позиция головы с учётом границ поля (проход сквозь стену).
        new_x = (head[0] + dx * GRID_SIZE) % SCREEN_WIDTH
        new_y = (head[1] + dy * GRID_SIZE) % SCREEN_HEIGHT
        new_head = (new_x, new_y)

        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def reset(self):
        """Сбрасывает змейку в начальное состояние после самоукуса.

        Длина устанавливается в 1, позиция — в центр экрана,
        направление выбирается случайным образом.
        """
        self.length = 1
        self.positions = [CENTER_POSITION]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None

    def draw(self):
        """Отрисовывает змейку на экране и затирает след."""
        for position in self.positions[:-1]:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        # Отрисовка головы змейки
        head_rect = pygame.Rect(self.positions[0], (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, head_rect)
        pygame.draw.rect(screen, BORDER_COLOR, head_rect, 1)

        # Затирание последнего сегмента
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш для управления змейкой.

    Args:
        game_object: экземпляр класса Snake, которому назначается
            новое направление движения.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            direction = KEY_DIRECTIONS.get(event.key)
            if direction is None:
                continue
            opposite = OPPOSITE_DIRECTIONS.get(game_object.direction)
            if direction != opposite:
                game_object.next_direction = direction


def main():
    """Основной игровой цикл.

    Создаёт объекты змейки и яблока, запускает бесконечный цикл,
    в котором обрабатывает ввод, двигает змейку, проверяет
    столкновения и отрисовывает кадр.
    """
    pygame.init()

    snake = Snake()
    apple = Apple(snake.positions)

    while True:
        clock.tick(SPEED)

        # Обработка нажатий клавиш.
        handle_keys(snake)

        # Обновление направления движения.
        snake.update_direction()

        # Движение змейки.
        snake.move()

        # Проверка: съела ли змейка яблоко.
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)
        else:
            # Проверяем самоукус: голова совпала с каким-то сегментом тела.
            if snake.get_head_position() in snake.positions[1:]:
                snake.reset()
                apple.randomize_position(snake.positions)
                # Очищаем экран при сбросе.
                screen.fill(BOARD_BACKGROUND_COLOR)

        # Отрисовка объектов.
        snake.draw()
        apple.draw()

        # Обновление экрана.
        pygame.display.update()


if __name__ == '__main__':
    main()
