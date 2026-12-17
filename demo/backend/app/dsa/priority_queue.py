"""
Priority Queue module for AURO Timetable Recovery.

Implements a Min-Heap based priority queue with stable FIFO tie-breaking
for scheduling and processing urgent recovery tasks.
"""

import heapq
from enum import IntEnum
from typing import Any


class PriorityLevel(IntEnum):
    EMERGENCY = 0  # sudden lab closure / immediate outage
    HIGH = 1       # faculty illness today / major room issue
    NORMAL = 2     # scheduled maintenance next week
    LOW = 3        # elective room change request


class PriorityQueue:
    """
    Min-Heap Priority Queue.
    Smaller priority numbers indicate higher urgency (0 = EMERGENCY, 3 = LOW).
    """

    def __init__(self):
        self._heap: list = []
        self._counter = 0

    def push(self, item: Any, priority: int = PriorityLevel.NORMAL):
        """Insert an item with an integer or PriorityLevel priority."""
        heapq.heappush(self._heap, (int(priority), self._counter, item))
        self._counter += 1

    def pop(self) -> Any:
        """Pop the highest priority item (lowest numerical priority value)."""
        if self.is_empty():
            raise IndexError("pop from empty priority queue")
        return heapq.heappop(self._heap)[2]

    def peek(self) -> Any:
        """View the highest priority item without removing it."""
        if self.is_empty():
            raise IndexError("peek from empty priority queue")
        return self._heap[0][2]

    def is_empty(self) -> bool:
        return len(self._heap) == 0

    def __len__(self) -> int:
        return len(self._heap)
