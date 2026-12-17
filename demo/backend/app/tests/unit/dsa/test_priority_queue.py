import pytest
from app.dsa.priority_queue import PriorityQueue, PriorityLevel


def test_priority_queue_order():
    pq = PriorityQueue()
    pq.push("Maintenance task", priority=PriorityLevel.NORMAL)
    pq.push("Water leak in Lab 101", priority=PriorityLevel.EMERGENCY)
    pq.push("Faculty sick leave today", priority=PriorityLevel.HIGH)
    pq.push("Elective room swap", priority=PriorityLevel.LOW)

    assert len(pq) == 4
    # Lowest numerical value comes first
    assert pq.pop() == "Water leak in Lab 101"        # Priority 0
    assert pq.pop() == "Faculty sick leave today"    # Priority 1
    assert pq.pop() == "Maintenance task"            # Priority 2
    assert pq.pop() == "Elective room swap"          # Priority 3
    assert pq.is_empty()


def test_priority_queue_fifo_tie_breaking():
    pq = PriorityQueue()
    # Two tasks with same priority: should preserve FIFO order
    pq.push("Task Alpha", priority=PriorityLevel.HIGH)
    pq.push("Task Beta", priority=PriorityLevel.HIGH)

    assert pq.peek() == "Task Alpha"
    assert pq.pop() == "Task Alpha"
    assert pq.pop() == "Task Beta"


def test_priority_queue_empty_errors():
    pq = PriorityQueue()
    assert pq.is_empty()
    with pytest.raises(IndexError):
        pq.pop()
    with pytest.raises(IndexError):
        pq.peek()
