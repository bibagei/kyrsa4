#  Точка входа в приложение — создаёт окно и запускает цикл

import tkinter as tk
from ui.main_window import MainWindow


def main():
    # Создаём корневое окно tkinter
    root = tk.Tk()
    root.title("Утилита мониторинга CPU / GPU")

    # Устанавливаем минимальный размер окна
    root.minsize(900, 600)

    # Устанавливаем начальный размер окна
    root.geometry("1100x700")

    # Задаём цвет фона главного окна в стиле NVIDIA
    root.configure(bg="#0a0a0a")

    # Создаём и размещаем главный фрейм приложения
    app = MainWindow(root)
    app.pack(fill="both", expand=True)

    # Запускаем главный цикл обработки событий tkinter
    root.mainloop()


# Запуск только при прямом вызове файла
if __name__ == "__main__":
    main()