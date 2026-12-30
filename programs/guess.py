import random


def run(sh, arg):
    sh.print("Я загадал число от 1 до 100. Угадай! (0 — выход)")
    n = random.randint(1, 100)
    attempts = 0
    while True:
        try:
            s = input("Your guess> ").strip()
        except (KeyboardInterrupt, EOFError):
            sh.print("")
            return
        if not s:
            continue
        if not s.isdigit():
            sh.print("Введите число.")
            continue
        g = int(s)
        if g == 0:
            sh.print(f"Было загадано: {n}")
            return
        attempts += 1
        if g < n:
            sh.print("Too low!")
        elif g > n:
            sh.print("Too high!")
        else:
            sh.print(f"Верно! Попыток: {attempts}")
            return