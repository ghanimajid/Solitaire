class _Entry:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.next = None

class HashMap:
    def __init__(self, capacity=53):
        self.capacity = capacity
        self.buckets = [None] * capacity
        self.size = 0

    def _hash(self, key):
        h = 0
        for ch in key:
            h = (h * 31 + ord(ch)) % self.capacity
        return h

    def put(self, key, value):
        i = self._hash(key)
        cur = self.buckets[i]
        while cur:
            if cur.key == key:
                cur.value = value          # update existing
                return
            cur = cur.next
        entry = _Entry(key, value)
        entry.next = self.buckets[i]       # insert at bucket head
        self.buckets[i] = entry
        self.size += 1

    def get(self, key, default=None):
        cur = self.buckets[self._hash(key)]
        while cur:
            if cur.key == key:
                return cur.value
            cur = cur.next
        return default