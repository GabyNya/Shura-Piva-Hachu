import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from economy_simulator import Player, simulate
def test_click_and_critical():
    p=Player(); p.minute(); assert p.coins > 30
def test_passive_income():
    p=Player(passive=2); p.minute(); assert p.coins >= 120
def test_month_progression():
    rows=simulate(30,30); assert len(rows)==30 and rows[-1][1] > rows[0][1]
if __name__ == "__main__":
    test_click_and_critical(); test_passive_income(); test_month_progression()
    print("3 economy tests passed")
