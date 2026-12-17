from filesystem import BenchmarkFsSequentialWrite, BenchmarkFsSequentialRead
import visualize

END = "end"

def craft_bars(result_json_s3fs, result_json_goofys, bench_method):
        # !!! ОБЯЗАТЕЛЬНО 3 АРГУМЕНТ ЗАМЕНИТЬ НА native !!!
        results = {
            f'{BnchMrkFSs3fs.name}': result_json_s3fs,
            f'{BnchMrkFSgoofys.name}': result_json_goofys,
            f'{BnchMrkFSgoofys.name}': result_json_goofys,
        }

        visualize.plot_throughput_comparison(results, 'bar throughput ' + bench_method)

        # Cравнение latency с перцентилями
        visualize.plot_latency_percentiles(results, 'latency percentiles сomparison ' + bench_method)

print("""1. Sequential Write
2. Sequential Read
3. Random I/O
4. Small Files
5. Metadata Ops
""")
print("Выберите пункт меню: ", end='')
choise = input()

match choise:
    case "1":
        BnchMrkFSs3fs = BenchmarkFsSequentialWrite("s3fs", "s3fs", 100)
        BnchMrkFSgoofys = BenchmarkFsSequentialWrite("goofys", "goofys", 100)

        res1 = BnchMrkFSs3fs.run()
        res2 = BnchMrkFSgoofys.run()

        BnchMrkFSs3fs.save_json(res1)
        BnchMrkFSgoofys.save_json(res2)

        # Визуализируем данные
        result_json_s3fs = BnchMrkFSs3fs.read_json()
        result_json_goofys = BnchMrkFSgoofys.read_json()

        craft_bars(result_json_s3fs, result_json_goofys, "SeqW")

    case "2":
        BnchMrkFSs3fs = BenchmarkFsSequentialRead("s3fs", "s3fs", 100)
        BnchMrkFSgoofys = BenchmarkFsSequentialRead("goofys", "goofys", 100)

        res1 = BnchMrkFSs3fs.run()
        res2 = BnchMrkFSgoofys.run()

        BnchMrkFSs3fs.save_json(res1)
        BnchMrkFSgoofys.save_json(res2)

        # Визуализируем данные
        result_json_s3fs = BnchMrkFSs3fs.read_json()
        result_json_goofys = BnchMrkFSgoofys.read_json()

        craft_bars(result_json_s3fs, result_json_goofys, "SeqR")