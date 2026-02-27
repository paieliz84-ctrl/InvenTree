import threading
import random
import time
from cache import LRUCache

def worker(cache, worker_id, num_ops):
    """Worker thread that performs random operations on the cache."""
    print(f"Worker {worker_id} starting...")
    for i in range(num_ops):
        op = random.choice(['put', 'get'])
        key = random.randint(1, 20)  # Use a small range of keys to induce contention and evictions
        if op == 'put':
            value = f"val-{worker_id}-{i}"
            cache.put(key, value)
        else:
            cache.get(key)

        # Occasional short sleep to simulate real-world usage and yield
        if i % 10 == 0:
            time.sleep(0.001)
    print(f"Worker {worker_id} finished.")

def run_simulation():
    capacity = 10
    cache = LRUCache(capacity)
    num_threads = 5
    ops_per_thread = 1000

    threads = []
    for i in range(num_threads):
        t = threading.Thread(target=worker, args=(cache, i, ops_per_thread))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    print(f"\nSimulation complete.")
    print(f"Final cache size: {len(cache)}")

    # Assertions to verify correctness
    assert len(cache) <= capacity, f"Cache size {len(cache)} exceeds capacity {capacity}"

    # Verify internal consistency of the doubly linked list
    with cache.lock:
        current = cache.head
        count = 0
        while current.next:
            next_node = current.next
            assert next_node.prev == current, "Linked list backward pointer is broken"
            current = next_node
            if current != cache.tail:
                count += 1
                assert current.key in cache.cache, f"Key {current.key} in list but not in hash map"

        assert current == cache.tail, "Linked list does not end at tail"
        assert count == len(cache.cache), f"List length {count} does not match hash map size {len(cache.cache)}"

    print("All assertions passed!")

if __name__ == "__main__":
    run_simulation()
