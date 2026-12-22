from mpi4py import MPI
import time

def naive_broadcast(data=None):
    DELAY = 0.1

    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()

    if rank == 0:
        data = [1,2,3]
        for i in range(comm.Get_size()):
            if i == 0:
                continue

            time.sleep(DELAY)
            comm.send(data, dest=i, tag=11)
    else:
        data = comm.recv(source=0, tag=11)
        #print(f'{rank=} received {data=}')

    return data

naive_broadcast()
