class Card:
    SUITS = ["Hearts", "Diamonds", "Clubs", "Spades"]
    RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]

    def __init__(self, suit, rank, face_up=False):
        self.suit = suit
        self.rank = rank            
        self.face_up = face_up

    @property
    def color(self):
        return "red" if self.suit in ("Hearts", "Diamonds") else "black"

    @property
    def key(self):
        return f"{self.rank}-{self.suit}"
    
    def flip(self):
        self.face_up = not self.face_up

    def __str__(self):
        if not self.face_up:
            return "[##]"
        return f"{Card.RANKS[self.rank - 1]}{self.suit[0]}"

    def __repr__(self):
        return f"Card({self.suit}, {self.rank}, {self.face_up})"

    def copy(self):
        return Card(self.suit, self.rank, self.face_up)