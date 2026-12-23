import asyncio
import pygame
import random
from foods import load_foods
from battle import play_match, report, STATS, STAT_NAMES, apply_bonus, BONUS_BY_ROUND
from questions import QUESTIONS
from cards import deal_hand

pygame.init()
screen = pygame.display.set_mode((360,640))
font = pygame.font.Font("assets/Cubic_11.ttf", 33)
mid_font = pygame.font.Font("assets/Cubic_11.ttf", 22)
small_font = pygame.font.Font("assets/Cubic_11.ttf", 11)
ROUND_NAMES = {8: "八強", 4: "四強", 2: "決賽"}
RESULT_DELAY = 2000
dim_layer = pygame.Surface((360, 640), pygame.SRCALPHA)
dim_layer.fill((0, 0, 0, 150))
foods = load_foods("data/foods.csv")
pygame.display.set_caption("Food Arena")

def draw_card(food, rect):
    pygame.draw.rect(screen, (255, 170, 60), rect, border_radius=8)
    text = font.render(food["name"], True, (30, 20, 20))
    text_rect = text.get_rect(center=rect.center)
    screen.blit(text, text_rect)

def draw_fighter(food, rect, reveal, highlight, status, base=None):
    color = (255, 170, 60)
    if status == "lose":
        color = (120, 120, 120)
    pygame.draw.rect(screen, color, rect, border_radius=8)
    name = font.render(food["name"], True, (30, 20, 20))
    screen.blit(name, name.get_rect(center=(rect.centerx, rect.y + 25)))

    for i, stat in enumerate(STATS):
        y = rect.y + 60 + i * 24
        stat_label = small_font.render(STAT_NAMES[stat], True, (30, 20, 20))
        screen.blit(stat_label, (rect.x + 12, y))
        pygame.draw.rect(screen, (150, 100, 40), pygame.Rect(rect.x + 90, y, 150, 14))

        if reveal:
            new = food[stat]
            old = base[stat] if base is not None else new
            same = min(old, new)
            bar_x = rect.x + 90
            pygame.draw.rect(screen, (90, 190, 120), pygame.Rect(bar_x, y, min(same, 15) * 10, 14))
            num_text = small_font.render(str(new), True, (30, 20, 20))
            screen.blit(num_text, num_text.get_rect(midleft=(rect.x + 252, y + 7)))
            if new != old:
                if new > old:
                    seg_start = bar_x + same * 10
                    seg_end = bar_x + min(new, 15) * 10
                    seg_color = (255, 230, 80)
                    text_color = (30, 20, 20)
                    label = f"+{new - old}"
                else:
                    seg_start = bar_x + new * 10
                    seg_end = bar_x + old * 10
                    seg_color = (220, 60, 60)
                    text_color = (255, 255, 255)
                    label = f"-{old - new}"
                seg_w = seg_end - seg_start
                pygame.draw.rect(screen, seg_color, pygame.Rect(seg_start, y, seg_w, 14))
                diff_text = small_font.render(label, True, text_color)
                if diff_text.get_width() + 2 <= seg_w:
                    diff_rect = diff_text.get_rect(center=(seg_start + seg_w // 2, y + 7))
                else:
                    diff_text = small_font.render(label, True, (30, 20, 20))
                    label_x = seg_end + 3
                    if label_x + diff_text.get_width() > rect.x + 250:
                        label_x = seg_start - diff_text.get_width() - 3
                    diff_rect = diff_text.get_rect(midleft=(label_x, y + 7))
                screen.blit(diff_text, diff_rect)
        else:
            blocks = (food[stat] + 2) // 3
            for k in range(blocks):
                pygame.draw.rect(screen, (90, 190, 120), pygame.Rect(rect.x + 90 + k * 30, y , 28, 14))
        
        if stat == highlight:
            pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(rect.x + 6, y - 4, rect.width - 12, 22), 2, border_radius=4)

    if status == "win":
        win_text = mid_font.render("勝", True, (200, 40, 40))
        screen.blit(win_text, win_text.get_rect(center=(rect.right - 25, rect.y + 25)))

def option_rect(i):
    return pygame.Rect(30, 160 + i * 90, 300, 75)

def hand_rect(i):
    return pygame.Rect(35, 170 + i * 85, 290, 75)

SIDE_CARDS = ("boost", "gamble", "swap_stat")

def side_rect(i):
    return pygame.Rect(35, 170 + i * 120, 290, 100)

async def main():
    running = True
    lineup = random.sample(foods, 8)
    scene = "lineup"
    question = None
    bonus_types = []
    fighters = []
    winners = []
    match_no = 0
    result = None
    current_stat = None
    button = pygame.Rect(60, 540, 240, 60)
    hand = []
    card_button = pygame.Rect(110, 480, 140, 45)
    show_hand = False
    close_button = pygame.Rect(110, 440, 140, 45)
    played_card = None
    pending_card = None
    played_side = None
    result_time = 0
    show_result = False
    while running:
        for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if pending_card is not None:
                        if close_button.collidepoint(event.pos):
                            pending_card = None
                        elif pending_card["id"] == "pick_stat":
                            for i, s in enumerate(STATS):
                                if hand_rect(i).collidepoint(event.pos):
                                    current_stat = s
                                    played_card = pending_card
                                    hand.remove(pending_card)
                                    pending_card = None
                                    break
                        else:
                            for i in range(2):
                                if side_rect(i).collidepoint(event.pos):
                                    played_side = i
                                    played_card = pending_card
                                    hand.remove(pending_card)
                                    pending_card = None
                                    break
                    elif show_hand:
                        if close_button.collidepoint(event.pos):
                            show_hand = False
                        for i, card in enumerate(hand):
                            if hand_rect(i).collidepoint(event.pos):
                                if card["id"] == "pick_stat" or card["id"] in SIDE_CARDS:
                                    pending_card = card
                                else:
                                    played_card = card
                                    hand.remove(card)
                                show_hand = False
                                break
                    elif scene == "lineup" and button.collidepoint(event.pos):
                        scene = "question"
                        question = random.choice(QUESTIONS)
                    elif scene == "question":
                        for i, opt in enumerate(question["options"]):
                            if option_rect(i).collidepoint(event.pos):
                                bonus_types = opt["types"]
                                fighters = apply_bonus(lineup, bonus_types, BONUS_BY_ROUND[len(lineup)])
                                print([(f["name"], f["type"], f["health"] + f["guilt"] + f["satisfaction"]) for f in fighters])
                                current_stat = random.choice(STATS)
                                scene = "match"
                                hand = deal_hand(3)
                    elif scene == "match" and result is None and played_card is None and card_button.collidepoint(event.pos):
                        show_hand = True
                    elif scene == "match" and result is None and button.collidepoint(event.pos):
                        result = play_match(fighters[match_no * 2], fighters[match_no * 2 + 1], current_stat, played_card, played_side)
                        result_time = pygame.time.get_ticks()
                        show_result = False
                    elif scene == "match" and result is not None and show_result and button.collidepoint(event.pos):
                        winners.append(result["winner"])
                        played_card = None
                        played_side = None
                        pending_card = None
                        match_no += 1
                        result = None
                        show_result = False                        
                        current_stat = random.choice(STATS)
                        if match_no * 2 >= len(fighters):
                            fighters = winners
                            winners = []
                            match_no = 0
                            if len(fighters) == 1:
                                scene = "champion"
                            else:
                                base_by_id = {f["id"]: f for f in lineup}
                                base_fighters = [base_by_id[f["id"]] for f in fighters]
                                fighters = apply_bonus(base_fighters, bonus_types, BONUS_BY_ROUND[len(base_fighters)])
                                print([(f["name"], f["type"], f["health"] + f["guilt"] + f["satisfaction"]) for f in fighters])
                    elif scene == "champion" and button.collidepoint(event.pos):
                        scene = "lineup"
                        question = None
                        bonus_types = []
                        hand = []
                        pending_card = None
                        played_card = None
                        played_side = None
                        lineup = random.sample(foods, 8)
                        fighters = []
                        winners = []
                        match_no = 0
                        result = None
                        show_result = False

        if result is not None and not show_result:
            if pygame.time.get_ticks() - result_time >= RESULT_DELAY:
                show_result = True

        screen.fill((40, 30, 50))

        if scene == "lineup":
            for i, food in enumerate(lineup):
                col = i % 2
                row = i // 2
                x = 20 + col * 170
                y = 60 + row * 100
                draw_card(food, pygame.Rect(x, y, 150, 80))

            pygame.draw.rect(screen, (90, 190, 120), button, border_radius=8)
            start_text = font.render("開戰", True, (30, 20, 20))
            screen.blit(start_text, start_text.get_rect(center=button.center))    

        elif scene == "question":
            question_text = mid_font.render(question["text"], True, (255, 255, 255))
            screen.blit(question_text, question_text.get_rect(center=(180, 100)))
            for i, opt in enumerate(question["options"]):
                rect = option_rect(i)
                pygame.draw.rect(screen, (255, 170, 60), rect, border_radius=8)
                opt_text = mid_font.render(opt["text"], True, (30, 20, 20))
                screen.blit(opt_text, opt_text.get_rect(center=(rect.centerx, rect.y + 25)))
                desc_text = small_font.render(opt["desc"], True, (30, 20, 20))
                screen.blit(desc_text, desc_text.get_rect(center=(rect.centerx, rect.y + 55)))

        elif scene == "match":
            round_text = mid_font.render(f"{ROUND_NAMES[len(fighters)]} {match_no + 1}/{len(fighters) // 2}", True, (255, 255, 255))
            screen.blit(round_text, round_text.get_rect(center=(180, 20)))
            a = fighters[match_no * 2]
            b = fighters[match_no * 2 + 1]
            a_show = result["a_adj"] if result is not None else a
            b_show = result["b_adj"] if result is not None else b
            draw_fighter(a_show, pygame.Rect(40, 100, 280, 140), result is not None, current_stat, None, a)
            draw_fighter(b_show, pygame.Rect(40, 330, 280, 140), result is not None, current_stat, None, b)
            stat_text = font.render(f"本場比：{STAT_NAMES[current_stat]}", True, (255, 255, 255))
            screen.blit(stat_text, stat_text.get_rect(center=(180, 55)))
            vs = font.render("VS", True, (255, 255, 255)) 
            screen.blit(vs, vs.get_rect(center=(180, 285)))
            if result is None:
                pygame.draw.rect(screen, (90, 190, 120), button, border_radius=8)
                fight_text = font.render("開打", True, (30, 20, 20))
                screen.blit(fight_text, fight_text.get_rect(center=button.center))
                if played_card is None:
                    pygame.draw.rect(screen, (230, 190, 90), card_button, border_radius=8)
                    card_text = mid_font.render(f"出牌 ({len(hand)})", True, (30, 20, 20))
                    screen.blit(card_text, card_text.get_rect(center=card_button.center))
                else:
                    played_text = mid_font.render(f"已出：{played_card['name']}", True, (255, 255, 255))
                    screen.blit(played_text, played_text.get_rect(center=card_button.center))  
            elif show_result:
                screen.blit(dim_layer, (0, 0))
                pygame.draw.rect(screen, (70, 55, 85), pygame.Rect(25, 90, 310, 420), border_radius=12)
                pygame.draw.rect(screen, (255, 230, 80), pygame.Rect(25, 90, 310, 420), 3, border_radius=12)
                win_title = font.render("勝利！", True, (255, 230, 80))
                screen.blit(win_title, win_title.get_rect(center=(180, 135)))
                winner_name = font.render(result["winner"]["name"], True, (255, 255, 255))
                screen.blit(winner_name, winner_name.get_rect(center=(180, 200)))
                pygame.draw.rect(screen, (90, 190, 120), button, border_radius=8)
                next_text = font.render("下一場", True, (30, 20, 20))
                screen.blit(next_text, next_text.get_rect(center=button.center))
            if show_hand:
                pygame.draw.rect(screen, (70, 55, 85), pygame.Rect(20, 120, 320, 380), border_radius=12)
                for i, card in enumerate(hand):
                    rect = hand_rect(i)
                    pygame.draw.rect(screen, (230, 190, 90), rect, border_radius=8)
                    name_text = mid_font.render(card["name"], True, (30, 20, 20))
                    screen.blit(name_text, name_text.get_rect(center=(rect.centerx, rect.y + 25)))
                    desc_text = small_font.render(card["desc"], True, (30, 20, 20))
                    screen.blit(desc_text, desc_text.get_rect(center=(rect.centerx, rect.y + 55)))
                pygame.draw.rect(screen, (150, 150, 150), close_button, border_radius=8)
                close_text = mid_font.render("先不用", True, (30, 20, 20))
                screen.blit(close_text, close_text.get_rect(center=close_button.center)) 
            if pending_card is not None:
                pygame.draw.rect(screen, (70, 55, 85), pygame.Rect(20, 120, 320, 380), border_radius=12)
                if pending_card["id"] == "pick_stat":
                    title_text = mid_font.render("要比哪個數值？", True, (255, 255, 255))
                    screen.blit(title_text, title_text.get_rect(center=(180, 145)))
                    for i, s in enumerate(STATS):
                        rect = hand_rect(i)
                        pygame.draw.rect(screen, (230, 190, 90), rect, border_radius=8)
                        stat_name = mid_font.render(STAT_NAMES[s], True, (30, 20, 20))
                        screen.blit(stat_name, stat_name.get_rect(center=rect.center))
                else:
                    title_text = mid_font.render("要幫哪一方？", True, (255, 255, 255))
                    screen.blit(title_text, title_text.get_rect(center=(180, 145)))
                    for i, food in enumerate([a, b]):
                        rect = side_rect(i)
                        pygame.draw.rect(screen, (230, 190, 90), rect, border_radius=8)
                        food_name = font.render(food["name"], True, (30, 20, 20))
                        screen.blit(food_name, food_name.get_rect(center=rect.center))
                pygame.draw.rect(screen, (150, 150, 150), close_button, border_radius=8)
                back_text = mid_font.render("返回", True, (30, 20, 20))
                screen.blit(back_text, back_text.get_rect(center=close_button.center))

        elif scene == "champion":
            title = font.render("今天就吃", True, (255, 255, 255))
            screen.blit(title, title.get_rect(center=(180, 150)))
            draw_card(fighters[0], pygame.Rect(40, 230, 280, 140))
            pygame.draw.rect(screen, (0, 255, 0), button, border_radius=8)
            again_text = font.render("再來一局", True, (30, 20, 20))
            screen.blit(again_text, again_text.get_rect(center=button.center))

        pygame.display.flip()
        await asyncio.sleep(0)

asyncio.run(main())