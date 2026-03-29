import threading
from typing import Any, Optional


class Node:
    """A node in a doubly linked list."""

    def __init__(self, key: Any, value: Any):
        """Initialize a node with a key and value.

        Args:
            key: The key of the item.
            value: The value of the item.
        """
        self.key = key
        self.value = value
        self.prev: Optional[Node] = None
        self.next: Optional[Node] = None


class LRUCache:
    """A thread-safe Least Recently Used (LRU) Cache."""

    def __init__(self, capacity: int):
        """Initialize the LRU Cache with a given capacity.

        Args:
            capacity: The maximum number of items the cache can hold.
        """
        if capacity <= 0:
            raise ValueError('Capacity must be greater than 0')

        self.capacity = capacity
        self.cache = {}
        # Dummy head and tail nodes to simplify operations
        self.head = Node(None, None)
        self.tail = Node(None, None)
        self.head.next = self.tail
        self.tail.prev = self.head
        self.lock = threading.Lock()

    def _remove(self, node: Node):
        """Remove a node from the linked list.

        Args:
            node: The node to remove.
        """
        prev_node = node.prev
        next_node = node.next
        if prev_node:
            prev_node.next = next_node
        if next_node:
            next_node.prev = prev_node

    def _add_to_tail(self, node: Node):
        """Add a node to the end of the linked list (most recently used).

        Args:
            node: The node to add.
        """
        last_node = self.tail.prev
        if last_node:
            last_node.next = node
            node.prev = last_node
            node.next = self.tail
            self.tail.prev = node

    def get(self, key: Any) -> Any:
        """Retrieve an item from the cache.

        Moves the retrieved item to the most recently used position.

        Args:
            key: The key of the item to retrieve.

        Returns:
            The value associated with the key, or None if the key is not in the cache.
        """
        with self.lock:
            if key in self.cache:
                node = self.cache[key]
                self._remove(node)
                self._add_to_tail(node)
                return node.value
            return None

    def put(self, key: Any, value: Any):
        """Insert or update an item in the cache.

        Moves the item to the most recently used position.
        If the cache is at capacity, the least recently used item is evicted.

        Args:
            key: The key of the item.
            value: The value of the item.
        """
        with self.lock:
            if key in self.cache:
                self._remove(self.cache[key])
            elif len(self.cache) >= self.capacity:
                # Evict least recently used (the one after head)
                lru_node = self.head.next
                if lru_node and lru_node != self.tail:
                    self._remove(lru_node)
                    if lru_node.key in self.cache:
                        del self.cache[lru_node.key]

            new_node = Node(key, value)
            self._add_to_tail(new_node)
            self.cache[key] = new_node

    def __len__(self) -> int:
        """Return the current number of items in the cache.

        Returns:
            The number of items in the cache.
        """
        with self.lock:
            return len(self.cache)
