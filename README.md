# Scheduling Algorithms Project

A comprehensive collection of job scheduling algorithms used in operating systems and production scheduling.

## Overview

This project implements various scheduling algorithms to demonstrate different strategies for task management and resource allocation. These algorithms are fundamental in both CPU scheduling (operating systems) and production job scheduling.

## Algorithms Included

### 1. **SJF (Shortest Job First)**
- Files: `sjf.py`, `SJFalgo.py`
- Schedules jobs based on their duration
- Prioritizes shorter jobs to minimize average waiting time
- Non-preemptive scheduling discipline

### 2. **LPT (Longest Processing Time)**
- File: `LPT_algo.py`
- Schedules longest jobs first
- Useful for load balancing across multiple processors
- Reduces makespan in multi-processor scheduling

### 3. **Johnson's Algorithm**
- File: `Johnson_algo.py`
- Optimizes job order in two-machine flow shop problems
- Minimizes total completion time (makespan)
- Applies to production scheduling with sequential machines

### 4. **EDF (Earliest Deadline First)**
- File: `EDF_algo.py`
- Real-time scheduling algorithm
- Prioritizes jobs with earliest deadlines
- Optimal for uniprocessor systems with deadline constraints

### 5. **Weighted Job Scheduling**
- File: `Weighted Job Scheduling.py`
- Schedules jobs with associated weights or priorities
- Maximizes total weighted profit
- Uses dynamic programming for optimal solution

## Use Cases

- **Operating Systems**: CPU task scheduling
- **Production Planning**: Manufacturing job sequencing
- **Real-Time Systems**: Deadline-driven task management
- **Resource Allocation**: Load balancing across processors

## Getting Started

### Prerequisites
- Python 3.7+
- Required packages (see requirements.txt)

### Installation

```bash
pip install -r requirements.txt
```

### Running the Algorithms

Each algorithm can be run independently:

```python
python sjf.py
python LPT_algo.py
python Johnson_algo.py
python EDF_algo.py
python "Weighted Job Scheduling.py"
```

## Algorithm Complexity

| Algorithm | Time Complexity | Best For |
|-----------|-----------------|----------|
| SJF | O(n log n) | Minimizing average wait time |
| LPT | O(n log n) | Multi-processor load balancing |
| Johnson's | O(n log n) | Two-machine flow shop |
| EDF | O(n log n) | Real-time deadline scheduling |
| Weighted Job Scheduling | O(n²) | Maximizing weighted profit |

## Performance Metrics

- **Turnaround Time**: Total time from job submission to completion
- **Waiting Time**: Time spent waiting before execution
- **Makespan**: Total time to complete all jobs
- **Throughput**: Number of jobs completed per unit time

## Contributing

Feel free to add more scheduling algorithms or improve existing implementations.

## License

This project is open source and available under the MIT License.

## References

- Operating Systems Concepts (Silberschatz, Galvin, Gagne)
- Introduction to Algorithms (Cormen, Leiserson, Rivest, Stein)
- Production Scheduling Theory and Applications
