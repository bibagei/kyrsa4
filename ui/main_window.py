#  Главное окно: меню, раскладка, цикл обновления данных
#  Дизайн: зелёно-чёрные тона в стиле NVIDIA

import tkinter as tk
from tkinter import ttk

from ui.charts_panel import ChartsPanel
from ui.alerts_panel import AlertsPanel

from collectors.cpu_collector import CpuCollector
from collectors.gpu_collector import GpuCollector

# ── Цветовая схема NVIDIA
CLR_BG = "#0a0a0a"  # Основной фон
CLR_PANEL = "#111111"  # Фон панелей
CLR_GREEN = "#76b900"  # Фирменный зелёный NVIDIA
CLR_DKGREEN = "#4a7a00"  # Тёмно-зелёный для акцентов
CLR_TEXT = "#e0e0e0"  # Основной текст
CLR_SUBTEXT = "#888888"  # Второстепенный текст
CLR_BORDER = "#2a2a2a"  # Границы элементов
FONT_MAIN = ("Segoe UI", 10)
FONT_TITLE = ("Segoe UI", 11, "bold")
FONT_MONO = ("Consolas", 10)


class MainWindow(tk.Frame):
    """Главный фрейм приложения — объединяет все панели."""

    # Интервал обновления данных в миллисекундах
    UPDATE_INTERVAL = 1000

    def __init__(self, parent):
        super().__init__(parent, bg=CLR_BG)

        # Создаём коллекторы данных
        self.cpu = CpuCollector()
        self.gpu = GpuCollector()

        # Строим интерфейс и меню
        self._build_menu(parent)
        self._build_header()
        self._build_ui()
        self._build_statusbar()

        # Запускаем цикл автообновления данных
        self._start_update_loop()

        # Привязываем закрытие окна к корректному завершению NVML
        parent.protocol("WM_DELETE_WINDOW", lambda: self._on_close(parent))

    def _build_menu(self, parent):
        """Создаёт меню приложения с пунктами экспорта."""

        menubar = tk.Menu(parent, bg=CLR_PANEL, fg=CLR_TEXT,
                          activebackground=CLR_GREEN, activeforeground="#000")

        # Меню "Файл"
        file_menu = tk.Menu(menubar, tearoff=0, bg=CLR_PANEL, fg=CLR_TEXT,
                            activebackground=CLR_GREEN, activeforeground="#000")
        file_menu.add_command(label="Выход",
                              command=lambda: self._on_close(parent))
        menubar.add_cascade(label="Файл", menu=file_menu)
        parent.config(menu=menubar)

    def _build_header(self):
        """Создаёт верхнюю шапку с названием и именем GPU."""

        header = tk.Frame(self, bg=CLR_DKGREEN, height=40)
        header.pack(fill="x")
        header.pack_propagate(False)

        # Логотип-плашка NVIDIA
        logo = tk.Label(header, text="  NV  ", bg=CLR_GREEN,
                        fg="#000", font=("Segoe UI", 10, "bold"))
        logo.pack(side="left", padx=(8, 0), pady=6)

        # Название приложения
        tk.Label(header, text="  Мониторинг CPU / GPU",
                 bg=CLR_DKGREEN, fg="#ffffff",
                 font=FONT_TITLE).pack(side="left")

        # Название GPU справа
        gpu_name = self.gpu.get_name()
        tk.Label(header, text=f"🎮 {gpu_name}",
                 bg=CLR_DKGREEN, fg=CLR_TEXT,
                 font=FONT_MAIN).pack(side="right", padx=12)

    def _build_ui(self):
        """Создаёт основную раскладку: графики слева, предупреждения справа."""

        # Горизонтальный разделитель
        paned = ttk.PanedWindow(self, orient="horizontal")
        paned.pack(fill="both", expand=True)

        # Панель графиков (основная область)
        self.charts = ChartsPanel(paned, self.cpu, self.gpu)

        # Панель предупреждений (справа)
        self.alerts = AlertsPanel(paned)

        paned.add(self.charts, weight=4)
        paned.add(self.alerts, weight=1)

    def _build_statusbar(self):
        """Создаёт статусную строку внизу окна."""

        self.status_var = tk.StringVar(value="● Мониторинг запущен")
        bar = tk.Label(self, textvariable=self.status_var,
                       bg=CLR_DKGREEN, fg="#000",
                       font=("Segoe UI", 9, "bold"),
                       anchor="w", padx=10)
        bar.pack(side="bottom", fill="x")

    def _start_update_loop(self):
        """Запускает цикл обновления данных каждую секунду."""

        self._update()

    def _update(self):
        """Основной цикл: собирает данные и обновляет интерфейс."""

        # Обновляем историю показателей
        self.cpu.update_history()
        self.gpu.update_history()

        # Собираем текущие показатели
        cpu_load = self.cpu.get_load_per_core()
        cpu_temp = self.cpu.get_temperature()
        cpu_freq = self.cpu.get_frequency()
        gpu_load = self.gpu.get_load()
        gpu_temp = self.gpu.get_temperature()
        gpu_vram = self.gpu.get_vram()
        cpu_hist = self.cpu.get_history()
        gpu_hist = self.gpu.get_history()

        # Передаём данные в панель графиков
        self.charts.update_data(
            cpu_load, cpu_temp, cpu_freq,
            gpu_load, gpu_temp, gpu_vram,
            cpu_hist, gpu_hist
        )

        # Проверяем пороговые значения и выводим предупреждения
        self.alerts.check_thresholds(cpu_load, cpu_temp, gpu_load, gpu_temp, gpu_vram)

        # Повторяем через UPDATE_INTERVAL миллисекунд
        self.after(self.UPDATE_INTERVAL, self._update)

    def _on_close(self, parent):
        """Корректно завершает работу: выгружает NVML и закрывает окно."""

        self.gpu.shutdown()
        parent.destroy()