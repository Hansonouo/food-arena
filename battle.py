import random

STATS = ["health", "guilt", "satisfaction"]
STAT_NAMES = {"health": "健康", "guilt": "罪惡感", "satisfaction": "滿足感"}
BONUS_BY_ROUND = {8: 2, 4: 1, 2: 0}

def fight(a, b, stat, reverse=False):
    if a[stat] == b[stat]:
        return None
    a_wins = a[stat] > b[stat]
    if reverse:
        a_wins = a[stat] < b[stat]
    return a if a_wins else b

def resolve(a, b, stat, reverse=False):
    winner = fight(a, b, stat, reverse)
    if winner is not None:
        return winner, "stat"
    
    others = []
    for s in STATS:
        if s != stat:
            others.append(s)
    random.shuffle(others)

    for s in others:
        winner = fight(a, b, s, reverse)
        if winner is not None:
            return winner, "overtime"
    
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

def play_match(a, b, stat, card=None):
    reverse = card is not None and card["id"] == "reverse"
    winner, how = resolve(a, b, stat, reverse)
    return {"a": a, "b": b, "stat": stat, "winner": winner, "how": how, "reverse": reverse}

def report(r):
    a = r["a"]
    b = r["b"]
    stat = r["stat"]
    winner = r["winner"]
    text = f"比{STAT_NAMES[stat]}：{a['name']} {a[stat]} 對 {b['name']} {b[stat]}，{winner['name']} 勝"
    if r["reverse"]:
        text = text + "（顛倒乾坤：低者勝）"
    return text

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
    a = {"name": "A", "health": 10, "guilt": 5, "satisfaction": 13}
    b = {"name": "B", "health": 4, "guilt": 9, "satisfaction": 15}
    print(resolve(a, b, "health")[0]["name"])
    print(resolve(a, b, "health", True)[0]["name"])
    c = {"name": "C", "health": 6, "guilt": 5, "satisfaction": 13}
    d = {"name": "D", "health": 6, "guilt": 9, "satisfaction": 15}
    print(resolve(c, d, "health")[0]["name"])
    print(resolve(c, d, "health", True)[0]["name"])