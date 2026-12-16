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

def fight_sum(a, b, stats):
    total_a = sum(a[s] for s in stats)
    total_b = sum(b[s] for s in stats)
    if total_a == total_b:
        return None
    return a if total_a > total_b else b

def resolve(a, b, stat, reverse=False, extra=None):
    if extra is not None:
        winner = fight_sum(a, b, [stat, extra])
    else:
        winner = fight(a, b, stat, reverse)
    if winner is not None:
        return winner, "stat"
    
    others = []
    for s in STATS:
        if s != stat and s != None:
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
    extra = None
    if card is not None and card["id"] == "double":
        extra = random.choice([s for s in STATS if s != stat])
    winner, how = resolve(a, b, stat, reverse, extra)
    return {"a": a, "b": b, "stat": stat, "winner": winner, "how": how, "reverse": reverse, "extra": extra}

def report(r):
    a = r["a"]
    b = r["b"]
    stat = r["stat"]
    winner = r["winner"]
    stats = [stat]
    if r["extra"] is not None:
        stats.append(r["extra"])
    total_a = sum(a[s] for s in stats)
    total_b = sum(b[s] for s in stats)
    names = "＋".join(STAT_NAMES[s] for s in stats)
    text = f"比{names}：{a['name']} {total_a} 對 {b['name']} {total_b}，{winner['name']} 勝"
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
    for _ in range(3):
        print(report(play_match(a, b, "health", {"id": "double"})))
    print(report(play_match(a, b, "health")))
    print(report(play_match(a, b, "health", {"id": "reverse"})))