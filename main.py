import time
from random import Random
from statistics import median

class MooreMachine:
    COINS = (1, 2, 5)

    def __init__(self, price):
        if type(price) is not int or price < 1:
            raise ValueError(
                "Цена должна быть целым числом от 1 рубля"
            )

        self.price = price
        self.transitions = {}
        self.outputs = {}

        self._build_tables()
        self.reset()

    def _build_tables(self):
        for balance in range(self.price):
            state = f"q{balance}"
            self.outputs[state] = ("y1", balance)

            for coin in self.COINS:
                total = balance + coin

                if total < self.price:
                    target = f"q{total}"
                else:
                    change = total - self.price
                    target = f"r{change}"

                    if change == 0:
                        self.outputs[target] = ("y2", 0)
                    else:
                        self.outputs[target] = ("y3", change)

                self.transitions[state, coin] = target

        for state in self.outputs:
            if state.startswith("r"):
                for coin in self.COINS:
                    self.transitions[state, coin] = (
                        self.transitions["q0", coin]
                    )

    def get_output(self):
        return self.outputs[self.state]

    def process(self, event):
        if type(event) is not int or event not in self.COINS:
            raise ValueError(
                "Допустимы только монеты 1, 2 и 5 рублей"
            )

        self.state = self.transitions[self.state, event]

        return self.get_output()

    def reset(self):
        self.state = "q0"

class MealyMachine:
    COINS = (1, 2, 5)

    def __init__(self, price):
        if type(price) is not int or price < 1:
            raise ValueError(
                "Цена должна быть целым числом от 1 рубля"
            )

        self.price = price
        self.transitions = {}
        self._build_table()
        self.reset()

    def _build_table(self):
        for balance in range(self.price):
            state = f"q{balance}"

            for coin in self.COINS:
                total = balance + coin

                if total < self.price:
                    target = f"q{total}"
                    output = ("y1", total)

                elif total == self.price:
                    target = "q0"
                    output = ("y2", 0)

                else:
                    target = "q0"
                    output = ("y3", total - self.price)

                self.transitions[state, coin] = (target, output)

    def process(self, event):
        if type(event) is not int or event not in self.COINS:
            raise ValueError(
                "Допустимы только монеты 1, 2 и 5 рублей"
            )

        target, output = self.transitions[self.state, event]
        self.state = target

        return output

    def reset(self):
        self.state = "q0"

def measure(machine, events):
    machine.reset()

    start = time.perf_counter()

    for coin in events:
        machine.process(coin)

    return time.perf_counter() - start


def benchmark(price, count=10_000, repeats=20):
    if type(count) is not int or count < 1:
        raise ValueError(
            "Число событий должно быть целым и положительным"
        )

    if type(repeats) is not int or repeats < 1:
        raise ValueError(
            "Число повторов должно быть целым и положительным"
        )

    moore = MooreMachine(price)
    mealy = MealyMachine(price)

    rng = Random(7)
    events = [rng.choice(moore.COINS) for _ in range(count)]

    for step, coin in enumerate(events, start=1):
        if moore.process(coin) != mealy.process(coin):
            raise AssertionError(
                f"Разные действия на шаге {step}"
            )

    moore_times = []
    mealy_times = []

    for i in range(repeats):
        if i % 2 == 0:
            moore_times.append(measure(moore, events))
            mealy_times.append(measure(mealy, events))
        else:
            mealy_times.append(measure(mealy, events))
            moore_times.append(measure(moore, events))

    return moore_times, mealy_times


def show_results(moore_times, mealy_times):
    print("Повтор    Мур, мс    Мили, мс")

    for i, (a, b) in enumerate(
        zip(moore_times, mealy_times), start=1
    ):
        print(f"{i:6}  {a * 1000:10.6f}  {b * 1000:10.6f}")

    a = median(moore_times)
    b = median(mealy_times)

    print(f"Медиана {a * 1000:10.6f}  {b * 1000:10.6f}")

    if min(a, b) == 0:
        print("Увеличьте число событий для точного измерения.")
        return

    print(
        f"Отношение времени Мура к времени Мили = {a / b:.4f}"
    )

    if a == b:
        print("Медианы равны.")
    else:
        faster = "Мили" if b < a else "Мура"

        saving = 100 * (1 - min(a, b) / max(a, b))

        print(
            f"Автомат {faster} затратил "
            f"на {saving:.2f}% меньше времени."
        )

BINARY_RULES = [
    ("#0", "#", False),
    ("#1", "#|", False),
    ("|0", "0||", False),
    ("|1", "1||", False),
    ("#", "", True),
]


def run_markov(word, rules, trace=None, max_steps=10_000):
    if not isinstance(word, str):
        raise TypeError("Слово должно быть строкой")

    if type(max_steps) is not int or max_steps < 0:
        raise ValueError(
            "Лимит шагов должен быть целым и неотрицательным"
        )

    steps = 0

    while True:
        for number, (left, right, final) in enumerate(
            rules, start=1
        ):
            pos = word.find(left)

            if pos == -1:
                continue

            if steps >= max_steps:
                raise RuntimeError(
                    "Достигнут лимит подстановок"
                )

            new_word = word[:pos] + right + word[pos + len(left):]

            steps += 1

            if trace is not None:
                trace.append((word, number, pos + 1, new_word))

            word = new_word

            if final:
                return word

            break

        else:
            return word


def binary_to_unary(binary, trace=None, max_steps=100_000):
    if not isinstance(binary, str):
        raise TypeError("Двоичное число должно быть строкой")

    if not binary or any(bit not in "01" for bit in binary):
        raise ValueError(
            "Введите непустую строку только из цифр 0 и 1."
        )

    return run_markov(
        "#" + binary,
        BINARY_RULES,
        trace,
        max_steps
    )

def show_machine(machine, coins):
    machine.reset()

    print("Монеты", coins)

    if isinstance(machine, MooreMachine):
        print("Начальный выход Мура", machine.get_output())
    else:
        print("Первый выход Мили возникает при приёме монеты.")

    outputs = []

    for step, coin in enumerate(coins, 1):
        before = machine.state

        kind, amount = machine.process(coin)

        outputs.append((kind, amount))

        if kind == "y1":
            action = f"баланс {amount} руб."

        elif kind == "y2":
            action = "товар без сдачи"

        else:
            action = f"товар и сдача {amount} руб."

        print(
            f"{step}. {coin} руб.  {before} -> {machine.state}  "
            f"{kind}({amount})  {action}"
        )

    machine.reset()

    print("После сброса", machine.state)

    return outputs


def show_markov(binary):
    print()
    print("Шаг 6. Нормальный алгоритм Маркова")
    print("Перевод двоичного числа в палочки")
    print("Двоичное число", binary)

    print()
    print("Правила подстановки")

    for number, (left, right, final) in enumerate(
        BINARY_RULES, 1
    ):
        note = " (остановка)" if final else ""

        print(
            f"{number}. {left} -> {right or 'ε'}{note}"
        )

    trace = [] if len(binary) <= 6 else None

    result = binary_to_unary(binary, trace)

    if trace is not None:
        print()
        print("Последовательность замен")

        for step, (before, number, position, after) in enumerate(
            trace, 1
        ):
            print(
                f"{step}. {before} -> {after or 'ε'}  "
                f"(правило {number}, позиция {position})"
            )

    print()

    print(
        f"Результат {binary} -> {result or 'ε (пустая строка)'}"
    )

    print("Количество палочек", len(result))



def main():
    price = int(input("Введите цену товара в рублях: "))
    coins = tuple(map(int, input("Введите монеты через пробел (1, 2 или 5): ").split()))
    count = 10_000
    repeats = 20
    binary = "101"

    print("Лабораторная работа № 3. Вариант 7")
    print(f"Цена товара {price} руб.")

    moore = MooreMachine(price)
    mealy = MealyMachine(price)

    print()
    print("Шаг 3. Автомат Мура")
    print("Количество состояний", len(moore.outputs))

    moore_outputs = show_machine(moore, coins)

    print()
    print("Шаг 4. Автомат Мили")
    print("Количество состояний", mealy.price)

    mealy_outputs = show_machine(mealy, coins)

    if moore_outputs != mealy_outputs:
        raise AssertionError(
            "Выходы автоматов не совпали"
        )

    print("Действия обоих автоматов совпали после каждой монеты.")

    print()
    print("Шаг 5. Сравнение производительности")

    print(
        f"Событий за проход {count}, повторов {repeats}."
    )

    moore_times, mealy_times = benchmark(
        price, count, repeats
    )

    print("Выходы на всей тестовой последовательности совпали.")

    show_results(moore_times, mealy_times)

    show_markov(binary)


if __name__ == "__main__":
    main()