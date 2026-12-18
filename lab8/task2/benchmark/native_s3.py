import random
import boto3
from botocore.config import Config
from base import BenchmarkBase, BenchmarkResult

class BenchmarkNativeSeqW(BenchmarkBase):
    def __init__(self, name: str, quantity: int = 100):
        super().__init__(name, f'results/{name}.json')
        self.filenames = []                         # Массив, где будут храниться имена для временных файлов
        self.quantity = quantity                    # Количество тестовых файлов
        self.currebt_file_index = -1

        self.bucket = "benchmark"
        self.client = None

    def setup(self):

        self.client = boto3.client(
            "s3",
            endpoint_url="http://localhost:9000",           # Адрес MinIO в Docker
            aws_access_key_id="minioadmin",                 # Логин
            aws_secret_access_key="minioadmin123",          # Пароль
            region_name="us-east-1",
            config=Config(s3={"addressing_style": "path"})  # Важно для локального MinIO (path-style URL)
        )

        base_filename = 'bench_native_'
        filename = ''

        self.size = 1024*1024
        self.data = b"0" * self.size

        # Создаем файлы без заполнения
        for i in range(self.quantity):
            filename = base_filename + f'{i}.bin'
            self.filenames.append(filename)

    def run_iteration(self) -> float:
        try:
            '''Выполнение одной итерации, возвращает байты'''
            self.currebt_file_index += 1
            
            # Создаем файл в корзине и тут же его заполняем некоторыми данными
            self.client.put_object(
                Bucket=self.bucket,
                Key=self.filenames[self.currebt_file_index],
                Body=self.data
            )
            return self.size
        
        except IndexError as ex:
            return 0

    def cleanup(self):
        '''Очистка после теста'''
        # Удаляем файлы после бенчмарка
        for i in range(self.quantity):
            filename = self.filenames[i]
            
            self.client.delete_object(
                Bucket=self.bucket,
                Key=filename
            )

        self.filenames = []
        self.currebt_file_index = -1


class BenchmarkNativeSeqR(BenchmarkBase):
    def __init__(self, name: str, quantity: int = 100):
        super().__init__(name, f'results/{name}.json')
        self.filenames = []                         # Массив, где будут храниться имена для временных файлов
        self.quantity = quantity                    # Количество тестовых файлов
        self.currebt_file_index = -1

        self.bucket = "benchmark"
        self.client = None

    def setup(self):
        self.client = boto3.client(
            "s3",
            endpoint_url="http://localhost:9000",
            aws_access_key_id="minioadmin",
            aws_secret_access_key="minioadmin123",
            region_name="us-east-1",
            config=Config(s3={"addressing_style": "path"})
        )

        base_filename = 'bench_native_'
        filename = ''

        self.size = 1024*1024
        self.data = b"0" * self.size

        # Создаем файлы и сразу заполняем их
        for i in range(self.quantity):
            filename = base_filename + f'{i}.bin'
            self.filenames.append(filename)

            self.client.put_object(
                Bucket=self.bucket,
                Key=filename,
                Body=self.data
            )
        
    def run_iteration(self) -> float:
        try:
            '''Выполнение одной итерации, возвращает байты'''
            self.currebt_file_index += 1

            response = self.client.get_object(
                Bucket=self.bucket,
                Key=self.filenames[self.currebt_file_index]
            )

            content = response["Body"].read()
            return len(content)
        
        except IndexError as ex:
            return 0

    def cleanup(self):
        '''Очистка после теста'''
        for i in range(self.quantity):
            filename = self.filenames[i]
            
            self.client.delete_object(
                Bucket=self.bucket,
                Key=filename
            )

        self.filenames = []
        self.currebt_file_index = -1


class BenchmarkNativeRandomI(BenchmarkBase):
    def __init__(self, name: str, blocks: int):
        super().__init__(name, f'results/{name}.json')
        self.filename =  "bench_native_random_i"         # Имя большого файла
        self.blocks = blocks

        self.bucket = "benchmark"
        self.client = None

    def setup(self):
        self.client = boto3.client(
            "s3",
            endpoint_url="http://localhost:9000",
            aws_access_key_id="minioadmin",
            aws_secret_access_key="minioadmin123",
            region_name="us-east-1",
            config=Config(s3={"addressing_style": "path"})
        )

        self.size = self.blocks*1024*4

        self.data_size = 1024*4
        self.data = b"0" * self.data_size

        self.first_data = b"0" * self.size
        
        # Создаем файл на 4 Мб и сразу заполняем его
        self.client.put_object(
            Bucket=self.bucket,
            Key=self.filename,
            Body=self.first_data
        )

    def run_iteration(self) -> float:
        try:
            # '''Выполнение одной итерации, возвращает байты'''
            # offset = random.randint(0, self.blocks-1) * 1024
            # byte_range = f"bytes={offset}-{offset + self.data_size - 1}"

            # self.client.put_object(
            #     Bucket="benchmark",
            #     Key=self.filename,
            #     Body=self.data,
            #     Range=byte_range
            # )
            return 0

            return self.data_size
        
        except IndexError as ex:
            return 0

    def cleanup(self):
        self.client.delete_object(
            Bucket=self.bucket,
            Key=self.filename
        ) 

        self.filename = ""


class BenchmarkNativeRandomO(BenchmarkBase):
    def __init__(self, name: str, blocks: int):
        super().__init__(name, f'results/{name}.json')
        self.filename =  "bench_native_random_i"         # Имя большого файла
        self.blocks = blocks

        self.bucket = "benchmark"
        self.client = None

    def setup(self):
        self.client = boto3.client(
            "s3",
            endpoint_url="http://localhost:9000",
            aws_access_key_id="minioadmin",
            aws_secret_access_key="minioadmin123",
            region_name="us-east-1",
            config=Config(s3={"addressing_style": "path"})
        )

        self.size = self.blocks*1024*4

        self.data_size = 1024*4
        self.data = b"0" * self.data_size

        self.first_data = b"0" * self.size
        
        # Создаем файл на 4 Мб и сразу заполняем его
        self.client.put_object(
            Bucket=self.bucket,
            Key=self.filename,
            Body=self.first_data
        )

    def run_iteration(self) -> float:
        try:
            '''Выполнение одной итерации, возвращает байты'''
            offset = random.randint(0, self.blocks-1) * self.data_size
            byte_range = f"bytes={offset}-{offset + self.data_size - 1}"

            response = self.client.get_object(
                Bucket="benchmark",
                Key=self.filename,
                Range=byte_range
            )
            chunk = response["Body"].read()
            return len(chunk)
        
        except IndexError as ex:
            return 0

    def cleanup(self):
        self.client.delete_object(
            Bucket=self.bucket,
            Key=self.filename
        ) 

        self.filename = ""


class BenchmarkNativeSmallFile(BenchmarkBase):
    def __init__(self, name: str, quantity: int = 100):
        super().__init__(name, f'results/{name}.json')
        self.filenames = []                         # Массив, где будут храниться имена для временных файлов
        self.quantity = quantity                    # Количество тестовых файлов
        self.currebt_file_index = -1

        self.bucket = "benchmark"
        self.client = None

    def setup(self):

        self.client = boto3.client(
            "s3",
            endpoint_url="http://localhost:9000",           # Адрес MinIO в Docker
            aws_access_key_id="minioadmin",                 # Логин
            aws_secret_access_key="minioadmin123",          # Пароль
            region_name="us-east-1",
            config=Config(s3={"addressing_style": "path"})  # Важно для локального MinIO (path-style URL)
        )

        base_filename = 'bench_native_'
        filename = ''

        # Создаем файлы без заполнения
        for i in range(self.quantity):
            filename = base_filename + f'{i}.bin'
            self.filenames.append(filename)

    def run_iteration(self) -> float:
        try:
            '''Выполнение одной итерации, возвращает байты'''
            self.currebt_file_index += 1
            
            # Создаем файл в корзине и тут же его заполняем некоторыми данными
            self.size = 1024*4
            self.data = b"0" * self.size

            self.client.put_object(
                Bucket=self.bucket,
                Key=self.filenames[self.currebt_file_index],
                Body=self.data
            )
            return self.size
        
        except IndexError as ex:
            return 0

    def cleanup(self):
        '''Очистка после теста'''
        # Удаляем файлы после бенчмарка
        for i in range(self.quantity):
            filename = self.filenames[i]
            
            self.client.delete_object(
                Bucket=self.bucket,
                Key=filename
            )

        self.filenames = []
        self.currebt_file_index = -1


class BenchmarkNativeMetadataOps(BenchmarkBase):
    def __init__(self, name: str, quantity: int = 100):
        super().__init__(name, f'results/{name}.json')
        self.filenames = []                         # Массив, где будут храниться имена для временных файлов
        self.quantity = quantity                    # Количество тестовых файлов
        self.currebt_file_index = -1

        self.bucket = "benchmark"
        self.client = None

    def setup(self):

        self.client = boto3.client(
            "s3",
            endpoint_url="http://localhost:9000",           # Адрес MinIO в Docker
            aws_access_key_id="minioadmin",                 # Логин
            aws_secret_access_key="minioadmin123",          # Пароль
            region_name="us-east-1",
            config=Config(s3={"addressing_style": "path"})  # Важно для локального MinIO (path-style URL)
        )

        base_filename = 'bench_native_'
        filename = ''

        # Создаем файлы без заполнения
        for i in range(self.quantity):
            filename = base_filename + f'{i}.bin'
            self.filenames.append(filename)

    def run_iteration(self) -> float:
        try:
            '''Выполнение одной итерации, возвращает байты'''
            self.currebt_file_index += 1
            
            # create
            self.client.put_object(
                Bucket=self.bucket,
                Key=self.filenames[self.currebt_file_index],
                Body=b"0"
            )

            # stat
            meta = self.client.head_object(
                Bucket=self.bucket,
                Key=self.filenames[self.currebt_file_index]
            )

            # delete
            self.client.delete_object(
                Bucket=self.bucket,
                Key=self.filenames[self.currebt_file_index]
            )

            return 1
        
        except IndexError as ex:
            return 0

    def cleanup(self):
        '''Очистка после теста'''
        self.filenames = []
        self.currebt_file_index = -1