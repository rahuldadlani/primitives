from mpi4py import MPI
from math import log
import time

def tree_scatter(data=None):

    DELAY = 0.1
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    if rank == 0:
        data = [i for i in range(size)]

    for k in range(int(log(size, 2))):
        if rank < 2**k:
            time.sleep(DELAY)
            comm.send(data[len(data) // 2:], dest=rank + 2**k, tag=11)
            data = data[:len(data) // 2]
            print(f'{rank=} now has {data=}')

        elif 2**k <= rank < 2**(k + 1):
            data = comm.recv(source=rank - 2**k, tag=11)
            print(f'{rank=} received {data=}')

    return data


tree_scatter()
