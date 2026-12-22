from mpi4py import MPI

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

from naive_broadcast import naive_broadcast
from tree_broadcast import tree_broadcast

for name, fn in [('naive', naive_broadcast), ('tree', tree_broadcast)]:
    data = [1, 2, 3] if rank == 0 else None

    comm.Barrier()                 # everyone starts together
    start = MPI.Wtime()
    data = fn(data)
    comm.Barrier()                 # wait until everyone has the data
    elapsed = MPI.Wtime() - start

    assert data == [1, 2, 3]
    if rank == 0:
        print(f"{name}: {elapsed:.2f}s")
