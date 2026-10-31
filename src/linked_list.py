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

    def peek(self):                      # top card 
        return self.tail.data if self.tail else None

    def get_at(self, index):             # card at position index (0 = bottom)
        cur = self.head
        for _ in range(index):
            cur = cur.next
        return cur.data

    def split_from(self, index):         # detach cards from index to end, return them as a new list
        if index < 0 or index >= self.size:
            return None
        run = LinkedList()
        if index == 0:
            run.head, run.tail = self.head, self.tail
            self.head = self.tail = None
        else:
            prev = self.head
            for _ in range(index - 1):
                prev = prev.next
            run.head, run.tail = prev.next, self.tail
            prev.next = None
            self.tail = prev
        run.size = self.size - index
        self.size = index
        return run

    def extend(self, other):             # attach another list to the end
        if other.head is None:
            return
        if self.head is None:
            self.head = other.head
        else:
            self.tail.next = other.head
        self.tail = other.tail
        self.size += other.size
        other.head = other.tail = None
        other.size = 0