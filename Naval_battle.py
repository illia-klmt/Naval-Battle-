#Игра морской бой на Python с использованием классов и объектно-ориентированного программирования.
import random

EMPTY = "O" # пустая клетка
SHIP = "■" # корабль
HIT = "X" # попадание
MISS = "." # промах
MISS_RESULT = "Мимо!"

class GameException(Exception):
    """Базовое исключение для игры 'Морской бой'."""
    pass

class BoardOutException(GameException):
    """Выстрел или размещение за пределами игрового поля."""

    def __str__(self):
        return "Выстрел за пределами игрового поля."

class BoardUsedException(GameException):
    """Повторный выстрел в ту же клетку."""

    def __str__(self):
        return "В эту клетку уже стреляли."

class BoardWrongShipException(GameException):
    """Некорректное размещение корабля."""

    def __str__(self):
        return "Невозможно разместить корабль в данной позиции."

class PlayerInputException(GameException):
    """Ошибка ввода координат игроком."""

    def __str__(self):
        return "Некорректный ввод. Введите два числа через пробел."


class Dot: # точка на доске
    def __init__(self, x, y):
        self.x = x
        self.y = y
    
    def __eq__(self, other): # сравнение точек
        return isinstance(other, Dot) and self.x == other.x and self.y == other.y
    
    def __repr__(self):
        return f"Dot({self.x}, {self.y})"

    def __hash__(self):
        return hash((self.x, self.y))

class Ship: # корабль
    def __init__(self, length, bow, direction):
        self.length = length
        self.bow = bow  # bow is a Dot
        self.direction = direction  # 0 - horizontal, 1 - vertical
        self.lives = length
        self._dots = self._build_dots()

    def _build_dots(self):
        dots = []
        for i in range(self.length):
            x = self.bow.x + (i if self.direction == 0 else 0)
            y = self.bow.y + (i if self.direction == 1 else 0)
            dots.append(Dot(x, y))
        return dots

    def dots(self):
        return self._dots

class Board: # доска
    def __init__(self, size = 6, ships=None, hid=False):
        """
        field : list[list[str]] — двумерный список состояния клеток
        ships : list[Ship]      — список кораблей доски
        hid   : bool            — скрывать корабли или нет
        """
        self.size = size
        self.field = [[EMPTY for _ in range(size)] for _ in range(size)] # инициализация пустой доски
        self.ships = ships if ships else [] # список кораблей на доске
        self.hid = hid # скрывать корабли или нет
        self.busy = set()  # список занятых точек (для проверки при добавлении кораблей)
        self.shots = set() # список сделанных выстрелов
        self.live_ships = 0 # количество живых кораблей

    def add_ship(self, ship):
        """Добавляет корабль на доску, если возможно. Иначе — исключение"""
        for d in ship.dots():
            if self.out(d) or d in self.busy:
                raise BoardWrongShipException()

        for d in ship.dots():
            self.field[d.x][d.y] = SHIP
            self.busy.add(d)

        self.ships.append(ship)
        self.contour(ship)
        self.live_ships += 1

    def contour(self, ship, mark=False):
        """Окантовка корабля вокруг него.
        mark = False — только занято для проверки, не отображаем на доске
        mark = True — помечаем клетки MISS вокруг убитого корабля
        """
        near = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1), (0, 0), (0, 1),
            (1, -1), (1, 0), (1, 1)
        ]
        for d in ship.dots():
            for dx, dy in near:
                cur = Dot(d.x + dx, d.y + dy)
                if self.out(cur):
                    continue
                if mark:
                    # Помечаем клетки вокруг убитого корабля
                    if self.field[cur.x][cur.y] == EMPTY:
                        self.field[cur.x][cur.y] = MISS
                else:
                    self.busy.add(cur)

    def hide_ships(self):
        """Скрывает корабли на доске"""
        self.hid = True

    def out(self, d): # проверка, что точка d вне доски
        return not (0 <= d.x < self.size and 0 <= d.y < self.size)

    def shot(self,d: Dot):
        """Обрабатывает выстрел в точку d"""
        if self.out(d):
            raise BoardOutException()

        if d in self.shots:
            raise BoardUsedException()

        self.shots.add(d)

        for ship in self.ships:
            if d in ship.dots():
                ship.lives -= 1
                self.field[d.x][d.y] = HIT
                if ship.lives == 0:
                    self.live_ships -= 1
                    self.contour(ship, mark=True)
                    return "Корабль уничтожен!"
                else:
                    return "Попадание!"

        self.field[d.x][d.y] = MISS
        return "Мимо!"


    def show(self):
        """Выводит доску в консоль, скрывая корабли, если hid=True"""
        size = self.size
        cell_width = 3  # ширина одной клетки без учета разделителя "|"

        # Заголовок столбцов
        header = "   "  # место для номера строки
        for i in range(1, size + 1):
            header += f"{i:^{cell_width}} "
        print(header)

        # Строки поля
        for i in range(size):
            row = f"{i + 1:<1} "  # номер строки с пробелом
            for j in range(size):
                cell = self.field[i][j]
                if self.hid and cell == SHIP:
                    cell = EMPTY
                row += f"|{cell:^{cell_width}}"
            row += "|"  # закрываем последнюю клетку
            print(row)
        print()

class Player:
    def __init__(self, board, enemy_board):
        self.board = board
        self.enemy_board = enemy_board

    def ask(self):
        raise NotImplementedError("Метод ask должен быть переопределён в наследниках")

    def move(self):
        while True:
            try:
                target = self.ask()
                result = self.enemy_board.shot(target)
                print (result)
                # Ход повторяется, если результат — попадание или корабль уничтожен
                return result in ["Попадание!", "Корабль уничтожен!"]
            except GameException as e:
                print(e)

class User(Player):
    def ask(self):
        while True:
            cords = input("Введите координаты выстрела (через пробел): ").split()
            if len(cords) != 2:
                print("Введите два числа через пробел.")
                continue
            try:
                x, y = map(int, cords)
                return Dot(x - 1, y - 1)
            except ValueError:
                print("Введите корректные числа.")

class AI(Player):
    def ask(self):
        while True:
            d = Dot(random.randint(0, self.enemy_board.size - 1),
                    random.randint(0, self.enemy_board.size - 1))
            if d not in self.enemy_board.shots:
                break  # нашли клетку, в которую ещё не стреляли
        print(f"Ход компьютера: {d.x + 1} {d.y + 1}")
        return d

class Game:
    def __init__(self):
        self.user_board = self.random_board()
        self.ai_board = self.random_board()
        self.ai_board.hide_ships()  # Скрываем корабли ИИ

        self.user = User(self.user_board, self.ai_board)
        self.ai = AI(self.ai_board, self.user_board)
        self.mode = "player"

    def random_board(self):
        board = Board()
        lengths = [3, 2, 2, 1, 1, 1, 1]
        for length in lengths:
            while True:
                direction = random.randint(0, 1)
                x = random.randint(0, board.size - 1)
                y = random.randint(0, board.size - 1)
                ship = Ship(length, Dot(x, y), direction)
                try:
                    board.add_ship(ship)
                    break
                except BoardWrongShipException:
                    continue
        return board

    def greet(self):
        print("Добро пожаловать в игру 'Морской бой'!")
        print("O - пусто, ■ - ваш корабль, X - попадание, . - промах")
        print("Формат ввода: x y (где x и y - координаты выстрела)")

    def loop(self):
        while self.user.board.live_ships > 0 and self.ai.board.live_ships > 0:
            print("\nВаша доска:")
            self.user.board.show()

            print("\nДоска компьютера:")
            self.ai.board.show()

            if self.mode == "player":
                repeat = self.user.move()
            else:
                repeat = self.ai.move()

            if not repeat:
                self.switch_mode()

    def switch_mode(self):
        self.mode = "ai" if self.mode == "player" else "player"

    def start(self):
        self.greet()
        self.loop()
        if self.user.board.live_ships == 0:
            print("Компьютер выиграл!")
        else:
            print("Вы выиграли!")

if __name__ == "__main__":
    game = Game()
    game.start()