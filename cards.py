import random

CARDS = [
    {"id": "reverse", "name": "顛倒乾坤", "desc": "這場數值低的人獲勝"},
    {"id": "pick_stat", "name": "指定數值", "desc": "自己選這場要比哪個數值"},
    {"id": "swap_stat", "name": "偷天換日", "desc": "選一方，改比另一個隨機數值"},
    {"id": "gamble", "name": "孤注一擲", "desc": "選一方，這場數值重骰 1~15"},
    {"id": "boost", "name": "偏心加成", "desc": "選一方，這場數值 +3"},
    {"id": "peek", "name": "偷看未來", "desc": "查看下一場的項目與對手"},
    {"id": "double", "name": "雙重賭注", "desc": "多比一個數值，兩項相加"},
]

def deal_hand(n):
    return random.sample(CARDS, n)

if __name__ == "__main__":
    print(len(CARDS))
    for _ in range(3):
        print([c["name"] for c in deal_hand(3)])