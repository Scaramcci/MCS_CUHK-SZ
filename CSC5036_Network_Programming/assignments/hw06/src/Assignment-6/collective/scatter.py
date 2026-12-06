#!/usr/bin/env python3
"""
CSC4303 Assignment-6 — Scatter

API contract:
    scatter(comm, data, root=0) -> bytes
    - comm:  a Comm object (see network/comm.py)
    - data:  bytes on root (length must be divisible by N), None on others
    - root:  rank that holds the data
    - Returns: bytes — this rank's chunk (length = len(data) / N)
"""


def scatter(comm, data, root=0):
    """
    Scatter: root splits data into N equal chunks and sends chunk i to rank i.

    Cost model: (N-1) * (alpha + n/N * beta)

    Args:
        comm:  Comm object
        data:  bytes on root (length must be divisible by N), None on others
        root:  rank that holds the data
    Returns: bytes — this rank's chunk (length = len(data) / N)

    TODO: Implement this function (~8-10 lines).
    Hints:
      - Root: split data into N chunks, send chunk i to rank i, keep own chunk.
      - Non-root: receive from root.
    """
    # ── YOUR CODE HERE ──
    rank, size = comm.rank(), comm.size()
    if rank != root:
        return comm.recv(root)
    if len(data) % size:
        raise ValueError("data length must be divisible by communicator size")
    chunk = len(data) // size
    for dest in range(size):
        if dest != root:
            comm.send(dest, data[dest * chunk:(dest + 1) * chunk])
    return data[root * chunk:(root + 1) * chunk]
