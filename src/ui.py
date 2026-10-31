from src.card import Card
from src.game import Game


def ask_int(prompt, low, high):
    try:
        value = int(input(prompt))
    except ValueError:
        return None
    if value < low or value > high:
        return None
    return value


def render(game):
    print()
    waste_top = game.waste.peek()
    print("Stock:", game.stock.size, "  Waste:", str(waste_top) if waste_top else "--",
          "(" + str(game.waste.size()) + ")", "  Moves:", game.moves)

    line = "Foundation: "
    for suit in Card.SUITS:
        top = game.foundation.piles.get(suit).peek()
        line += suit[0] + ":" + (str(top) if top else "--") + "  "
    print(line)
    print()

    header = ""
    cur = [None] * 7
    max_size = 1
    for i in range(7):
        header += ("  " + str(i + 1)).ljust(6)
        cur[i] = game.tableau.piles[i].head
        if game.tableau.piles[i].size > max_size:
            max_size = game.tableau.piles[i].size
    print(header)

    for row in range(max_size):
        line = ""
        for i in range(7):
            if cur[i]:
                text = str(cur[i].data)
                cur[i] = cur[i].next
            elif row == 0:
                text = "--"
            else:
                text = ""
            line += text.ljust(6)
        print(line)


def show_help():
    print("\n d=draw  m=move tableau->tableau  f=tableau->foundation")
    print(" w=waste->tableau  x=waste->foundation  u=undo  r=redo")
    print(" n=new game  h=help  q=quit")


def run():
    count = ask_int("Draw 1 or 3 cards? ", 1, 3)
    game = Game(3 if count == 3 else 1)
    show_help()

    while True:
        render(game)
        if game.is_won():
            print("\nYou won in", game.moves, "moves!")
            return

        cmd = input("\nCommand: ").strip().lower()
        ok = True

        if cmd == "d":
            ok = game.draw()
        elif cmd == "m":
            src = ask_int("From pile (1-7): ", 1, 7)
            dst = ask_int("To pile (1-7): ", 1, 7)
            n = ask_int("How many cards: ", 1, 13)
            ok = None not in (src, dst, n) and game.tableau_to_tableau(src - 1, dst - 1, n)
        elif cmd == "f":
            src = ask_int("From pile (1-7): ", 1, 7)
            ok = src is not None and game.tableau_to_foundation(src - 1)
        elif cmd == "w":
            dst = ask_int("To pile (1-7): ", 1, 7)
            ok = dst is not None and game.waste_to_tableau(dst - 1)
        elif cmd == "x":
            ok = game.waste_to_foundation()
        elif cmd == "u":
            ok = game.undo()
        elif cmd == "r":
            ok = game.redo()
        elif cmd == "n":
            game.new_game()
        elif cmd == "h":
            show_help()
        elif cmd == "q":
            return
        else:
            ok = False

        if not ok:
            print("Invalid move.")