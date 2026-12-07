import asyncio
import pygame
import random
from foods import load_foods
from battle import play_match, report

pygame.init()
screen = pygame.display.set_mode((360,640))
font = pygame.font.SysFont("microsoftjhenghei", 32)
small_font = pygame.font.SysFont("microsoftjhenghei", 16)
foods = load_foods("data/foods.csv")
lineup = random.sample(foods, 8)
pygame.display.set_caption("Food Arena")

def draw_card(food, rect):
    pygame.draw.rect(screen, (255, 170, 60), rect, border_radius=8)
    text = font.render(food["name"], True, (30, 20, 20))
    text_rect = text.get_rect(center=rect.center)
    screen.blit(text, text_rect)

async def main():
    running = True
    scene = "lineup"
    fighters = []
    winners = []
    match_no = 0
    result = None
    button = pygame.Rect(60, 540, 240, 60)
    while running:
        for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if scene == "lineup" and button.collidepoint(event.pos):
                        scene = "match"
                        fighters = lineup
                    elif scene == "match" and result is None and button.collidepoint(event.pos):
                        result = play_match(fighters[match_no * 2], fighters[match_no * 2 + 1])
                    elif scene == "match" and result is not None and button.collidepoint(event.pos):
                        winners.append(result["winner"])
                        match_no += 1
                        result = None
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
            draw_card(a, pygame.Rect(40, 100, 280, 140))
            draw_card(b, pygame.Rect(40, 330, 280, 140))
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