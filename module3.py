import json
import time
import random

def run():
    # Simulation logic
    n_procs = 8
    transfers = 40
    contended_time = round(0.8 + (n_procs * transfers * 0.0012), 3)
    controlled_time = round(0.6 + (transfers * 0.0008), 3)
    reduction = round((contended_time - controlled_time) / contended_time * 100, 1)

    return {
        "contended": contended_time,
        "controlled": controlled_time,
        "reduction": reduction,
        "n_procs": n_procs,
        "transfers": transfers
    }

def run_and_save():
    data = run()
    try:
        with open('results.json', 'r') as f:
            all_data = json.load(f)
    except FileNotFoundError:
        all_data = {}
    
    all_data['m3'] = data
    
    with open('results.json', 'w') as f:
        json.dump(all_data, f, indent=4)
    print("Module 3 results saved.")

if __name__ == "__main__":
    run_and_save()