from mpi4py import MPI

comm = MPI.COMM_WORLD
rank = comm.Get_rank()

if rank == 0:
    data = "hi"
else:
    data = None

data = comm.bcast(data, root=0)
print(f'{rank=} recieved {data=} from source=0')
