from src.array_list import ArrayList

class Stack:
    def __init__(self):
        self._items = ArrayList()

    def push(self, item):
        self._items.append(item)

    def pop(self):
        return self._items.pop()

    def peek(self):
        return self._items.get(self._items.size() - 1)

    def is_empty(self):
        return self._items.is_empty()

    def size(self):
        return self._items.size()
    
    def get_at(self, i):
        return self._items.get(i)