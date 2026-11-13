class Agent:
    def __init__(self, name, label, x, y, colour, health=100):
        self.name = name
        self.label = label
        self.x = x
        self.y = y
        self.colour = colour
        self.health = health

    def move(self, dx, dy, env):
        new_x = self.x + dx
        new_y = self.y + dy
        if env.is_walkable(new_x, new_y):
            self.x = new_x
            self.y = new_y
            return True
        return False

class John(Agent):
    def __init__(self, x, y):
        super().__init__("John Connor", "J", x, y, "blue")


class T800(Agent):
    def __init__(self, x, y):
        super().__init__("T-800", "T8", x, y, "green")

class T1000(Agent):
    def __init__(self, x, y):
        super().__init__("T-1000", "T1", x, y, "red")