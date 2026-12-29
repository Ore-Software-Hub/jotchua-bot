class UserModel:

    def __init__(self, username: str, id: str, level: int = 0, xp: int = 0, money: int = 0,xp_limit: int = 100):
        self.username = username
        self.id = id
        self.level = level
        self.xp = xp
        self.money = money
        self.xp_limit = xp_limit

    def add_xp(self, points: int):
        self.xp += points

        while self.xp >= self.xp_limit:
            self.level_up()

    def level_up(self):
        self.level += 1
        self.xp_limit = 100 * (self.level + 1) ** 2
