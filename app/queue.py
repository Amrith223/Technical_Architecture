from collections import deque

# Bounded queue — holds up to 100,000 signals in memory
# If it fills up, oldest signal is dropped automatically (no crash)
signal_queue = deque(maxlen=100_000)

def push(signal: dict):
    signal_queue.append(signal)

def pop():
    if signal_queue:
        return signal_queue.popleft()
    return None

def size():
    return len(signal_queue)