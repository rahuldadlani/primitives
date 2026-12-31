from mpi4py import MPI
import time

def tree_scatter(data=None):
    DELAY = 0.1
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    # DEBUGGING FLAGS
    EXPECTED_RECV = False
    RECVD_LO = False
    RECVD = False
    SEND = False
    SAME = False
    INITIAL = False
    FINAL = False
    NEW_LO_HI = False
    ALL_RANKS = [i for i in range(size)]
    RANKS = ALL_RANKS


    if rank == 0:
        if data == 0:
            print('No data to split!')
            return

        data = [i for i in range(size)]
        if INITIAL and rank in RANKS: print(f'INITIAL: Rank 0 has {data=}')

    lo = 0
    hi = size

    received = False

    while lo < hi:
        mid = (lo + hi) // 2

        # only send if you're not sending to yourself and your rank is lo
        if rank == lo and rank != mid: # send data
            time.sleep(DELAY)

            splitIndex = len(data) // 2

            dataRightHalf = data[splitIndex:]
            dataLeftHalf = data[:splitIndex]
            if SEND and rank in RANKS: print(f'SEND: {rank=} sending {dataRightHalf=} to {lo=} {hi=} {mid=}')
            comm.send(dataRightHalf, dest=mid, tag=11)

            data = dataLeftHalf

        # only receive if you're not receiving from yourself and your rank is mid
        elif rank == mid and not received: # receive data

            localLo = lo

            if RECVD_LO and rank in RANKS: print(f'{rank=} {lo=} and {hi=} {size=}')

            if localLo == rank: # for when l=h=rank=0 to stop an infinite loop
                hi = hi - 1
                if SAME and rank in RANKS: print(f'SAME: {rank=} {localLo=} {lo=} {hi=}')
                continue

            received = True

            #print(f'EXPECTED RECV: {rank=} expecting data from {localLo}')

            if EXPECTED_RECV and rank in RANKS: print(f'EXPECTED RECV: {rank=} expecting data from {localLo}')
            data = comm.recv(source=localLo, tag=11)
            #print(f'RECV\'D: {rank=} received {data=} from {localLo}')
            if RECVD and rank in RANKS: print(f'RECV\'D: {rank=} received {data=} from {lo}')

            lo = rank
            hi = lo + len(data)
            if NEW_LO_HI and rank in RANKS: print(f'{rank=} {lo=} {hi=}')
            continue


        if mid < rank:
            lo = mid
        else:
            hi = mid


    if FINAL and rank in RANKS: print(f'FINAL: {rank=} has {data=} {lo=} {hi=}')
    return data


tree_scatter()
