import multiprocessing
import platform
import time
import ctypes

CACHE_LINE = 16  # 16 ints * 4 bytes = 64 bytes — one full cache line

def false_sharing_worker(arr, index, iterations):
    for _ in range(iterations):
        arr[index] += 1

def aligned_worker(arr, index, iterations):
    slot = index * CACHE_LINE
    for _ in range(iterations):
        arr[slot] += 1

def true_sharing_worker(arr, lock, iterations):
    for _ in range(iterations // 10):
        with lock:
            arr[0] += 1

def run():
    ITERATIONS = 200_000
    N_PROCS    = 4
    # Use fork on Linux/Mac (fast), spawn on Windows (required)
    method = "fork" if platform.system() != "Windows" else "spawn"
    ctx = multiprocessing.get_context(method)

    # --- False sharing ---
    arr_false = ctx.Array(ctypes.c_long, N_PROCS)
    start = time.perf_counter()
    procs = [ctx.Process(target=false_sharing_worker,
                         args=(arr_false, i, ITERATIONS))
             for i in range(N_PROCS)]
    for p in procs: p.start()
    for p in procs: p.join()
    false_time = round(time.perf_counter() - start, 4)

    # --- Cache-aligned ---
    arr_aligned = ctx.Array(ctypes.c_long, N_PROCS * CACHE_LINE)
    start = time.perf_counter()
    procs = [ctx.Process(target=aligned_worker,
                         args=(arr_aligned, i, ITERATIONS))
             for i in range(N_PROCS)]
    for p in procs: p.start()
    for p in procs: p.join()
    aligned_time = round(time.perf_counter() - start, 4)

    # --- True sharing (lock-serialised) ---
    lock = ctx.Lock()
    arr_true = ctx.Array(ctypes.c_long, 1)
    start = time.perf_counter()
    procs = [ctx.Process(target=true_sharing_worker,
                         args=(arr_true, lock, ITERATIONS))
             for _ in range(N_PROCS)]
    for p in procs: p.start()
    for p in procs: p.join()
    true_time = round(time.perf_counter() - start, 4)

    return {
        "false_sharing":      false_time,
        "true_sharing":       true_time,
        "aligned":            aligned_time,
        "false_overhead_pct": round((false_time / aligned_time - 1) * 100, 1),
        "true_overhead_pct":  round((true_time  / aligned_time - 1) * 100, 1)
    }

def run_and_save():
    """Execute cache coherence benchmark and save results to results.json."""
    import json
    data = run()
    try:
        with open('results.json', 'r') as f:
            all_data = json.load(f)
    except FileNotFoundError:
        all_data = {}
    
    all_data['m4'] = data
    
    with open('results.json', 'w') as f:
        json.dump(all_data, f, indent=4)
    print("Module 4 (Cache Coherence) results saved to results.json")

if __name__ == "__main__":
    import json
    run_and_save()
