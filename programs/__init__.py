from . import calc, edit, snake, guess, sysinfo

PROGRAMS = {
    "CALC":    (calc.run,    "Калькулятор (+ - * / // % **)"),
    "EDLIN":   (edit.run,    "Строчный редактор: EDLIN файл"),
    "SNAKE":   (snake.run,   "Игра Змейка (WASD/стрелки)"),
    "GUESS":   (guess.run,   "Игра: угадай число"),
    "SYSINFO": (sysinfo.run, "Сведения о системе"),
}
