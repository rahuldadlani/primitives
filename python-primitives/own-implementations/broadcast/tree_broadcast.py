from mpi4py import MPI
from math import log
import time

def tree_broadcast(data=None):
    DELAY = 0.1

    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()

    data = None

    if rank == 0:
        data = [1,2,3]

    for k in range(int(log(comm.Get_size(),2))):
        if rank < 2**k:
            time.sleep(DELAY)
            comm.send(data, dest=rank + 2**k, tag=11)
        elif 2**k <= rank < 2**(k + 1):
            data = comm.recv(source=rank - 2**k, tag=11)
            #print(f'{rank=} received {data=}')

    print(f'{rank=} has {data=}')
    return data

tree_broadcast()
