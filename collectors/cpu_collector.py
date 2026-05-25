#  Сбор данных о процессоре: ядра, частота, температура
#  Использует:  psutil

import psutil
import threading


class CpuCollector:
    """Собирает данные о CPU в реальном времени."""

    def __init__(self):
        # Хранилище истории нагрузки по каждому ядру
        self.history = {}

        # Максимальное количество точек в истории (60 секунд)
        self.max_history = 60

        # Блокировка для безопасного доступа из разных потоков
        self._lock = threading.Lock()

        # Холостой вызов — первый cpu_percent всегда возвращает 0
        # Делаем его в __init__, чтобы последующие вызовы были точными
        psutil.cpu_percent(interval=None, percpu=True)

    def get_load_per_core(self):
        """Возвращает список нагрузки по каждому ядру CPU в процентах."""

        # percpu=True — отдельное значение для каждого логического ядра
        loads = psutil.cpu_percent(interval=None, percpu=True)
        return loads

    def get_frequency(self):
        """Возвращает текущую, минимальную и максимальную частоту CPU в МГц."""

        freq = psutil.cpu_freq()
        if freq:
            return {
                "current": round(freq.current, 0),
                "max":     round(freq.max, 0),
                "min":     round(freq.min, 0),
            }
        return {"current": 0, "max": 0, "min": 0}

    def get_temperature(self):
        """Возвращает температуру CPU через psutil (без OpenHardwareMonitor).
                Если датчики недоступны (Windows без драйвера) — возвращает None.
        """

        try:
            # Получаем все доступные температурные датчики системы
            temps = psutil.sensors_temperatures()

            if not temps:
                # На Windows psutil часто не возвращает датчики — это нормально
                return None

            # Ключевые слова для поиска датчика CPU
            cpu_keys = ["cpu", "core", "k10temp", "coretemp", "acpitz"]

            for key in temps:
                # Ищем совпадение ключа датчика с известными названиями
                if any(ck in key.lower() for ck in cpu_keys):
                    entries = temps[key]
                    if entries:
                        # Берём первый доступный датчик и возвращаем его значение
                        return round(entries[0].current, 1)

        except Exception:
            # Любая ошибка — возвращаем None, программа не падает
            pass

        # Датчик не найден — вернём None (в UI отобразится как N/A)
        return None

    def update_history(self):
        """Обновляет историю нагрузки по ядрам (вызывается каждую секунду)."""

        loads = self.get_load_per_core()
        with self._lock:
            for i, load in enumerate(loads):
                key = f"core_{i}"
                if key not in self.history:
                    self.history[key] = []
                self.history[key].append(load)

                # Ограничиваем длину истории до max_history точек
                if len(self.history[key]) > self.max_history:
                    self.history[key].pop(0)

    def get_history(self):
        """Возвращает копию истории нагрузки (потокобезопасно)."""

        with self._lock:
            return dict(self.history)

    def get_core_count(self):
        """Возвращает количество физических и логических ядер CPU."""

        return {
            "physical": psutil.cpu_count(logical=False),
            "logical":  psutil.cpu_count(logical=True),
        }