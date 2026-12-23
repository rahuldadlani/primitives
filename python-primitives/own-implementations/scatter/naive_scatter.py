from mpi4py import MPI

def naive_scatter(data=None):
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    if rank == 0:
        data = [i for i in range(size)]
        print(f'{data=}')

        for i in range(1, size):
                comm.send(data[i], dest=i, tag=11)

        data = data[0]
        print(f'{rank=} has {data=}')

    else:
        data = comm.recv(source=0, tag=11)
        print(f'{rank=} received {data=}')

    return data

naive_scatter()
