from mpi4py import MPI
from math import log, ceil
import time

def tree_scatter(data=None):

    DELAY = 0.1
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    if rank == 0:
        if size == 0:
            print('No data to split!')
            return

        data = [i for i in range(size)]
        print(f'INITIAL: Rank 0 has data {data=}')

    lo = 0
    hi = size

    received = False

    while lo < hi:
        mid = (lo + hi) // 2

        #if rank == 3:
            #print(f'{rank=} {lo=} {hi=} {mid=}')

        # only send if you're not sending to yourself and your rank is lo
        if rank == lo and rank != mid: # send data
            time.sleep(DELAY)


            localMid = (rank + hi) // 2           

            if rank == 2:
                print(f'SENDING: {rank=} {lo=} {mid=} {localMid=} {hi=}')

            splitIndex = len(data) // 2
            comm.send(data[splitIndex:], dest=localMid, tag=11)

            temp = data[splitIndex:]
            print(f'{rank=} sending {temp} to {localMid}')
            data = data[:splitIndex]
            #print(f'{rank=} has data {data=} {lo=} {localMid=} {hi=}')

        # only receive if you're not receiving from yourself and your rank is mid
        elif rank == mid and not received: # receive data

            if rank == 2:
                print(f'RECEIVING: {rank=} {lo=} {mid=} {hi=}')

            if lo == mid and lo != 0:
                localLo = lo - 1
                if rank == 2:
                    print(f'Locallo updated: {localLo=}')
            else:
                localLo = lo
                if rank == 2:
                    print(f'Locallo NOT updated: {localLo=}')

            received = True
            print(f'{rank=} expecting data from {localLo}')
            data = comm.recv(source=localLo, tag=11)
            print(f'{rank=} received {data=} from {localLo}')
            print(f'{rank=} has data {data=} {localLo=} {mid=} {hi=}')
            oldLo = lo
            oldHi = hi
            lo = rank
            hi = lo + len(data)
            #print(f'{rank=} {oldLo=} and {oldHi=} new_{lo=} and new_{hi=}')
            continue

        if mid < rank:
            lo = mid + 1
        else:
            hi = mid


    print(f'FINAL: {rank=} has {data=} {lo=} {hi=}')
    return data


tree_scatter()
