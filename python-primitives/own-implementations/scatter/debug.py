from math import log, ceil
import sys

def sendersList(size, k):
    senders = []
    for rank in range(size):
        if rank % 2**(k+1) == 0:
            senders.append(rank) 
    
    return senders

def sendMappingMap(senders, k):
    sendMapping = {}

    for rank in senders:
        sendMapping[rank] = rank + 2**k

    sendMapping = list(zip(sendMapping.keys(), sendMapping.values()))
    sendMapping.sort()
    return sendMapping

def receiversList(size, k):
    receivers = []
    for rank in range(size):
        if (rank - 2**k) % 2**(k+1) == 0: 
            receivers.append(rank)

    return receivers

def generateValues(size): 
    print()
    print(f'ranks= {[_ for _ in range(size)]}')
    for k in reversed(range(ceil(log(size, 2)))):
        print()
        print(f'------ {k=} ------')
        senders = sendersList(size, k)
        print(f'{senders=}')
        sendMapping = sendMappingMap(senders, k)
        print(f'{sendMapping=}')
        receivers = receiversList(size, k)
        print(f'{receivers=}')

generateValues(int(sys.argv[1]))
