from mpi4py import MPI

def ring_all_gather(data=None):

    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    data = [[rank]]

    if size == 1:
        print(f'FINAL: {rank=} has {data=}')
        return data

    while len(data) != size:
        comm.send(data[-1], dest=(rank + 1) % size, tag=11)
        data.append(comm.recv(source=(rank - 1) % size, tag=11))


    print(f'FINAL: {rank=} has {data=}')
    return data

ring_all_gather()
