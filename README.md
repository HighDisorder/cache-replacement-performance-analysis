# Cache Replacement Performance Analysis

EE 462 — Computer Systems Architecture, Fall 2026. Undergraduate project.

## Overview
A single-level, fully associative, demand-filled cache simulator comparing FIFO, LRU and offline OPT. Three synthetic traces, four capacities and three policies yield 36 experiments (360,000 accesses).

## Reproduce
```bash
python -m pip install -r requirements.txt
python cache_simulator.py
```
Python 3.10+ recommended. The script runs self-tests and writes CSVs and five PNGs to `results/`. To recreate plots in MATLAB (R2020a or later), open and run `matlab/EE462_Final_Project_Graphs.m`; it reads the CSVs and exports to `graphs/`.

## Results
At 16 blocks on the mixed trace, FIFO/LRU/OPT hit rates are 71.98%, 81.56%, and 88.19%. LRU reduces modeled AMAT from 29.02 to 19.44 cycles (33.01%).

![Mixed workload](results/figure_3_hit_rate.png)

## Assumptions
10,000 accesses per trace; capacities 2, 4, 8, 16 blocks; seed 462; lookup 1 cycle and additional miss penalty 100 cycles. No pipeline, writes, energy or real DRAM capacity model.

## Documentation
See `docs/Final_Report.pdf` and `docs/Final_Presentation.pptx`.
