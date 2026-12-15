import random

STATS = ["health", "guilt", "satisfaction"]
STAT_NAMES = {"health": "健康", "guilt": "罪惡感", "satisfaction": "滿足感"}
BONUS_BY_ROUND = {8: 2, 4: 1, 2: 0}

def fight(a, b, stat):
    if a[stat] > b[stat]:
        return a
    elif a[stat] < b[stat]:
        return b
    else:
        return None

def resolve(a, b, stat):
    winner = fight(a, b, stat)
    if winner is not None:
        return winner, "stat"
    
    others = []
    for s in STATS:
        if s != stat:
            others.append(s)
    random.shuffle(others)

    for s in others:
        if a[s] > b[s]:
            return a, "overtime"
        elif a[s] < b[s]:
            return b, "overtime"
    
    return random.choice([a, b]), "coin"

def play_round(fighters):
    winners = []
    for i in range(0, len(fighters), 2):
        a = fighters[i]
        b = fighters[i + 1]
        stat = random.choice(STATS)                   
        winner, how = resolve(a, b, stat)              
        print(f"比{STAT_NAMES[stat]}：{a['name']} {a[stat]} 對 {b['name']} {b[stat]}，{winner['name']} 勝")
        winners.append(winner)

    return winners

def play_match(a, b, stat):
    winner, how = resolve(a, b, stat)
    return {"a": a, "b": b, "stat": stat, "winner": winner, "how": how}

def report(r):
    a = r["a"]
    b = r["b"]
    stat = r["stat"]
    winner = r["winner"]
    return f"比{STAT_NAMES[stat]}：{a['name']} {a[stat]} 對 {b['name']} {b[stat]}，{winner['name']} 勝"

def add_bonus(food, amount):
    new_food = dict(food)
    for _ in range(amount):
        s = random.choice(STATS)
        new_food[s] = min(new_food[s] + 1, 15)
    return new_food

def apply_bonus(lineup, bonus_types, amount):
    result = []
    for food in lineup:
        if food["type"] in bonus_types:
            result.append(add_bonus(food, amount))
        else:
            result.append(food)
    return result

if __name__ == "__main__":
    from foods import load_foods
    foods = load_foods("data/foods.csv")
    f = {"name": "測試", "health": 5, "guilt": 14, "satisfaction": 9}
    lineup = foods[:8]
    new_lineup = apply_bonus(lineup, ["湯", "麵"], 2)
    for old, new in zip(lineup, new_lineup):
        old_total = old["health"] + old["guilt"] + old["satisfaction"]
        new_total = new["health"] + new["guilt"] + new["satisfaction"]
        print(old["name"], old["type"], old_total, "→", new_total)