import os
import subprocess
import json
from base import BenchmarkBase, BenchmarkResult

class BenchmarkFsSequentialWrite(BenchmarkBase):
    def __init__(self, name: str, method: str, quantity: int = 100):
        super().__init__(name, f'results/{method}.json')
        self.base_dir = '/mnt/' + method + '/'      # Либо /mnt/s3fs/, либо /mnt/goofys/
        self.filenames = []                         # Массив, где будут храниться имена для временных файлов
        self.quantity = quantity                    # Количество тестовых файлов
        self.currebt_file_index = -1

    def setup(self):
        base_filename = 'bnchmrk_file_fs_'
        filename = ''

        # Создаем файлы без заполнения
        for i in range(self.quantity):
            filename = base_filename + f'{i}.bin'
            self.filenames.append(filename)

        os.sync()
        subprocess.run(
            ["sudo", "sh", "-c", "echo 3 > /proc/sys/vm/drop_caches"],
            check=True
        )
        

    def run_iteration(self) -> float:
        try:
            '''Выполнение одной итерации, возвращает байты'''
            self.currebt_file_index += 1
            size = 1024*1024

            # Заполням файл мусорными данными (1 Мб)
            data = os.urandom(size)

            with open(self.filenames[self.currebt_file_index], "wb") as f:
                f.write(data)
            return size
        
        except IndexError as ex:
            return 0

    def cleanup(self):
        '''Очистка после теста'''
        # Удаляем файлы после бенчмарка
        for i in range(self.quantity):
            filename = self.filenames[i]
            
            if os.path.exists(filename):
                os.remove(filename)

        self.filenames = []
        self.currebt_file_index = -1


class BenchmarkFsSequentialRead(BenchmarkBase):
    def __init__(self, name: str, method: str, quantity: int = 100):
        super().__init__(name, f'results/{method}.json')
        self.base_dir = '/mnt/' + method + '/'      # Либо /mnt/s3fs/, либо /mnt/goofys/
        self.filenames = []                         # Массив, где будут храниться имена для временных файлов
        self.quantity = quantity                    # Количество тестовых файлов
        self.currebt_file_index = -1

    def setup(self):
        base_filename = 'bnchmrk_file_fs_'
        filename = ''
        size = 1024*1024

        # Создаем файлы и сразу заполняем их
        for i in range(self.quantity):
            filename = base_filename + f'{i}.bin'
            self.filenames.append(filename)
            data = os.urandom(size)

            with open(filename, "wb") as f:
                f.write(data)
        
        os.sync()
        subprocess.run(
            ["sudo", "sh", "-c", "echo 3 > /proc/sys/vm/drop_caches"],
            check=True
        )
        

    def run_iteration(self) -> float:
        try:
            '''Выполнение одной итерации, возвращает байты'''
            self.currebt_file_index += 1

            # Читаем данные
            with open(self.filenames[self.currebt_file_index], "rb") as f:
                return len(f.read())
        
        except IndexError as ex:
            return 0

    def cleanup(self):
        '''Очистка после теста'''
        # Удаляем файлы после бенчмарка
        for i in range(self.quantity):
            filename = self.filenames[i]
            
            if os.path.exists(filename):
                os.remove(filename)

        self.filenames = []
        self.currebt_file_index = -1
