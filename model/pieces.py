import random


# fiecare piesa incepe din coltul din stanga sus
# e incadrata intr un dreptunghi
# toate formele posibile sunt definite aici
# colectie de tupluri
SHAPES = (
    ("dot", ((1,),)),
    ("pair", ((1, 1),)),
    ("pair_v", ((1,), (1,))),
    ("line_3", ((1, 1, 1),)),
    ("line_3_v", ((1,), (1,), (1,))),
    ("line_4", ((1, 1, 1, 1),)),
    ("line_4_v", ((1,), (1,), (1,), (1,))),
    ("line_5", ((1, 1, 1, 1, 1),)),
    ("line_5_v", ((1,), (1,), (1,), (1,), (1,))),
    ("square_2", ((1, 1), (1, 1))),
    ("square_3", ((1, 1, 1), (1, 1, 1), (1, 1, 1))),
    ("corner", ((1, 0), (1, 1))),
    ("corner_up", ((1, 1), (0, 1))),
    ("long_corner", ((1, 0, 0), (1, 0, 0), (1, 1, 1))),
    ("long_corner_up", ((1, 1, 1), (0, 0, 1), (0, 0, 1))),
    ("tee", ((1, 1, 1), (0, 1, 0))),
    ("tee_up", ((0, 1, 0), (1, 1, 1))),
    ("zigzag", ((0, 1, 1), (1, 1, 0))),
    ("zagzig", ((1, 1, 0), (0, 1, 1))),
    ("rectangle", ((1, 1, 1), (1, 1, 1))),
)

# culori posibile
COLOR_COUNT = 6

class Piece:
    # initializeaza piesa
    def __init__(self, name, shape, color):
        self.name = name
        self.height = len(shape)
        self.width = len(shape[0])
        self.color = color
        # coordonatele celulelor
        self.cells = []
        for row in range(self.height):
            for col in range(self.width):
                if shape[row][col]:
                    self.cells.append((row, col))

# genereaza piese aleatoriu
class PieceFactory:
    def __init__(self, seed=None):
        self.random = random.Random(seed)

    def spawn_hand(self, count=3):
        # genereaza o runda cu 3 piese
        hand = []
        for name, shape in self.random.sample(SHAPES, count):
            # culoarea aleatoare a piesei
            color = self.random.randint(1, COLOR_COUNT)
            # creeaza obiectul piesei si il adauga in runda
            hand.append(Piece(name, shape, color))
        return hand
