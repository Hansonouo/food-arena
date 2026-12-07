import random

STATS = ["health", "guilt", "satisfaction"]
STAT_NAMES = {"health": "健康", "guilt": "罪惡感", "satisfaction": "滿足感"}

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

def play_match(a, b):
    stat = random.choice(STATS)
    winner, how = resolve(a, b, stat)
    return {"a": a, "b": b, "stat": stat, "winner": winner, "how": how}

def report(r):
    a = r["a"]
    b = r["b"]
    stat = r["stat"]
    winner = r["winner"]
    return f"比{STAT_NAMES[stat]}：{a['name']} {a[stat]} 對 {b['name']} {b[stat]}，{winner['name']} 勝"

if __name__ == "__main__":
    from foods import load_foods
    foods = load_foods("data/foods.csv")
    r = play_match(foods[0], foods[1])
    print(report(r))