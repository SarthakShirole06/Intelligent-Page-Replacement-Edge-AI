# ====================================================================
# Course: Operating Systems
# Project: Page Replacement Simulator for Edge AI
# Description: This script tests standard page replacement algorithms 
# against our custom "Smart-AI" policy to prevent thrashing in CNNs.
# ====================================================================

import random
import matplotlib.pyplot as plt

# --- 1. Trace Generation Functions ---

def generate_ai_trace(filename="ai_trace.txt", num_chunks=100):
    trace = []
    # Start inputs at 10000 so they are easy to separate from weights (1-200)
    input_page_counter = 10000  
    
    for chunk_id in range(num_chunks):
        weight_1 = (chunk_id * 2) + 1
        weight_2 = (chunk_id * 2) + 2
        
        for _ in range(5):
            trace.extend([weight_1, weight_2])  # AI reads weights
            
            # AI streams two inputs consecutively
            trace.append(input_page_counter)    
            input_page_counter += 1
            trace.append(input_page_counter)    
            input_page_counter += 1
            
            trace.extend([weight_1, weight_2])  # AI reads weights again
            
    with open(filename, "w") as f:
        f.write(" ".join(map(str, trace)))
    return filename

def generate_random_trace(filename="random_trace.txt", length=500):
    """Generates random page requests to test normal desktop workloads."""
    trace = [random.randint(1, 15) for _ in range(length)]
    with open(filename, "w") as f:
        f.write(" ".join(map(str, trace)))
    return filename

def load_trace(filename):
    """Helper function to read trace files."""
    with open(filename, "r") as f:
        data = f.read().split()
        return [int(x) for x in data]


# --- 2. Performance Tracker ---

class Tracker:
    """Simple class to count hits and faults for our final graphs."""
    def __init__(self):
        self.total_requests = 0
        self.page_faults = 0
        self.page_hits = 0

    def hit(self):
        self.page_hits += 1
        self.total_requests += 1

    def fault(self):
        self.page_faults += 1
        self.total_requests += 1

    def get_results(self):
        """Returns faults, fault ratio, and hit ratio."""
        if self.total_requests == 0: 
            return 0, 0, 0
        fault_ratio = (self.page_faults / self.total_requests) * 100
        hit_ratio = (self.page_hits / self.total_requests) * 100
        return self.page_faults, fault_ratio, hit_ratio


# --- 3. Page Replacement Algorithms ---

def simulate_fifo(ram_size, reference_string):
    """Standard FIFO (First-In, First-Out) Algorithm"""
    ram_buffer = []
    tracker = Tracker()

    for page in reference_string:
        if page in ram_buffer:
            tracker.hit()
        else:
            tracker.fault()
            if len(ram_buffer) == ram_size:
                ram_buffer.pop(0)  # Remove the oldest page
            ram_buffer.append(page)

    return tracker.get_results()

def simulate_lru(ram_size, reference_string):
    """Standard LRU (Least Recently Used) Algorithm"""
    ram_buffer = []
    tracker = Tracker()

    for page in reference_string:
        if page in ram_buffer:
            tracker.hit()
            # Move the accessed page to the back (most recently used)
            ram_buffer.remove(page)
            ram_buffer.append(page) 
        else:
            tracker.fault()
            if len(ram_buffer) == ram_size:
                ram_buffer.pop(0) # Remove the least recently used page
            ram_buffer.append(page)

    return tracker.get_results()

def simulate_smart_ai(ram_size, reference_string):
    """Our Custom Algorithm: Prioritizes evicting inputs to save AI weights."""
    ram_buffer = []
    tracker = Tracker()

    for page in reference_string:
        if page in ram_buffer:
            tracker.hit()
            ram_buffer.remove(page)
            ram_buffer.append(page)
        else:
            tracker.fault()
            
            # RAM is full, decide who to evict
            if len(ram_buffer) == ram_size:
                evicted = None
                
                # Custom Logic: Look for any input page (>= 10000) and evict it first
                for i in range(len(ram_buffer)):
                    if ram_buffer[i] >= 10000:
                        evicted = ram_buffer.pop(i)
                        break
                
                # If no input page was found, just do standard LRU
                if evicted is None:
                    ram_buffer.pop(0)
            
            ram_buffer.append(page)

    return tracker.get_results()


# --- 4. Graphing Function ---

def plot_results(results_dict, title):
    """Uses Matplotlib to draw a bar chart of the results."""
    algorithms = list(results_dict.keys())
    faults = [results_dict[a][0] for a in algorithms]
    bar_colors = ['#ff6666', '#66b3ff', '#99ff99'] 

    plt.figure(figsize=(8, 5))
    bars = plt.bar(algorithms, faults, color=bar_colors)
    
    plt.xlabel("Algorithm")
    plt.ylabel("Total Page Faults")
    plt.title(title)
    
    # Put the exact number on top of each bar
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + (max(faults)*0.02), 
                 int(yval), ha='center', va='bottom')
                 
    plt.ylim(0, max(faults) * 1.15) 
    plt.grid(axis='y', linestyle='--', alpha=0.5)


# --- 5. Main Execution ---

if __name__ == "__main__":
    # Simulate a small Edge device with only 3 memory frames
    ram_size = 3

    print("Generating test files...")
    ai_file = generate_ai_trace("ai_trace.txt", num_chunks=100)
    random_file = generate_random_trace("random_trace.txt", length=500)

    ai_trace = load_trace(ai_file)
    random_trace = load_trace(random_file)

    # --- Test 1: AI Workload ---
    print("\n--- TEST 1: AI Workload Trace ---")
    
    results_ai = {
        "FIFO": simulate_fifo(ram_size, ai_trace),
        "LRU": simulate_lru(ram_size, ai_trace),
        "Smart-AI": simulate_smart_ai(ram_size, ai_trace)
    }

    for algo, res in results_ai.items():
        print(f"{algo:<10} -> Faults: {res[0]:<5} | Fault Ratio: {res[1]:.2f}%")

    if 'plt' in globals():
        plot_results(results_ai, "AI Workload: Thrashing Prevention")

    # --- Test 2: Random Workload ---
    print("\n--- TEST 2: Random Workload Trace ---")
    
    results_random = {
        "FIFO": simulate_fifo(ram_size, random_trace),
        "LRU": simulate_lru(ram_size, random_trace),
        "Smart-AI": simulate_smart_ai(ram_size, random_trace)
    }

    for algo, res in results_random.items():
        print(f"{algo:<10} -> Faults: {res[0]:<5} | Fault Ratio: {res[1]:.2f}%")

    if 'plt' in globals():
        plot_results(results_random, "Random Workload Test")
        
    print("\nSimulation finished. Displaying graphs...")
    
    # Graphical Visualization of Results
    if 'plt' in globals():
        plt.show()