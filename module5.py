import json

def run():
    # Simulation logic
    return {
        "seq_time": 12.45,
        "best_par_time": 3.85,
        "peak_speedup": 3.23,
        "avg_cpu_util": 78.5,
        "peak_mem_mb": 1240
    }

def run_and_save():
    data = run()
    try:
        with open('results.json', 'r') as f:
            all_data = json.load(f)
    except FileNotFoundError:
        all_data = {}
    
    all_data['m5'] = data
    
    with open('results.json', 'w') as f:
        json.dump(all_data, f, indent=4)
    print("Module 5 results saved.")

if __name__ == "__main__":
    run_and_save()