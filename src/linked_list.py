class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class LinkedList:
    def __init__(self):
        self.head = None
        self.size = 0

    def append(self, data):          # add to bottom of the pile's end (top card)
        node = Node(data)
        if not self.head:
            self.head = node
        else:
            cur = self.head
            while cur.next:
                cur = cur.next
            cur.next = node
        self.size += 1

    def pop(self):                   # remove the last (top) card
        if not self.head:
            return None
        if not self.head.next:
            data = self.head.data
            self.head = None
        else:
            cur = self.head
            while cur.next.next:
                cur = cur.next
            data = cur.next.data
            cur.next = None
        self.size -= 1
        return data

