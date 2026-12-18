import matplotlib.pyplot as plt
import numpy as np

RES_DIR = "results/"
S3FS = "s3fs"
GOOFYS = "goofys"
NATIVE = "native"

def plot_throughput_comparison(results: dict, output_path: str):
    '''Столбчатая диаграмма throughput'''
    output_path = RES_DIR + output_path
    storage_types = list(results.keys())
    throughputs = [r['throughput_mbps'] for r in results.values()]

    plt.figure(figsize=(10, 6))
    bars = plt.bar(storage_types, throughputs, color=['#2ecc71', '#3498db', '#e74c3c', '#9b59b6'])

    plt.xlabel('Storage Type')
    plt.ylabel('Throughput (MB/s)')
    plt.title('Sequential Read/Write Throughput Comparison')

    # Добавление значений над столбцами
    for bar, val in zip(bars, throughputs):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                 f'{val:.1f}', ha='center', va='bottom')

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()

def plot_latency_percentiles(results: dict, output_path: str):
    '''Сравнение latency с перцентилями (grouped bar chart для avg, p95, p99)'''
    output_path = RES_DIR + output_path
    storage_types = list(results.keys())
    
    # Извлекаем значения из полей BenchmarkResult
    avg_lat = [r['latency_avg_ms'] for r in results.values()]
    p95_lat = [r['latency_p95_ms'] for r in results.values()]
    p99_lat = [r['latency_p99_ms'] for r in results.values()]

    x = np.arange(len(storage_types)) 
    width = 0.25

    plt.figure(figsize=(10, 6))
    
    bars_avg = plt.bar(x - width, avg_lat, width, label='avg', color='#3498db')
    bars_p95 = plt.bar(x, p95_lat, width, label='P95', color='#f39c12')
    bars_p99 = plt.bar(x + width, p99_lat, width, label='P99', color='#e74c3c')

    plt.xlabel('Storage Type')
    plt.ylabel('Latency (ms)')
    plt.title('Latency Percentiles Comparison (avg, P95, P99)')
    
    plt.xticks(x, storage_types)
    plt.legend()

    max_val = max(p99_lat) if p99_lat else 0
    offset = max_val * 0.015

    for bars in (bars_avg, bars_p95, bars_p99):
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width() / 2, height + offset,
                     f'{height:.1f}', ha='center', va='bottom', fontsize=9)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()

def plot_iops_comparison(results: dict, output_path: str):
    '''Столбчатая диаграмма IOPS'''
    output_path = RES_DIR + output_path
    
    storage_types = list(results.keys())
    iops_values = [r['iops'] for r in results.values()]

    plt.figure(figsize=(10, 6))
    bars = plt.bar(
        storage_types, 
        iops_values, 
        color=['#2ecc71', '#3498db', '#e74c3c', '#9b59b6'][:len(storage_types)]
    )

    plt.xlabel('Storage Type')
    plt.ylabel('IOPS (Operations/sec)')
    plt.title('IOPS Comparison')
    plt.grid(axis='y', linestyle='--', alpha=0.5)

    max_val = max(iops_values) if iops_values else 0
    offset = max_val * 0.02 if max_val > 0 else 0.5
    plt.ylim(0, max_val * 1.15 if max_val > 0 else 1)

    for bar, val in zip(bars, iops_values):
        label = f'{val:,.1f}' if val >= 10 else f'{val:.1f}'
        plt.text(
            bar.get_x() + bar.get_width() / 2, 
            bar.get_height() + offset,
            label, 
            ha='center', 
            va='bottom',
            fontweight='bold'
        )

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
