from mpi4py import MPI

comm = MPI.COMM_WORLD
rank = comm.Get_rank()


if rank == 0:
    data = [[1,2],[2],[3,34,564],[4,1,12,1,2]]
else:
    data = None

data = comm.scatter(data, root=0)

print(f'{rank=} recieved {data=} from source=0')
