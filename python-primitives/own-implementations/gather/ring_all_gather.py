from mpi4py import MPI

def ring_all_gather(data=None):

    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    data = [None for _ in range(size)]
    data[rank] = [rank]

    for i in range(0, size - 1):
        if rank % 2 == 0:
            comm.send(data[(rank + i) % size], dest=(rank - 1) % size, tag=11)
            data[(rank + i + 1) % size] = comm.recv(source=(rank + 1) % size, tag=11)
        else:
            data[(rank + i + 1) % size] = comm.recv(source=(rank + 1) % size, tag=11)
            comm.send(data[(rank + i) % size], dest=(rank - 1) % size, tag=11)

    print(f'FINAL: {rank=} has {data=}')
    return data

ring_all_gather()
