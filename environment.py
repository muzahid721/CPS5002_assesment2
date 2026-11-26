class Environment:
    def __init__(self, size=20):
        self.size = size
        self.safe_zone = (18, 1)
        self.grid =[[0] * size for _ in range(size)]
        self.add_walls()
        self.add_mud()

    def add_walls(self):
        # (x, y, width, height)
        blocks = [(3, 3, 4, 2), (9, 2, 2, 5), (13, 4, 4, 2), (2, 9, 3, 4), (7, 10, 5, 2), (14, 9, 2, 5), (4, 16, 5, 2), (11, 15, 3, 3)]
        for x, y, w, h in blocks:
            for i in range(x, x + w):
                for j in range(y, y + h):
                    self.grid[j][i] = 1  

    def is_walkable(self, x, y):
        if x < 0 or y < 0 or x >= self.size or y >= self.size:
            return False # grid is outside.
        return self.grid[y][x] == 0

    def add_mud(self):
        self.mud = set()
        for x, y, w, h in [(1, 6, 6, 3), (10, 12, 4, 2), (15, 1, 2, 6)]:
            for i in range(x, x + w):
                for j in range(y, y + h):
                    if self.grid[j][i] == 0 and (i, j) != self.safe_zone:
                        self.mud.add((i, j))

    def cost(self, x, y):
        return 3 if (x, y) in self.mud else 1