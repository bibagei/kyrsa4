#  ui/charts_panel.py
#  Панель с графиками CPU и GPU в реальном времени
#  Использует: matplotlib, tkinter

import tkinter as tk
import matplotlib
matplotlib.use("TkAgg")   # Бэкенд для встраивания в tkinter
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Цветовая схема NVIDIA для графиков
CLR_BG      = "#0a0a0a"
CLR_PANEL   = "#111111"
CLR_GREEN   = "#76b900"
CLR_DKGREEN = "#4a7a00"
CLR_TEXT    = "#e0e0e0"
CLR_GRID    = "#1e1e1e"


class ChartsPanel(tk.Frame):
    """Панель с графиками нагрузки CPU по ядрам и GPU."""

    def __init__(self, parent, cpu_collector, gpu_collector):
        super().__init__(parent, bg=CLR_BG)

        # Сохраняем ссылки на коллекторы
        self.cpu = cpu_collector
        self.gpu = gpu_collector

        self._build_info_row()
        self._build_charts()

    def _build_info_row(self):
        """Создаёт верхнюю строку с текущими показателями."""

        row = tk.Frame(self, bg=CLR_PANEL, height=50)
        row.pack(fill="x", padx=4, pady=(4, 0))
        row.pack_propagate(False)

        # Переменные для динамического обновления значений
        self.var_cpu_load = tk.StringVar(value="CPU: ---%")
        self.var_cpu_temp = tk.StringVar(value="Темп: ---°C")
        self.var_cpu_freq = tk.StringVar(value="Частота: --- МГц")
        self.var_gpu_load = tk.StringVar(value="GPU: ---%")
        self.var_gpu_temp = tk.StringVar(value="Темп GPU: ---°C")
        self.var_gpu_vram = tk.StringVar(value="VRAM: ---/--- МБ")

        # Создаём карточки показателей
        cards = [
            ("🖥 CPU нагрузка", self.var_cpu_load),
            ("🌡 Темп. CPU",    self.var_cpu_temp),
            ("⚡ Частота CPU",  self.var_cpu_freq),
            ("🎮 GPU нагрузка", self.var_gpu_load),
            ("🌡 Темп. GPU",    self.var_gpu_temp),
            ("💾 VRAM",         self.var_gpu_vram),
        ]

        for label_text, var in cards:
            card = tk.Frame(row, bg="#1a1a1a",
                             highlightbackground=CLR_DKGREEN,
                             highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=3, pady=6)

            tk.Label(card, text=label_text, bg="#1a1a1a",
                     fg="#666", font=("Segoe UI", 8)).pack()
            tk.Label(card, textvariable=var, bg="#1a1a1a",
                     fg=CLR_GREEN, font=("Segoe UI", 10, "bold")).pack()

    def _build_charts(self):
        """Создаёт область с графиками matplotlib."""

        # Создаём фигуру с 3 графиками: ядра CPU, суммарный CPU, GPU
        self.fig, (self.ax_cores, self.ax_cpu, self.ax_gpu) = plt.subplots(
            3, 1, figsize=(8, 6)
        )

        # Применяем тёмный стиль ко всей фигуре
        self.fig.patch.set_facecolor(CLR_BG)
        self.fig.subplots_adjust(hspace=0.5, left=0.08, right=0.97,
                                 top=0.95, bottom=0.05)

        # Настраиваем стиль каждого графика
        for ax in [self.ax_cores, self.ax_cpu, self.ax_gpu]:
            self._style_axis(ax)

        self.ax_cores.set_title("Нагрузка по ядрам CPU (%)",
                               color=CLR_GREEN, fontsize=9)
        self.ax_cpu.set_title("Суммарная нагрузка CPU (%)",
                             color=CLR_GREEN, fontsize=9)
        self.ax_gpu.set_title("Нагрузка GPU и VRAM (%)",
                             color=CLR_GREEN, fontsize=9)

        # Встраиваем matplotlib-фигуру в tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=4, pady=4)

    def _style_axis(self, ax):
        """Применяет зелёно-чёрный стиль NVIDIA к одному графику."""

        ax.set_facecolor(CLR_PANEL)
        ax.tick_params(colors=CLR_TEXT, labelsize=7)
        ax.set_ylim(0, 100)
        ax.set_xlim(0, 60)
        ax.yaxis.label.set_color(CLR_TEXT)
        ax.xaxis.label.set_color(CLR_TEXT)
        ax.spines["bottom"].set_color(CLR_DKGREEN)
        ax.spines["top"].set_color(CLR_DKGREEN)
        ax.spines["left"].set_color(CLR_DKGREEN)
        ax.spines["right"].set_color(CLR_DKGREEN)
        ax.grid(True, color=CLR_GRID, linewidth=0.5)

    def update_data(self, cpu_load, cpu_temp, cpu_freq,
                    gpu_load, gpu_temp, gpu_vram,
                    cpu_hist, gpu_hist):
        """Обновляет все графики и текстовые показатели."""

        # Обновляем текстовые карточки
        avg_load = sum(cpu_load) / len(cpu_load) if cpu_load else 0
        self.var_cpu_load.set(f"{avg_load:.1f}%")
        self.var_cpu_temp.set(f"{cpu_temp}°C" if cpu_temp else "N/A")
        self.var_cpu_freq.set(f"{cpu_freq['current']:.0f} МГц")
        self.var_gpu_load.set(f"{gpu_load}%")
        self.var_gpu_temp.set(f"{gpu_temp}°C")
        self.var_gpu_vram.set(
            f"{gpu_vram['used']}/{gpu_vram['total']} МБ")

        # Очищаем графики перед перерисовкой
        self.ax_cores.cla()
        self.ax_cpu.cla()
        self.ax_gpu.cla()

        # Применяем стиль заново после очистки
        for ax in [self.ax_cores, self.ax_cpu, self.ax_gpu]:
            self._style_axis(ax)

        # График нагрузки по каждому ядру
        colors = ["#76b900", "#a0d020", "#50a000", "#c0e040",
                  "#309000", "#e0f060", "#208000", "#f0ff80"]
        for i, (key, values) in enumerate(cpu_hist.items()):
            color = colors[i % len(colors)]
            self.ax_cores.plot(values, color=color, linewidth=1,
                               label=f"Ядро {i}")
        self.ax_cores.set_title("Нагрузка по ядрам CPU (%)",
                               color=CLR_GREEN, fontsize=9)
        self.ax_cores.legend(loc="upper right", fontsize=6,
                            facecolor=CLR_PANEL, labelcolor=CLR_TEXT,
                            ncol=4)

        # График суммарной нагрузки CPU
        if cpu_hist:
            first_key = list(cpu_hist.keys())[0]
            length = len(cpu_hist[first_key])
            avg_history = []
            for i in range(length):
                vals = [cpu_hist[k][i] for k in cpu_hist if i < len(cpu_hist[k])]
                avg_history.append(sum(vals) / len(vals) if vals else 0)
            self.ax_cpu.fill_between(range(len(avg_history)),
                                     avg_history, color=CLR_GREEN, alpha=0.4)
            self.ax_cpu.plot(avg_history, color=CLR_GREEN, linewidth=1.5)
        self.ax_cpu.set_title("Суммарная нагрузка CPU (%)",
                             color=CLR_GREEN, fontsize=9)

        # График GPU и VRAM
        self.ax_gpu.plot(gpu_hist["load"], color="#76b900",
                        linewidth=1.5, label="GPU %")
        self.ax_gpu.fill_between(range(len(gpu_hist["load"])),
                                gpu_hist["load"], color="#76b900", alpha=0.3)
        self.ax_gpu.plot(gpu_hist["vram"], color="#a0ff20",
                        linewidth=1.5, label="VRAM %", linestyle="--")
        self.ax_gpu.set_title("Нагрузка GPU и VRAM (%)",
                             color=CLR_GREEN, fontsize=9)
        self.ax_gpu.legend(loc="upper right", fontsize=7,
                          facecolor=CLR_PANEL, labelcolor=CLR_TEXT)

        # Перерисовываем холст
        self.canvas.draw()