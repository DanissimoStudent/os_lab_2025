from filesystem import BenchmarkFsSequentialWrite, BenchmarkFsSequentialRead, BenchmarkFsRandomInput, BenchmarkFsRandomOutput, BenchmarkFsSmallFiles, BenchmarkFsMetadataOps
from native_s3 import BenchmarkNativeSeqW, BenchmarkNativeSeqR, BenchmarkNativeRandomI, BenchmarkNativeRandomO, BenchmarkNativeSmallFile, BenchmarkNativeMetadataOps
import visualize

END = "end"
S3FS = "s3fs"
GOOFYS = "goofys"
NATIVE = "native"

def craft_bars(result_json_s3fs, result_json_goofys, result_json_native, bench_method):
        results = {
            f'{S3FS}': result_json_s3fs,
            f'{GOOFYS}': result_json_goofys,
            f'{NATIVE}': result_json_native,
        }

        visualize.plot_throughput_comparison(results, 'bar throughput ' + bench_method)

        # Cравнение latency с перцентилями
        visualize.plot_latency_percentiles(results, 'latency percentiles сomparison ' + bench_method)

        # Сравнние IOPS для разных инструментов
        visualize.plot_iops_comparison(results, 'iops сomparison ' + bench_method)

print("""1. Sequential Write
2. Sequential Read
3. Random I/O
4. Small Files
5. Metadata Ops
""")

while(True):
    print("Выберите пункт меню: ", end='')
    choise = input()
    match choise:
        case "1":
            BnchMrkFSs3fs = BenchmarkFsSequentialWrite("s3fs", "s3fs", 100)
            BnchMrkFSgoofys = BenchmarkFsSequentialWrite("goofys", "goofys", 100)
            BnchMrkNative = BenchmarkNativeSeqW("native", 100)

            res1 = BnchMrkFSs3fs.run()
            res2 = BnchMrkFSgoofys.run()
            res3 = BnchMrkNative.run()

            BnchMrkFSs3fs.save_json(res1)
            BnchMrkFSgoofys.save_json(res2)
            BnchMrkNative.save_json(res3)

            # Визуализируем данные
            result_json_s3fs = BnchMrkFSs3fs.read_json()
            result_json_goofys = BnchMrkFSgoofys.read_json()
            result_json_native = BnchMrkNative.read_json()

            craft_bars(result_json_s3fs, result_json_goofys, result_json_native, "SeqW")
            print("\n")

        case "2":
            BnchMrkFSs3fs = BenchmarkFsSequentialRead("s3fs", "s3fs", 100)
            BnchMrkFSgoofys = BenchmarkFsSequentialRead("goofys", "goofys", 100)
            BnchMrkNative = BenchmarkNativeSeqR("native", 100)

            res1 = BnchMrkFSs3fs.run()
            res2 = BnchMrkFSgoofys.run()
            res3 = BnchMrkNative.run()

            BnchMrkFSs3fs.save_json(res1)
            BnchMrkFSgoofys.save_json(res2)
            BnchMrkNative.save_json(res3)

            # Визуализируем данные
            result_json_s3fs = BnchMrkFSs3fs.read_json()
            result_json_goofys = BnchMrkFSgoofys.read_json()
            result_json_native = BnchMrkNative.read_json()

            craft_bars(result_json_s3fs, result_json_goofys, result_json_native, "SeqR")
            print("\n")

        case "3":
            # Random Input
            
            BnchMrkFSs3fsInput = BenchmarkFsRandomInput("s3fs", "s3fs", 1024)
            BnchMrkFSgoofysInput = BenchmarkFsRandomInput("goofys", "goofys", 1024)
            BnchMrkNativeInput = BenchmarkNativeRandomI("native", 1024)

            res1 = BnchMrkFSs3fsInput.run(BnchMrkFSs3fsInput.blocks)
            res2 = BnchMrkFSgoofysInput.run(BnchMrkFSgoofysInput.blocks)
            res3 = BnchMrkNativeInput.run(BnchMrkNativeInput.blocks)

            BnchMrkFSs3fsInput.save_json(res1)
            BnchMrkFSgoofysInput.save_json(res2)
            BnchMrkNativeInput.save_json(res3)

            result_json_s3fs = BnchMrkFSs3fsInput.read_json()
            result_json_goofys = BnchMrkFSgoofysInput.read_json()
            result_json_native = BnchMrkNativeInput.read_json()

            craft_bars(result_json_s3fs, result_json_goofys, result_json_native, "Random I")

            # Random Output
            BnchMrkFSs3fsOutput = BenchmarkFsRandomOutput("s3fs", "s3fs", 1024)
            BnchMrkFSgoofysOutput = BenchmarkFsRandomOutput("goofys", "goofys", 1024)
            BnchMrkNativeOutput = BenchmarkNativeRandomO("native", 1024)

            res1 = BnchMrkFSs3fsOutput.run(BnchMrkFSs3fsOutput.blocks)
            res2 = BnchMrkFSgoofysOutput.run(BnchMrkFSgoofysOutput.blocks)
            res3 = BnchMrkNativeOutput.run(BnchMrkNativeOutput.blocks)

            BnchMrkFSs3fsOutput.save_json(res1)
            BnchMrkFSgoofysOutput.save_json(res2)
            BnchMrkNativeOutput.save_json(res3)

            result_json_s3fs = BnchMrkFSs3fsOutput.read_json()
            result_json_goofys = BnchMrkFSgoofysOutput.read_json()
            result_json_native = BnchMrkNativeOutput.read_json()

            craft_bars(result_json_s3fs, result_json_goofys, result_json_native, "Random O")
            print("\n")
        
        case "4":
            BnchMrkFSs3fs = BenchmarkFsSmallFiles("s3fs", "s3fs", 1000)
            BnchMrkFSgoofys = BenchmarkFsSmallFiles("goofys", "goofys", 1000)
            BnchMrkNative = BenchmarkNativeSmallFile("native", 1000)

            res1 = BnchMrkFSs3fs.run(1000)
            res2 = BnchMrkFSgoofys.run(1000)
            res3 = BnchMrkNative.run(1000)

            BnchMrkFSs3fs.save_json(res1)
            BnchMrkFSgoofys.save_json(res2)
            BnchMrkNative.save_json(res3)

            # Визуализируем данные
            result_json_s3fs = BnchMrkFSs3fs.read_json()
            result_json_goofys = BnchMrkFSgoofys.read_json()
            result_json_native = BnchMrkNative.read_json()

            craft_bars(result_json_s3fs, result_json_goofys, result_json_native, "SmallFiles")
            print("\n")
        
        case "5":
            BnchMrkFSs3fs = BenchmarkFsMetadataOps("s3fs", "s3fs", 100)
            BnchMrkFSgoofys = BenchmarkFsMetadataOps("goofys", "goofys", 100)
            BnchMrkNative = BenchmarkNativeMetadataOps("native", 100)

            res1 = BnchMrkFSs3fs.run()
            res2 = BnchMrkFSgoofys.run()
            res3 = BnchMrkNative.run()

            BnchMrkFSs3fs.save_json(res1)
            BnchMrkFSgoofys.save_json(res2)
            BnchMrkNative.save_json(res3)

            # Визуализируем данные
            result_json_s3fs = BnchMrkFSs3fs.read_json()
            result_json_goofys = BnchMrkFSgoofys.read_json()
            result_json_native = BnchMrkNative.read_json()

            craft_bars(result_json_s3fs, result_json_goofys, result_json_native, "MetadataOps")
            print("\n")

        case "end":
            print("\nЗавершение программы")
            break
        case _:
            print("Выберите один из предложенных пунктов меню!\n")