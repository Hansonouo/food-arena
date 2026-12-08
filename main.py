import asyncio
import pygame
import random
from foods import load_foods
from battle import play_match, report, STATS, STAT_NAMES

pygame.init()
screen = pygame.display.set_mode((360,640))
font = pygame.font.Font("assets/Cubic_11.ttf", 33)
small_font = pygame.font.Font("assets/Cubic_11.ttf", 11)
foods = load_foods("data/foods.csv")
lineup = random.sample(foods, 8)
pygame.display.set_caption("Food Arena")

def draw_card(food, rect):
    pygame.draw.rect(screen, (255, 170, 60), rect, border_radius=8)
    text = font.render(food["name"], True, (30, 20, 20))
    text_rect = text.get_rect(center=rect.center)
    screen.blit(text, text_rect)

def draw_fighter(food, rect, reveal):
    pygame.draw.rect(screen, (255, 170, 60), rect, border_radius=8)
    name = font.render(food["name"], True, (30, 20, 20))
    screen.blit(name, name.get_rect(center=(rect.centerx, rect.y + 25)))

    for i, stat in enumerate(STATS):
        y = rect.y + 60 + i * 24
        label = small_font.render(STAT_NAMES[stat], True, (30, 20, 20))
        screen.blit(label, (rect.x + 12, y))
        pygame.draw.rect(screen, (150, 100, 40), pygame.Rect(rect.x + 90, y, 150, 14))
        if reveal:
            pygame.draw.rect(screen, (90, 190, 120), pygame.Rect(rect.x + 90, y, food[stat] * 10, 14))
        else:
            blocks = (food[stat] + 2) // 3
            for k in range(blocks):
                pygame.draw.rect(screen, (90, 190, 120), pygame.Rect(rect.x + 90 + k * 30, y , 28, 14))

async def main():
    running = True
    scene = "lineup"
    fighters = []
    winners = []
    match_no = 0
    result = None
    current_stat = None
    button = pygame.Rect(60, 540, 240, 60)
    while running:
        for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if scene == "lineup" and button.collidepoint(event.pos):
                        scene = "match"
                        fighters = lineup
                        current_stat = random.choice(STATS)
                    elif scene == "match" and result is None and button.collidepoint(event.pos):
                        result = play_match(fighters[match_no * 2], fighters[match_no * 2 + 1], current_stat)
                    elif scene == "match" and result is not None and button.collidepoint(event.pos):
                        winners.append(result["winner"])
                        match_no += 1
                        result = None
                        current_stat = random.choice(STATS)
                        if match_no * 2 >= len(fighters):
                            fighters = winners
                            winners = []
                            match_no = 0
                            if len(fighters) == 1:
                                scene = "champion"


        screen.fill((40, 30, 50))

        if scene == "lineup":
            for i, food in enumerate(lineup):
                col = i % 2
                row = i // 2
                x = 20 + col * 170
                y = 60 + row * 100
                draw_card(food, pygame.Rect(x, y, 150, 80))

            pygame.draw.rect(screen, (90, 190, 120), button, border_radius=8)
            label = font.render("開戰", True, (30, 20, 20))
            screen.blit(label, label.get_rect(center=button.center))    

        elif scene == "match":
            a = fighters[match_no * 2]
            b = fighters[match_no * 2 + 1]
            draw_fighter(a, pygame.Rect(40, 100, 280, 140), result is not None)
            draw_fighter(b, pygame.Rect(40, 330, 280, 140), result is not None)
            stat_text = font.render(f"本場比：{STAT_NAMES[current_stat]}", True, (255, 255, 255))
            screen.blit(stat_text, stat_text.get_rect(center=(180, 55)))
            vs = font.render("VS", True, (255, 255, 255)) 
            screen.blit(vs, vs.get_rect(center=(180, 285)))
            if result is None:
                pygame.draw.rect(screen, (90, 190, 120), button, border_radius=8)
                label = font.render("開打", True, (30, 20, 20))
                screen.blit(label, label.get_rect(center=button.center))  
            else:
                label = small_font.render(report(result), True, (255, 255, 255))
                screen.blit(label, label.get_rect(center=(180, 500)))
                pygame.draw.rect(screen, (90, 190, 120), button, border_radius=8)
                label = font.render("下一場", True, (30, 20, 20))
                screen.blit(label, label.get_rect(center=button.center))  

        elif scene == "champion":
            title = font.render("今天就吃", True, (255, 255, 255))
            screen.blit(title, title.get_rect(center=(180, 150)))
            draw_card(fighters[0], pygame.Rect(40, 230, 280, 140))

        pygame.display.flip()
        await asyncio.sleep(0)

asyncio.run(main())