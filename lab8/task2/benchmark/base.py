import time
import os
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict
from typing import List
import statistics

@dataclass
class BenchmarkResult:
    name: str
    throughput_mbps: float  # Пропусканая способность (Мбайт/с)
    iops: float             # Количество операций ввода-вывода в секунду 
    latency_avg_ms: float   # Задержка
    latency_p95_ms: float
    latency_p99_ms: float
    errors: int

    def __str__(self):
        return f'{self.name} {{throughput_mbps:{self.throughput_mbps} | iops:{self.iops} | latency_avg_ms:{self.latency_avg_ms} | latency_p95_ms:{self.latency_p95_ms} | latency_p99_ms:{self.latency_p99_ms}}}'

 # Абстрактный класс бенчмарка
class BenchmarkBase(ABC):
    def __init__(self, name: str, json_name : str):
        self.name = name
        self.json_name = json_name
        self.latencies: List[float] = []

    @abstractmethod
    def setup(self):
        '''Подготовка перед тестом'''
        pass

    @abstractmethod
    def run_iteration(self) -> float:
        '''Выполнение одной итерации, возвращает байты'''
        pass

    @abstractmethod
    def cleanup(self):
        '''Очистка после теста'''
        pass

    def run(self, iterations: int = 100) -> BenchmarkResult:
        '''Запуск бенчмарка'''
        self.setup()
        total_bytes = 0
        self.latencies = []

        for _ in range(iterations):
            start = time.perf_counter()                 # Активируем таймер
            bytes_processed = self.run_iteration()
            elapsed = time.perf_counter() - start       # Скидываем таймер и вычисляем общее время

            self.latencies.append(elapsed * 1000)       # Переводим задержку в мс и закидываем в массив задержек
            total_bytes += bytes_processed

        self.cleanup()
        return self._calculate_results(total_bytes)

    def _calculate_results(self, total_bytes: float, errors: int = 0) -> BenchmarkResult:
        '''Вычисляет итоговые метрики на основе списка задержек и объема данных'''
        if not self.latencies:
            return BenchmarkResult(
                name=self.name,
                throughput_mbps=0.0,
                iops=0.0,
                latency_avg_ms=0.0,
                latency_p95_ms=0.0,
                latency_p99_ms=0.0,
                errors=errors
            )

        # Общее время всех итераций в секундах
        total_time_sec = sum(self.latencies) / 1000.0
        num_ops = len(self.latencies)

        total_mb = total_bytes / (1024 * 1024)

        throughput_mbps = 0.0
        iops = 0.0

        if total_time_sec > 0:
            throughput_mbps = total_mb / total_time_sec
            iops = num_ops / total_time_sec

        # Средняя задержка
        latency_avg_ms = statistics.mean(self.latencies)

        # Перцентили (p95 и p99)
        if num_ops >= 2:
            # Разбиваем выборку на n равных интервалов
            quantiles = statistics.quantiles(self.latencies, n=self.quantity)
            latency_p95_ms = quantiles[94]  # индекс 94 соответствует 95-му перцентилю
            latency_p99_ms = quantiles[98]  # индекс 98 соответствует 99-му перцентилю
        else:
            # Если итерация была всего одна, все задержки равны ей
            latency_p95_ms = self.latencies[0]
            latency_p99_ms = self.latencies[0]

        return BenchmarkResult(
            name=self.name,
            throughput_mbps=round(throughput_mbps, 2),
            iops=round(iops, 2),
            latency_avg_ms=round(latency_avg_ms, 2),
            latency_p95_ms=round(latency_p95_ms, 2),
            latency_p99_ms=round(latency_p99_ms, 2),
            errors=errors
        )

    def save_json(self, result: BenchmarkResult):
        # Превращаем объект BenchmarkResult в обычный словарь
        data = asdict(result)
        
        with open(self.json_name, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
    
    def read_json(self) -> dict:
        with open(self.json_name, "r", encoding="utf-8") as f:
            return json.load(f)
            