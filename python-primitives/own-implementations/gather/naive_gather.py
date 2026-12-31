from mpi4py import MPI

def naive_scatter(data=None):

    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    if rank == 0:
        data = [0]

    else:
        data = [rank]


    if rank == 0:
        for i in range(1, size):
            print(f'{rank=} expecting from rank={i}')
            recvd_data = comm.recv(source=i, tag=11)
            for elem in recvd_data:
                data.append(elem)

            print(f'{rank=} received {data=} from rank={i}')

    else:
        if rank - 1 > 0:
            print(f'{rank=} waiting from confirmation from {rank - 1}')
            comm.recv(source=rank - 1, tag=11)
            print(f'{rank=} received from confirmation from {rank - 1}')

        print(f'{rank=} sending {data=} to 0')
        comm.send(data, dest=0, tag=11)

        if rank + 1 < size:
            comm.send(True, dest=rank + 1, tag=11)


    if rank == 0:
        print(f'FINAL: {rank=} has {data=}')
        return data


naive_scatter()
