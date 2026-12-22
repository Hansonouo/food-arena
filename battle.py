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
        return winner, "stat", stat
    
    others = []
    for s in STATS:
        if s != stat and s != extra:
            others.append(s)
    random.shuffle(others)

    for s in others:
        winner = fight(a, b, s, reverse)
        if winner is not None:
            return winner, "overtime", s
    
    return random.choice([a, b]), "coin", None

def play_match(a, b, stat, card=None, side=None):
    card_id = card["id"] if card is not None else None
    reverse = card_id == "reverse"
    extra = None
    if card_id == "double":
        extra = random.choice([s for s in STATS if s != stat])

    a_adj = dict(a)
    b_adj = dict(b)
    target = a_adj if side == 0 else b_adj
    if card_id == "boost":
        target[stat] += 3
    elif card_id == "gamble":
        target[stat] = random.randint(1, 15)
    elif card_id == "swap_stat":
        other = random.choice([s for s in STATS if s != stat])
        target[stat] = target[other]

    winner_adj, how, used_stat = resolve(a_adj, b_adj, stat, reverse, extra)
    winner = a if winner_adj is a_adj else b
    return {"a": a, "b": b, "a_adj": a_adj, "b_adj": b_adj, "stat": stat,
            "winner": winner, "how": how, "reverse": reverse, "extra": extra,
            "used_stat": used_stat}

def report(r):
    a = r["a_adj"]
    b = r["b_adj"]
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
    c = {"name": "C", "health": 6, "guilt": 5, "satisfaction": 13}
    d = {"name": "D", "health": 6, "guilt": 9, "satisfaction": 15}

    print("--- 基本勝負與反轉 ---")
    print(resolve(a, b, "health")[0]["name"])
    print(resolve(a, b, "health", True)[0]["name"])
    print(resolve(c, d, "health")[0]["name"])
    print(resolve(c, d, "health", True)[0]["name"])

    print("--- 雙重賭注 ---")
    print(fight_sum(a, b, ["health", "guilt"])["name"])
    print(fight_sum(a, b, ["guilt", "satisfaction"])["name"])

    print("--- 選一方的牌 ---")
    print(report(play_match(a, b, "satisfaction", {"id": "boost"}, 0)))
    print(report(play_match(a, b, "health", {"id": "boost"}, 1)))
    for _ in range(3):
        print(report(play_match(a, b, "health", {"id": "gamble"}, 0)))
    for _ in range(3):
        print(report(play_match(a, b, "health", {"id": "swap_stat"}, 1)))

    print("--- 用了哪個數值分出勝負 ---")
    r = play_match(a, b, "health")
    print(r["how"], r["used_stat"])
    r = play_match(c, d, "health")
    print(r["how"], r["used_stat"])
    e = {"name": "E", "health": 5, "guilt": 5, "satisfaction": 5}
    f = {"name": "F", "health": 5, "guilt": 5, "satisfaction": 5}
    r = play_match(e, f, "health")
    print(r["how"], r["used_stat"])