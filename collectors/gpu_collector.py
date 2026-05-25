#  Сбор данных о видеокарте NVIDIA через NVML
#  Использует: nvidia-ml-py

import pynvml
import threading


class GpuCollector:
    """Собирает данные о GPU NVIDIA в реальном времени через NVML."""

    def __init__(self):
        # Флаг доступности NVIDIA GPU на данном компьютере
        self.available = False

        # История загрузки GPU для графика
        self.history_load = []
        self.history_vram = []
        self.max_history  = 60

        # Блокировка потока
        self._lock = threading.Lock()

        # Пытаемся инициализировать NVML
        self._init_nvml()

    def _init_nvml(self):
        """Инициализирует библиотеку NVML для работы с GPU."""

        try:
            pynvml.nvmlInit()

            # Получаем дескриптор первой видеокарты (индекс 0)
            self._handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            self.available = True

        except Exception:
            # NVIDIA GPU не найдена или драйвер не установлен
            self.available = False

    def get_name(self):
        """Возвращает название видеокарты."""

        if not self.available:
            return "GPU NVIDIA не обнаружен"
        try:
            # В новых версиях nvidia-ml-py decode не нужен — возвращается str
            name = pynvml.nvmlDeviceGetName(self._handle)
            if isinstance(name, bytes):
                # Для совместимости со старыми версиями
                name = name.decode("utf-8")
            return name
        except:
            return "Неизвестно"

    def get_load(self):
        """Возвращает текущую загрузку GPU в процентах."""

        if not self.available:
            return 0
        try:
            util = pynvml.nvmlDeviceGetUtilizationRates(self._handle)
            return util.gpu
        except:
            return 0

    def get_vram(self):
        """Возвращает данные о видеопамяти (используется / всего) в МБ."""

        if not self.available:
            return {"used": 0, "total": 0, "percent": 0}
        try:
            mem = pynvml.nvmlDeviceGetMemoryInfo(self._handle)
            used_mb  = mem.used  // (1024 ** 2)
            total_mb = mem.total // (1024 ** 2)
            percent  = round(mem.used / mem.total * 100, 1) if mem.total else 0
            return {"used": used_mb, "total": total_mb, "percent": percent}
        except:
            return {"used": 0, "total": 0, "percent": 0}

    def get_temperature(self):
        """Возвращает температуру GPU в градусах Цельсия."""

        if not self.available:
            return 0
        try:
            return pynvml.nvmlDeviceGetTemperature(
                self._handle, pynvml.NVML_TEMPERATURE_GPU
            )
        except:
            return 0

    def update_history(self):
        """Обновляет историю загрузки GPU и VRAM."""

        load = self.get_load()
        vram = self.get_vram()

        with self._lock:
            self.history_load.append(load)
            self.history_vram.append(vram["percent"])

            # Ограничиваем историю
            if len(self.history_load) > self.max_history:
                self.history_load.pop(0)
                self.history_vram.pop(0)

    def get_history(self):
        """Возвращает историю загрузки GPU и VRAM."""

        with self._lock:
            return {
                "load": list(self.history_load),
                "vram": list(self.history_vram),
            }

    def shutdown(self):
        """Завершает работу с NVML при закрытии приложения."""

        if self.available:
            try:
                pynvml.nvmlShutdown()
            except:
                pass