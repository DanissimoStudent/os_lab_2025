import os
import subprocess
import json
import random
from base import BenchmarkBase, BenchmarkResult

class BenchmarkFsSequentialWrite(BenchmarkBase):
    def __init__(self, name: str, method: str, quantity: int = 100):
        super().__init__(name, f'results/{method}.json')
        self.base_dir = '/mnt/' + method + '/'      # Либо /mnt/s3fs/, либо /mnt/goofys/
        self.filenames = []                         # Массив, где будут храниться имена для временных файлов
        self.quantity = quantity                    # Количество тестовых файлов
        self.currebt_file_index = -1

    def setup(self):
        base_filename = self.base_dir + 'bnchmrk_file_fs_'
        filename = ''

        self.size = 1024*1024
        self.data = os.urandom(self.size)

        # Создаем файлы без заполнения
        for i in range(self.quantity):
            filename = base_filename + f'{i}.bin'
            self.filenames.append(filename)

            # with open(filename, "wb") as f:
            #     pass

        os.sync()
        subprocess.run(
            ["sudo", "sh", "-c", "echo 3 > /proc/sys/vm/drop_caches"],
            check=True
        )
        

    def run_iteration(self) -> float:
        try:
            '''Выполнение одной итерации, возвращает байты'''
            self.currebt_file_index += 1
            

            # Заполням файл мусорными данными (1 Мб)
            with open(self.filenames[self.currebt_file_index], "wb") as f:
                f.write(self.data)
                os.fsync(f.fileno())
            return self.size
        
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
        base_filename =  self.base_dir + 'bnchmrk_file_fs_'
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


class BenchmarkFsRandomInput(BenchmarkBase):
    def __init__(self, name: str, method: str, blocks: int):
        super().__init__(name, f'results/{method}.json')
        self.base_dir = '/mnt/' + method + '/'                                  # Либо /mnt/s3fs/, либо /mnt/goofys/
        self.filename =  self.base_dir + "bnchmrk_file_fs_random_input"         # Имя большого файла
        self.blocks = blocks

    def setup(self):
        size = self.blocks*1024*4

        self.data_size = 1024*4
        self.data = os.urandom(self.data_size)

        # Создаем файл на k Мб и сразу заполняем его
        self.magic = os.urandom(size)
        with open(self.filename, "wb") as f:
            f.write(self.magic)

    def run_iteration(self) -> float:
        try:
            '''Выполнение одной итерации, возвращает байты'''
            if (self.name == "goofys"):
                return 0

            # Записываем новый блок данных 4 Кб в случайное место (т.е. меняем содержимое файла)
            with open(self.filename, "wb") as f:
                f.seek(random.randint(0, self.blocks-1) * 1024)
                f.write(self.data)

                f.flush()
                try:
                    os.fsync(f.fileno())
                except OSError:
                    pass

            return self.data_size
        
        except IndexError as ex:
            return 0

    def cleanup(self):
        '''Очистка после теста'''
        # Удаляем файл после бенчмарка
        if os.path.exists(self.filename):
            os.remove(self.filename)

        self.filename = ""
    
    def return_blocks():
        return self.blocks


class BenchmarkFsRandomOutput(BenchmarkBase):
    def __init__(self, name: str, method: str, blocks):
        super().__init__(name, f'results/{method}.json')
        self.base_dir = '/mnt/' + method + '/'                  # Либо /mnt/s3fs/, либо /mnt/goofys/
        self.filename =  self.base_dir + "bnchmrk_file_fs_random_output"         # Имя большого файла
        self.blocks = blocks

    def setup(self):
        size = self.blocks*1024*4

        # Создаем файл и сразу заполняем его
        data = os.urandom(size)

        with open(self.filename, "wb") as f:
            f.write(data)
        
        os.sync()
        subprocess.run(
            ["sudo", "sh", "-c", "echo 3 > /proc/sys/vm/drop_caches"],
            check=True
        )
        

    def run_iteration(self) -> float:
        try:
            '''Выполнение одной итерации, возвращает байты'''
            read_size = 1024*4

            # Записываем данные в случайное место блоками по 4 Кб
            with open(self.filename, "rb") as f:
                f.seek(random.randint(0, self.blocks) * 1024)
                l = len(f.read(read_size))

                f.flush()
                try:
                    os.fsync(f.fileno())
                except OSError:
                    pass
                return l
        
        except IndexError as ex:
            return 0

    def cleanup(self):
        '''Очистка после теста'''
        # Удаляем файл после бенчмарка
        if os.path.exists(self.filename):
            os.remove(self.filename)

        self.filename = ""

    def return_blocks():
        return self.blocks


class BenchmarkFsSmallFiles(BenchmarkBase):
    def __init__(self, name: str, method: str, quantity: int = 100):
        super().__init__(name, f'results/{method}.json')
        self.base_dir = '/mnt/' + method + '/'      # Либо /mnt/s3fs/, либо /mnt/goofys/
        self.filenames = []                         # Массив, где будут храниться имена для временных файлов
        self.quantity = quantity                    # Количество тестовых файлов
        self.currebt_file_index = -1

    def setup(self):
        base_filename =  self.base_dir + 'bnchmrk_file_fs_'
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

            data_size = 1024*4
            data = os.urandom(data_size)

            with open(self.filenames[self.currebt_file_index], "wb") as f:
                f.write(data)
            return data_size
        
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


class BenchmarkFsMetadataOps(BenchmarkBase):
    def __init__(self, name: str, method: str, quantity: int = 100):
        super().__init__(name, f'results/{method}.json')
        self.base_dir = '/mnt/' + method + '/'      # Либо /mnt/s3fs/, либо /mnt/goofys/
        self.filenames = []                         # Массив, где будут храниться имена для временных файлов
        self.quantity = quantity                    # Количество тестовых файлов
        self.currebt_file_index = -1

    def setup(self):
        base_filename =  self.base_dir + 'bnchmrk_file_fs_'
        filename = ''


        # Создаем файлы без заполнения
        for i in range(self.quantity):
            filename = base_filename + f'{i}.bin'
            self.filenames.append(filename)

    def run_iteration(self) -> float:
        try:
            '''Выполнение одной итерации, возвращает байты'''
            self.currebt_file_index += 1
            filename = self.filenames[self.currebt_file_index]

            # create
            with open(filename, "wb") as f:
                f.write(os.urandom(1))
                f.flush()
                try:
                    os.fsync(f.fileno())
                except OSError:
                    pass

            # stat - получение метаданных файла (размер, время модификации, права доступа)
            os.stat(filename)

            # delete
            os.remove(filename)

            return 1
        
        except IndexError as ex:
            return 0

    def cleanup(self):
        '''Очистка после теста'''
        self.filenames = []
        self.currebt_file_index = -1