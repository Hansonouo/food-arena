import csv
import random

def load_foods(path):
    foods = []
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["id"] = int(row["id"])
            row["health"] = int(row["health"])
            row["guilt"] = int(row["guilt"])
            row["satisfaction"] = int(row["satisfaction"])
            foods.append(row)
    return foods

if __name__ == "__main__":
    foods = load_foods("data/foods.csv")
    lineup = random.sample(foods, 8)
    for food in lineup:
        print(f"{food['name']} {food['type']} 健康{food['health']} 罪惡感{food['guilt']} 滿足感{food['satisfaction']}")