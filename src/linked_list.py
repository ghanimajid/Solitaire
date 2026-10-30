class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class LinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def append(self, data):          # add to bottom of the pile's end
        node = Node(data)
        if not self.head:
           self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def pop(self):                   # remove the last card
        if not self.head:
            return None
        data = self.tail.data
        if self.head is self.tail:   # only one node left
            self.head = self.tail = None
        else:
            cur = self.head
            while cur.next is not self.tail:   # find the node before the tail
                cur = cur.next
            cur.next = None
            self.tail = cur                    # move tail back one node
        self.size -= 1
        return data

