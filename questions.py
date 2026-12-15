QUESTIONS = [
    {
        "text": "今天天氣如何？",
        "options": [
            {"text": "好冷", "desc": "想被熱呼呼的暖意包住", "types": ["湯"]},
            {"text": "好熱", "desc": "清爽涼拌，快速降溫", "types": ["拌"]},
        ],
    },
    {
        "text": "現在的腦袋運作模式？",
        "options": [
            {"text": "思緒清晰有序", "desc": "粒粒分明", "types": ["飯"]},
            {"text": "一路順推直線思考", "desc": "一條一條滑順到底", "types": ["麵"]},
            {"text": "整合打包", "desc": "全部包起來一次解決", "types": ["包"]},
        ],
    },
    {
        "text": "今天過得怎麼樣？",
        "options": [
            {"text": "被磨了一整天", "desc": "需要點耐性和焦香", "types": ["煎"]},
            {"text": "忙到爆炸", "desc": "想釋放壓力，來點爽脆", "types": ["炸"]},
            {"text": "超燒腦", "desc": "慢火逼出香氣化解煩惱", "types": ["烤"]},
            {"text": "亂成一團", "desc": "全部攪在一起快速翻炒", "types": ["炒"]},
        ],
    }
]

if __name__ == "__main__":
    from foods import load_foods

    foods = load_foods("data/foods.csv")
    food_types = set(food["type"] for food in foods)

    for q in QUESTIONS:
        for opt in q["options"]:
            for t in opt["types"]:
                if t not in food_types:
                    print("對不上：", t)

    print("檢查完畢")