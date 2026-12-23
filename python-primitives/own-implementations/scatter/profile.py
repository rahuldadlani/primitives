from mpi4py import MPI

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

from naive_scatter import naive_scatter
from tree_scatter import tree_scatter

for name, fn in [('naive', naive_scatter), ('tree', tree_scatter)]:
    data = [i for i in range(size)] if rank == 0 else None

    comm.Barrier()                 # everyone starts together
    start = MPI.Wtime()
    data = fn(data)
    comm.Barrier()                 # wait until everyone has the data
    elapsed = MPI.Wtime() - start

    print(data)
    assert type(data) is int or (type(data) is list and len(data) == 1)
    if rank == 0:
        print(f"{name}: {elapsed:.2f}s")
