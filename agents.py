class Agent:
    def __init__(self, name, label, x, y, colour, health=100):
        self.name = name
        self.label = label
        self.x = x
        self.y = y
        self.colour = colour
        self.health = health

class John(Agent):
    def __init__(self, x, y):
        super().__init__("John Connor", "J", x, y, "blue")


class T800(Agent):
    def __init__(self, x, y):
        super().__init__("T-800", "T8", x, y, "green")

class T1000(Agent):
    def __init__(self, x, y):
        super().__init__("T-1000", "T1", x, y, "red")