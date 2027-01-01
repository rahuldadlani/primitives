from mpi4py import MPI

def naive_reduce(data=None):
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    data = [10**rank * (i + 1) for i in range(size)]

    if rank == 0:
        for i in range(1, size):
            recvd_data = comm.recv(source=i, tag=11)

            for i in range(len(recvd_data)):
                data[i] += recvd_data[i]

    else:
        comm.send(data, dest=0, tag=11)

    print(f'FINAL: {rank=} has {data=}')
    return data


naive_reduce()
