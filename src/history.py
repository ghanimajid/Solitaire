from src.stack import Stack

class MoveRecord:
    def __init__(self, kind, src=0, dst=0, count=0, flipped=False, card=None, points=0):
        self.kind = kind          
        self.src = src
        self.dst = dst
        self.count = count
        self.flipped = flipped
        self.card = card
        self.points = points

class History:
    def __init__(self):
        self.undo_stack = Stack()
        self.redo_stack = Stack()

    def record(self, rec):
        self.undo_stack.push(rec)
        self.redo_stack = Stack()    