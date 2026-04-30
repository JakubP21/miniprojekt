import random
import argparse
def parse_args():
    parser = argparse.ArgumentParser(
        description='Generator of txt file with float numbers')
    parser.add_argument('--count', '-c', type=int, required=True,
                        help='Number of generated values')
    parser.add_argument('--upper', '-u', type=float, default=5.0,
                        help='Upper bound of generated values')
    parser.add_argument('--lower', '-l', type=float, default=1.0,
                        help='Lower bound of generated values')
    return parser.parse_args()

def generate_tasks(count: int, min_val: float, max_val: float):
    with open("tasks.txt", 'w') as f:
        for _ in range(count):
            val = random.uniform(min_val, max_val)
            f.write(f"{val:.1f}\n")
if __name__ == '__main__':
    args = parse_args()
    generate_tasks(args.count, args.lower, args.upper)