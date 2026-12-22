from mpi4py import MPI

comm = MPI.COMM_WORLD
rank = comm.Get_rank()


if rank == 0:
    comm.send("hi", dest=1, tag=11)
    print(f'{rank=} send \"hi\" to dest=1')
else:
    data = comm.recv(source=0, tag=11)
    print(f'{rank=} recieved {data=} from source=0')

print(rank)
