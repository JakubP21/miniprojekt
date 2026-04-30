import random
import math
import matplotlib.pyplot as plt
import numpy as np
from typing import List, Tuple, Callable

# Cooling schedules
def exponential_cooling(T: float, k: int, initial_T: float, alpha: float) -> float:
    return T * alpha

def linear_cooling(T: float, k: int, initial_T: float, max_iter: int) -> float:
    return initial_T * (1 - k / max_iter)

def logarithmic_cooling(T: float, k: int, initial_T: float, alpha: float) -> float:
    return initial_T / (1 + alpha * math.log(1 + k))

COOLING_SCHEDULES = {
    'exp': exponential_cooling,
    'linear': linear_cooling,
    'log': logarithmic_cooling
}

def read_tasks(filename: str) -> List[float]:
    with open(filename) as f:
        return [float(line.strip()) for line in f if line.strip()]

def calculate_makespan(assignment: List[int], tasks: List[float], n_machines: int) -> Tuple[float, List[float]]:
    loads = [0.0] * n_machines
    for task_id, machine_id in enumerate(assignment):
        loads[machine_id] += tasks[task_id]
    return max(loads), loads

def create_neighbor(assignment: List[int], n_machines: int) -> List[int]:

    neighbor = assignment.copy()
    task = random.randrange(len(assignment))
    current_machine = neighbor[task]
    
    # Choose a different machine
    new_machine = random.randrange(n_machines - 1)
    if new_machine >= current_machine:
        new_machine += 1
    
    neighbor[task] = new_machine
    return neighbor

def simulated_annealing(tasks: List[float], 
                       n_machines: int,
                       cooling: str = 'exp',
                       initial_temp: float = 1000,
                       iterations: int = 10000,
                       alpha: float = 0.95) -> Tuple[List[int], float, dict]:
    # Initialize
    n_tasks = len(tasks)
    current = [i % n_machines for i in range(n_tasks)]  # Round-robin start
    current_cost, _ = calculate_makespan(current, tasks, n_machines)
    
    best = current.copy()
    best_cost = current_cost
    
    T = initial_temp
    cooling_func = COOLING_SCHEDULES[cooling]
    
    history = {
        'iteration': [],
        'current_cost': [],
        'best_cost': [],
        'temperature': [],
        'accepted': 0
    }
    
    for k in range(iterations):
        if cooling == 'linear':
            T = cooling_func(T, k, initial_temp, iterations)
        else:
            T = cooling_func(T, k, initial_temp, alpha)
        
        if T <= 1e-8:
            break
        
        neighbor = create_neighbor(current, n_machines)
        neighbor_cost, _ = calculate_makespan(neighbor, tasks, n_machines)
        
        delta = neighbor_cost - current_cost
        if delta < 0 or random.random() < math.exp(-delta / T):
            current = neighbor
            current_cost = neighbor_cost
            history['accepted'] += 1
            if current_cost < best_cost:
                best = current.copy()
                best_cost = current_cost
        if k % 100 == 0:
            history['iteration'].append(k)
            history['current_cost'].append(current_cost)
            history['best_cost'].append(best_cost)
            history['temperature'].append(T)
    
    return best, best_cost, history

def visualize_results(assignment: List[int], tasks: List[float], n_machines: int, history: dict = None):
    if history:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    else:
        fig, ax2 = plt.subplots(1, 1, figsize=(8, 6))
        ax1 = None
    
    # Plot convergence if history available
    if ax1 and history['iteration']:
        ax1.plot(history['iteration'], history['current_cost'], 'b-', alpha=0.5, label='Current')
        ax1.plot(history['iteration'], history['best_cost'], 'r-', linewidth=2, label='Best')
        ax1.set_xlabel('Iteration')
        ax1.set_ylabel('Makespan')
        ax1.set_title(f'Convergence (accepted: {history["accepted"]})')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
    
    # Plot machine loads
    bottoms = np.zeros(n_machines)
    colors = plt.cm.Set3(np.linspace(0, 1, 20))
    
    for task_id, machine_id in enumerate(assignment):
        ax2.bar(machine_id, tasks[task_id], bottom=bottoms[machine_id],
                color=colors[task_id % len(colors)], edgecolor='black', linewidth=0.5)
        bottoms[machine_id] += tasks[task_id]
    
    makespan = max(bottoms)
    ax2.axhline(y=makespan, color='red', linestyle='--', label=f'Makespan: {makespan:.1f}')
    ax2.set_xlabel('Machine')
    ax2.set_ylabel('Load')
    ax2.set_title('Task Distribution')
    ax2.set_xticks(range(n_machines))
    ax2.legend()
    ax2.grid(True, axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.show()

def print_results(assignment: List[int], tasks: List[float], n_machines: int, makespan: float):
    _, loads = calculate_makespan(assignment, tasks, n_machines)
    total_work = sum(tasks)
    theoretical_min = total_work / n_machines
    
    print(f"\nResults:")
    print(f"  Makespan: {makespan:.2f}")
    print(f"  Theoretical minimum: {theoretical_min:.2f}")
    print(f"  Efficiency: {theoretical_min/makespan*100:.1f}%")
    print(f"\nMachine loads:")
    
    for i, load in enumerate(loads):
        bar_length = int(load / makespan * 30)
        bar = '█' * bar_length + '░' * (30 - bar_length)
        print(f"  Machine {i}: {bar} {load:.1f}")

# Simple wrapper functions for easy use
def solve_makespan(filename: str, n_machines: int, **kwargs):
    # Set defaults
    cooling = kwargs.get('cooling', 'exp')
    temp = kwargs.get('temp', 1000)
    iterations = kwargs.get('iterations', 10000)
    alpha = kwargs.get('alpha', 0.95)
    plot = kwargs.get('plot', True)
    verbose = kwargs.get('verbose', True)
    seed = kwargs.get('seed', None)
    
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)
    
    # Read tasks
    tasks = read_tasks(filename)
    
    if verbose:
        print(f"Scheduling {len(tasks)} tasks on {n_machines} machines")
        print(f"Cooling: {cooling}, Temp: {temp}, Iterations: {iterations}")
    
    # Solve
    assignment, makespan, history = simulated_annealing(
        tasks, n_machines, cooling, temp, iterations, alpha
    )
    
    # Show results
    if verbose:
        print_results(assignment, tasks, n_machines, makespan)
    
    if plot:
        visualize_results(assignment, tasks, n_machines, history)
    
    return assignment, makespan

# Example usage functions
def example_basic():
    """Basic example with default settings."""
    # Create sample task file
    with open('sample_tasks.txt', 'w') as f:
        for _ in range(20):
            f.write(f"{random.uniform(1, 10):.2f}\n")
    
    print("=== Basic Example ===")
    solve_makespan('sample_tasks.txt', n_machines=4)

def example_compare_cooling():
    """Compare different cooling schedules."""
    # Create task file
    with open('test_tasks.txt', 'w') as f:
        for _ in range(50):
            f.write(f"{random.uniform(1, 15):.2f}\n")
    
    print("=== Comparing Cooling Schedules ===")
    
    for cooling in ['exp', 'linear', 'log']:
        print(f"\n--- {cooling.upper()} cooling ---")
        _, makespan = solve_makespan(
            'test_tasks.txt', 
            n_machines=5, 
            cooling=cooling,
            seed=42,
            plot=False,
            verbose=False
        )
        print(f"Makespan: {makespan:.2f}")

def example_advanced():
    """Advanced example with custom parameters."""
    # Create challenging task file
    with open('hard_tasks.txt', 'w') as f:
        # Mix of small and large tasks
        for _ in range(10):
            f.write(f"{random.uniform(1, 5):.2f}\n")
        for _ in range(5):
            f.write(f"{random.uniform(20, 30):.2f}\n")
    
    print("=== Advanced Example ===")
    solve_makespan(
        'hard_tasks.txt',
        n_machines=3,
        cooling='log',
        temp=5000,
        iterations=20000,
        alpha=0.99
    )

if __name__ == '__main__':
    # Run examples
    import sys
    
    if len(sys.argv) > 1:
        # Command line usage
        if len(sys.argv) < 3:
            print("Usage: python sa_scheduling.py <task_file> <n_machines> [cooling]")
            print("Cooling options: exp, linear, log")
            sys.exit(1)
        
        task_file = sys.argv[1]
        n_machines = int(sys.argv[2])
        cooling = sys.argv[3] if len(sys.argv) > 3 else 'exp'
        
        solve_makespan(task_file, n_machines, cooling=cooling)
    #else:
        # Run examples
        #example_basic()
        #example_compare_cooling()
        #example_advanced()
        