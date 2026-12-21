from itertools import count
import queue
from typing import ClassVar
from shared.proto import base_pkt

class que_err(Exception):
    pass

class cmd_q:

    def __init__(self, maxsize: int = 0):
        self.que = queue.PriorityQueue(maxsize=maxsize)
        self.counter = count()

    def put(self, pkt: base_pkt) -> None:
        p = (
            pkt.header.priority_t,
            pkt.header.timestamp,
            next(self.counter),
            pkt,
        )

        try:
            self.que.put_nowait(p)
            return True
        except queue.Full:
            return False

    def get(self, timeout: float = 0.1) -> base_pkt | None:
        try:
            return self.que.get_nowait()[3]
        except queue.Empty:
            return None