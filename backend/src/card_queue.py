from src.linked_list import Node

class CardQueue:
    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def enqueue(self, data):
        node = Node(data)
        if self.rear:
            self.rear.next = node
        else:
            self.front = node
        self.rear = node
        self.size += 1

    def dequeue(self):
        if not self.front:
            return None
        node = self.front
        self.front = node.next
        if not self.front:
            self.rear = None
        self.size -= 1
        return node.data

    def is_empty(self):
        return self.size == 0

    def push_front(self, data):
        node = Node(data)
        node.next = self.front
        self.front = node
        if self.rear is None:
            self.rear = node
        self.size += 1