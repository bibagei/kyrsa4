#  ui/alerts_panel.py
#  Панель предупреждений при превышении пороговых значений

import tkinter as tk
from datetime import datetime

# Цветовая схема
CLR_BG     = "#0a0a0a"
CLR_PANEL  = "#111111"
CLR_GREEN  = "#76b900"
CLR_TEXT   = "#e0e0e0"
CLR_WARN   = "#ffcc00"   # Жёлтый — предупреждение
CLR_CRIT   = "#ff4444"   # Красный — критическое
CLR_OK     = "#76b900"   # Зелёный — норма

# Пороговые значения
THRESH_CPU_LOAD_WARN  = 80    # % нагрузки CPU — предупреждение
THRESH_CPU_LOAD_CRIT  = 95    # % нагрузки CPU — критическое
THRESH_CPU_TEMP_WARN  = 75    # °C температуры CPU — предупреждение
THRESH_CPU_TEMP_CRIT  = 90    # °C температуры CPU — критическое
THRESH_GPU_LOAD_WARN  = 85    # % нагрузки GPU — предупреждение
THRESH_GPU_LOAD_CRIT  = 98    # % нагрузки GPU — критическое
THRESH_GPU_TEMP_WARN  = 80    # °C температуры GPU — предупреждение
THRESH_GPU_TEMP_CRIT  = 90    # °C температуры GPU — критическое
THRESH_VRAM_WARN      = 80    # % заполнения VRAM — предупреждение
THRESH_VRAM_CRIT      = 95    # % заполнения VRAM — критическое


class AlertsPanel(tk.Frame):
    """Панель отображения предупреждений и уведомлений."""

    def __init__(self, parent):
        super().__init__(parent, bg=CLR_BG)

        self._build_ui()

    def _build_ui(self):
        """Создаёт заголовок и список предупреждений."""

        # Заголовок панели
        header = tk.Frame(self, bg="#1a1a00", height=32)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="⚠ Предупреждения",
                 bg="#1a1a00", fg=CLR_WARN,
                 font=("Segoe UI", 10, "bold")).pack(side="left", padx=8)

        # Кнопка очистки списка
        tk.Button(header, text="Очистить", bg="#2a2a00", fg=CLR_TEXT,
                  font=("Segoe UI", 8), relief="flat", bd=0,
                  command=self._clear).pack(side="right", padx=8)

        # Прокручиваемый список предупреждений
        frame = tk.Frame(self, bg=CLR_BG)
        frame.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side="right", fill="y")

        self.listbox = tk.Listbox(
            frame,
            bg=CLR_PANEL, fg=CLR_TEXT,
            font=("Segoe UI", 9),
            selectbackground="#2a4a00",
            yscrollcommand=scrollbar.set,
            bd=0, relief="flat"
        )
        self.listbox.pack(fill="both", expand=True)
        scrollbar.config(command=self.listbox.yview)

        # Счётчик предупреждений
        self.count_var = tk.StringVar(value="Нет предупреждений")
        tk.Label(self, textvariable=self.count_var,
                 bg=CLR_BG, fg="#555",
                 font=("Segoe UI", 8)).pack(pady=4)

    def check_thresholds(self, cpu_load, cpu_temp, gpu_load, gpu_temp, gpu_vram):
        """Проверяет показатели и добавляет предупреждения если нужно."""

        avg_cpu = sum(cpu_load) / len(cpu_load) if cpu_load else 0
        now     = datetime.now().strftime("%H:%M:%S")

        # Проверяем каждый показатель по порогам
        checks = [
            (avg_cpu,              THRESH_CPU_LOAD_CRIT, THRESH_CPU_LOAD_WARN,
             "CPU нагрузка", "%"),
            (cpu_temp or 0,       THRESH_CPU_TEMP_CRIT, THRESH_CPU_TEMP_WARN,
             "Температура CPU", "°C"),
            (gpu_load,             THRESH_GPU_LOAD_CRIT, THRESH_GPU_LOAD_WARN,
             "GPU нагрузка", "%"),
            (gpu_temp,             THRESH_GPU_TEMP_CRIT, THRESH_GPU_TEMP_WARN,
             "Температура GPU", "°C"),
            (gpu_vram["percent"], THRESH_VRAM_CRIT,     THRESH_VRAM_WARN,
             "VRAM", "%"),
        ]

        for value, crit, warn, name, unit in checks:
            if value >= crit:
                self._add(f"[{now}] 🔴 {name}: {value:.1f}{unit} — КРИТИЧНО!", CLR_CRIT)
            elif value >= warn:
                self._add(f"[{now}] 🟡 {name}: {value:.1f}{unit} — Высокое", CLR_WARN)

    def _add(self, text, color):
        """Добавляет новое предупреждение в список."""

        self.listbox.insert(tk.END, text)

        # Окрашиваем последнюю добавленную строку
        idx = self.listbox.size() - 1
        self.listbox.itemconfig(idx, fg=color)

        # Ограничиваем список 100 записями
        if self.listbox.size() > 100:
            self.listbox.delete(0)

        # Прокручиваем вниз к последней записи
        self.listbox.see(tk.END)
        self.count_var.set(f"Всего предупреждений: {self.listbox.size()}")

    def _clear(self):
        """Очищает список предупреждений."""

        self.listbox.delete(0, tk.END)
        self.count_var.set("Нет предупреждений")