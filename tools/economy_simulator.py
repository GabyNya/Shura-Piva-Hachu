"""Small deterministic economy simulator for tuning the early clicker."""
from dataclasses import dataclass
@dataclass
class Player:
    coins: float = 0.0
    tap_power: float = 1.0
    passive: float = 0.0
    taps_per_minute: int = 30
    def minute(self):
        taps = self.taps_per_minute
        criticals = taps // 17
        self.coins += taps * self.tap_power + criticals * self.tap_power * 4 + self.passive * 60
    def buy(self):
        if self.coins >= 100:
            self.coins -= 100
            self.passive += 1
        if self.coins >= 50:
            self.coins -= 50
            self.tap_power += 1
def simulate(days=30, minutes_per_day=30):
    p = Player()
    rows=[]
    for day in range(1, days+1):
        for _ in range(minutes_per_day):
            p.minute(); p.buy()
        rows.append((day, round(p.coins), round(p.tap_power,1), round(p.passive,1)))
    return rows
if __name__ == '__main__':
    for row in simulate(): print('day=%02d coins=%d tap=%s passive=%s' % row)
