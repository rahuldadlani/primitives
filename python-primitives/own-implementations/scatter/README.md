# Note
Added a delay of 0.1s before each send to simulate network delay

## Profiling
```mpirun -n 8 python3 profile.py```
Results:
```
naive: 0.73s
tree: 0.31s
```

## Run naive_broadcast
```mpirun -n 8 python3 naive_broadcast.py```

## Run tree_broadcast
```mpirun -n 8 python3 tree_broadcast.py```
