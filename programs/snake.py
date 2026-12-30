import random
import sys
import time
from system import ansi, keyboard

W, H = 30, 15
OPPOSITE = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
DELTA = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}
KEYMAP = {"UP": "UP", "DOWN": "DOWN", "LEFT": "LEFT", "RIGHT": "RIGHT",
          "w": "UP", "W": "UP", "s": "DOWN", "S": "DOWN",
          "a": "LEFT", "A": "LEFT", "d": "RIGHT", "D": "RIGHT"}

def _food(snake):
    while True:
        p = (random.randrange(W), random.randrange(H))
        if p not in snake:
            return p

def _render(snake, food, score):
    head, body = snake[0], set(snake[1:])
    lines = [ansi.paint("╔" + "═" * W + "╗", "8")]
    for y in range(H):
        cells = []
        for x in range(W):
            p = (x, y)
            if p == head:
                cells.append(ansi.paint("█", "E"))
            elif p in body:
                cells.append(ansi.paint("▓", "A"))
            elif p == food:
                cells.append(ansi.paint("◆", "C"))
            else:
                cells.append(" ")
        lines.append(ansi.paint("║", "8") + "".join(cells) + ansi.paint("║", "8"))
    lines.append(ansi.paint("╚" + "═" * W + "╝", "8"))
    status = f" Score: {score}  Len: {len(snake)}  WASD/arrows  P-pause  Q-quit"
    lines.append(status.ljust(64))
    sys.stdout.write(ansi.move(1, 1) + "\n".join(lines) + "\n")
    sys.stdout.flush()

def run(sh, arg):
    if not sys.stdin.isatty():
        sh.print("SNAKE требует интерактивный терминал.")
        return
    snake = [(7, 7), (6, 7), (5, 7)]
    direction = "RIGHT"
    food = _food(snake)
    score, delay = 0, 0.14
    ansi.cls()
    ansi.hide_cursor()
    try:
        _render(snake, food, score)
        while True:
            t0 = time.time()
            key = keyboard.read_key(delay)
            if key in ("q", "Q", "ESC", "CTRL_C"):
                return
            if key in ("p", "P"):
                while True:
                    k2 = keyboard.read_key(0.1)
                    if k2 in ("p", "P"):
                        break
                    if k2 in ("q", "Q", "ESC", "CTRL_C"):
                        return
                continue
            d = KEYMAP.get(key)
            if d and d != OPPOSITE[direction]:
                direction = d
            dx, dy = DELTA[direction]
            hx, hy = snake[0]
            nx, ny = hx + dx, hy + dy
            if not (0 <= nx < W and 0 <= ny < H) or (nx, ny) in snake:
                break
            snake.insert(0, (nx, ny))
            if (nx, ny) == food:
                score += 10
                delay = max(0.05, delay * 0.97)
                food = _food(snake)
            else:
                snake.pop()
            _render(snake, food, score)
            left = delay - (time.time() - t0)
            if left > 0:
                time.sleep(left)
        sys.stdout.write(ansi.move(1, H + 4))
        sh.print(ansi.paint(f" GAME OVER! Score: {score}. Press any key...", "C"))
        keyboard.wait_key()
    finally:
        ansi.show_cursor()
        ansi.set_color(sh.fg, sh.bg)
        ansi.cls()