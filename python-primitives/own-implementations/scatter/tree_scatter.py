from mpi4py import MPI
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
        print(f'INITIAL: Rank 0 has {data=}')

    lo = 0
    hi = size

    received = False

    while lo < hi:
        mid = (lo + hi) // 2

        # only send if you're not sending to yourself and your rank is lo
        if rank == lo and rank != mid and data: # send data
            time.sleep(DELAY)

            localMid = (rank + hi) // 2           
            splitIndex = len(data) // 2

            dataRightHalf = data[splitIndex:]
            dataLeftHalf = data[:splitIndex]
            print(f'SEND: {rank=} sending {dataRightHalf=} to {localMid} {lo=} {hi=} {mid=}')
            comm.send(dataRightHalf, dest=localMid, tag=11)

            data = dataLeftHalf

        # only receive if you're not receiving from yourself and your rank is mid
        elif rank == mid and not received: # receive data

            if lo == mid and lo != 0:
                localLo = lo - 1
            else:
                localLo = lo

            if localLo == rank: # for when l=h=rank=0 to stop an infinite loop
                hi = hi - 1
                print(f'SAME: {rank=} {localLo=} {lo=} {hi=}')
                continue

            if lo == rank:
                hi = hi - 1
                continue

            received = True

            #print(f'EXPECTED RECV: {rank=} expecting data from {localLo}')
            print(f'EXPECTED RECV: {rank=} expecting data from {lo}')
            data = comm.recv(source=localLo, tag=11)
            #print(f'RECV\'D: {rank=} received {data=} from {localLo}')
            print(f'RECV\'D: {rank=} received {data=} from {lo}')

            oldLo = lo
            oldHi = hi

            lo = rank
            hi = lo + len(data)
            print(f'{rank=} {oldLo=} and {oldHi=} new_{lo=} and new_{hi=} and {localLo=}')
            continue


        if mid < rank:
            lo = mid + 1
        else:
            hi = mid


    print(f'FINAL: {rank=} has {data=} {lo=} {hi=}')
    return data


tree_scatter()
