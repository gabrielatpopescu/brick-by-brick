# main placeholder
from model.board import Board
from model.pieces import Piece, PieceFactory


def main():
    board = Board()
    piece = Piece("dot", ((1,),), 1)

    if not board.can_place(piece, 0, 0):
        raise SystemExit("piesa nu poate fi pusa pe tabla goala")
    board.place_piece(piece, 0, 0)
    if board.can_place(piece, 0, 0):
        raise SystemExit("piesa nu ar trebui sa incapa pe o pozitie ocupata")

    hand = PieceFactory(seed=1).spawn_hand()
    if len(hand) != 3:
        raise SystemExit("runda trebuie sa aiba trei piese")
    if len({piece.name for piece in hand}) != 3:
        raise SystemExit("piesele din mana trebuie sa fie diferite")

    print("Logica functioneaza")


if __name__ == "__main__":
    main()
