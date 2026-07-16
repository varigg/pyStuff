"""Stock price tracker that accepts out-of-order updates and corrections.

A naive tracker would rescan all records for every maximum()/minimum()
call. This design combines data structures so every operation stays fast:

- a dict maps timestamp -> price and is the single source of truth,
- the latest timestamp is tracked separately for current(),
- a max heap and a min heap answer maximum()/minimum(); corrected prices
  leave stale entries behind, which are discarded lazily when they surface
  at the top of a heap.

Time complexities: update() O(log n), current() O(1), maximum() and
minimum() O(log n) amortized. Space is O(u) for u updates, since corrected
entries linger in the heaps until they surface.
"""

import heapq


class StockPrice:
    def __init__(self) -> None:
        self.timestamp_to_price: dict[int, int] = {}
        self.latest_timestamp: int = 0
        self.max_heap: list[tuple[int, int]] = []  # (-price, timestamp)
        self.min_heap: list[tuple[int, int]] = []  # (price, timestamp)

    def update(self, timestamp: int, price: int) -> None:
        """Record the price at a timestamp, correcting any earlier record."""
        self.timestamp_to_price[timestamp] = price
        self.latest_timestamp = max(self.latest_timestamp, timestamp)
        # Stale entries for a corrected timestamp are not removed here;
        # maximum()/minimum() discard them lazily.
        heapq.heappush(self.max_heap, (-price, timestamp))
        heapq.heappush(self.min_heap, (price, timestamp))

    def current(self) -> int:
        """Return the price at the latest recorded timestamp."""
        if not self.timestamp_to_price:
            raise ValueError("no prices recorded")
        return self.timestamp_to_price[self.latest_timestamp]

    def maximum(self) -> int:
        """Return the highest current price across all timestamps."""
        while self.max_heap:
            neg_price, timestamp = self.max_heap[0]
            if self.timestamp_to_price[timestamp] == -neg_price:
                return -neg_price
            heapq.heappop(self.max_heap)  # corrected away, discard
        raise ValueError("no prices recorded")

    def minimum(self) -> int:
        """Return the lowest current price across all timestamps."""
        while self.min_heap:
            price, timestamp = self.min_heap[0]
            if self.timestamp_to_price[timestamp] == price:
                return price
            heapq.heappop(self.min_heap)  # corrected away, discard
        raise ValueError("no prices recorded")
