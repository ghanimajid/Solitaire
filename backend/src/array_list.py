class ArrayList:
    def __init__(self, capacity=52):
        self.items = [None] * capacity
        self.count = 0

    def append(self, item):
        if self.count == len(self.items):          
            bigger = [None] * (len(self.items) * 2)
            for i in range(self.count):
                bigger[i] = self.items[i]
            self.items = bigger
        self.items[self.count] = item
        self.count += 1

    def get(self, i):
        if i < 0 or i >= self.count:
            return None
        return self.items[i]

    def set(self, i, item):
        if 0 <= i < self.count:
            self.items[i] = item

    def pop(self):
        if self.count == 0:
            return None
        self.count -= 1
        item = self.items[self.count]
        self.items[self.count] = None
        return item

    def size(self):
        return self.count

    def is_empty(self):
        return self.count == 0

    def __len__(self):
        return self.count