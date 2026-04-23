import time
import numpy as np
import json
from concurrent.futures import ThreadPoolExecutor

# --- Tasks ---

def matrix_task(size):
    """Performs a CPU-bound matrix multiplication."""
    A = np.random.rand(size, size).astype(np.float32)
    B = np.random.rand(size, size).astype(np.float32)
    return np.dot(A, B)

def image_task(size):
    """Performs a data-parallel image filtering simulation."""
    img = np.random.rand(size, size, 3).astype(np.float32)
    return np.sqrt(img) 

# --- Core Logic ---

def run(mode="matrix"):
    """
    Orchestrates the benchmarking. 
    Accepts 'matrix' or 'image' as the mode.
    """
    size = 256
    task_func = matrix_task if mode == "matrix" else image_task

    # Sequential Timing
    start = time.perf_counter()
    task_func(size)
    seq = round(time.perf_counter() - start, 4)

    # Parallel Timing
    parallel_results = {}
    for n in [2, 4]:
        with ThreadPoolExecutor(max_workers=n) as ex:
            start = time.perf_counter()
            list(ex.map(task_func, [size] * n))
            par = round(time.perf_counter() - start, 4)
        
        speedup = round(seq / par, 2) if par > 0 else 0
        efficiency = round(speedup / n * 100, 1)
        parallel_results[str(n)] = {
            "time": par,
            "speedup": speedup,
            "efficiency": efficiency
        }

    best_n = min(parallel_results, key=lambda k: parallel_results[k]["time"])
    return {
        "sequential": seq,
        "parallel": parallel_results,
        "best_speedup": parallel_results[best_n]["speedup"],
        "best_par_time": parallel_results[best_n]["time"]
    }

# --- This function integrates with run_all.py ---

def run_and_save():
    """Executes both modes and saves to results.json for the master script."""
    # Execute both modes
    matrix_res = run(mode="matrix")
    image_res = run(mode="image")
    
    # Structure for run_all.py expectation
    results = {
        "matrix": matrix_res,
        "image": image_res
    }
    
    try:
        with open('results.json', 'r') as f:
            all_data = json.load(f)
    except FileNotFoundError:
        all_data = {}
    
    # Save into m1 key
    all_data['m1'] = results
    
    with open('results.json', 'w') as f:
        json.dump(all_data, f, indent=4)
    print("Module 1 (Matrix & Image) results saved to results.json")

if __name__ == "__main__":
    run_and_save()