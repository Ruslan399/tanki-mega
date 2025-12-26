import pygame
import sys
import math
import random

pygame.init()

# ================= НАСТРОЙКИ =================
WIDTH, HEIGHT = 900, 600
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("УЛЬТРА ТАНКИ 🔥")

FPS = 60
CLOCK = pygame.time.Clock()

WHITE = (255, 255, 255)
RED = (220, 50, 50)
BLUE = (50, 50, 220)
BLACK = (0, 0, 0)
GRAY = (80, 80, 80)

FONT = pygame.font.SysFont("arial", 32)

# ================= КЛАССЫ =================
class Bullet:
    def __init__(self, x, y, angle, color):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = 8
        self.color = color

    def move(self):
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed

    def draw(self):
        pygame.draw.circle(WIN, self.color, (int(self.x), int(self.y)), 5)

    def rect(self):
        return pygame.Rect(self.x-3, self.y-3, 6, 6)


class Tank:
    def __init__(self, x, y, color, controls=None, bot=False):
        self.x = x
        self.y = y
        self.color = color
        self.angle = 0  # направление движения
        self.turret = 0  # направление башни
        self.speed = 3
        self.hp = 5
        self.controls = controls
        self.bot = bot
        self.reload = 0

    def move(self, keys, enemy=None):
        # Бот
        if self.bot and enemy:
            dx = enemy.x - self.x
            dy = enemy.y - self.y
            self.angle = math.atan2(dy, dx)
            self.turret = self.angle
            self.x += math.cos(self.angle) * 2
            self.y += math.sin(self.angle) * 2
            if random.randint(0, 40) == 0:
                return self.shoot()
            return None

        # Движение
        if keys[self.controls["up"]]:
            self.x += math.cos(self.angle) * self.speed
            self.y += math.sin(self.angle) * self.speed
        if keys[self.controls["down"]]:
            self.x -= math.cos(self.angle) * self.speed
            self.y -= math.sin(self.angle) * self.speed
        if keys[self.controls["left"]]:
            self.angle -= 0.05
        if keys[self.controls["right"]]:
            self.angle += 0.05

        # Поворот башни к мыши
        mx, my = pygame.mouse.get_pos()
        self.turret = math.atan2(my - self.y, mx - self.x)

        # Стрельба по кнопкам мыши
        mouse = pygame.mouse.get_pressed()
        if self.color == RED and mouse[0] and self.reload == 0:
            self.reload = 20
            return self.shoot()
        if self.color == BLUE and mouse[2] and self.reload == 0:
            self.reload = 20
            return self.shoot()

        return None

    def shoot(self):
        return Bullet(self.x, self.y, self.turret, self.color)

    def draw(self):
        pygame.draw.circle(WIN, self.color, (int(self.x), int(self.y)), 20)
        gun_x = self.x + math.cos(self.turret) * 30
        gun_y = self.y + math.sin(self.turret) * 30
        pygame.draw.line(WIN, BLACK, (self.x, self.y), (gun_x, gun_y), 5)

    def tick(self):
        if self.reload > 0:
            self.reload -= 1

# ================= МЕНЮ =================
def menu():
    while True:
        CLOCK.tick(FPS)
        WIN.fill(GRAY)

        title = FONT.render("УЛЬТРА ТАНКИ", True, WHITE)
        pvp = FONT.render("1 — ЧЕЛОВЕК vs ЧЕЛОВЕК", True, WHITE)
        bot = FONT.render("2 — ЧЕЛОВЕК vs БОТ", True, WHITE)

        WIN.blit(title, (WIDTH//2 - title.get_width()//2, 150))
        WIN.blit(pvp, (WIDTH//2 - pvp.get_width()//2, 260))
        WIN.blit(bot, (WIDTH//2 - bot.get_width()//2, 320))

        pygame.display.update()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_1:
                    return "pvp"
                if e.key == pygame.K_2:
                    return "bot"

# ================= ИГРА =================
def game(mode):
    bullets = []

    t1 = Tank(200, 300, BLUE, {
        "up": pygame.K_w,
        "down": pygame.K_s,
        "left": pygame.K_a,
        "right": pygame.K_d
    })

    if mode == "pvp":
        t2 = Tank(700, 300, RED, {
            "up": pygame.K_UP,
            "down": pygame.K_DOWN,
            "left": pygame.K_LEFT,
            "right": pygame.K_RIGHT
        })
    else:
        t2 = Tank(700, 300, RED, bot=True)

    author_text = FONT.render("Сделано Русланом Ревином", True, WHITE)

    running = True
    while running:
        CLOCK.tick(FPS)
        WIN.fill((30,30,30))
        keys = pygame.key.get_pressed()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # Движение и выстрелы
        b1 = t1.move(keys, t2 if t1.bot else None)
        b2 = t2.move(keys, t1 if t2.bot else None)

        if b1: bullets.append(b1)
        if b2: bullets.append(b2)

        t1.tick()
        t2.tick()

        # Пули и столкновения
        for bullet in bullets[:]:
            bullet.move()
            if bullet.rect().colliderect(pygame.Rect(t1.x-20, t1.y-20,40,40)) and bullet.color != t1.color:
                t1.hp -= 1
                bullets.remove(bullet)
            elif bullet.rect().colliderect(pygame.Rect(t2.x-20, t2.y-20,40,40)) and bullet.color != t2.color:
                t2.hp -= 1
                bullets.remove(bullet)
            elif bullet.x < 0 or bullet.x > WIDTH or bullet.y < 0 or bullet.y > HEIGHT:
                bullets.remove(bullet)

        # Отрисовка
        t1.draw()
        t2.draw()
        for bullet in bullets:
            bullet.draw()

        # HP
        hp_text = FONT.render(f"Синий: {t1.hp}  Красный: {t2.hp}", True, WHITE)
        WIN.blit(hp_text, (WIDTH//2 - hp_text.get_width()//2, 10))

        # Авторский знак внизу справа
        WIN.blit(author_text, (WIDTH - author_text.get_width() - 10, HEIGHT - author_text.get_height() - 10))

        pygame.display.update()

        # Конец игры
        if t1.hp <= 0 or t2.hp <= 0:
            winner = "Синий" if t1.hp > 0 else "Красный"
            WIN.fill(BLACK)
            end_text = FONT.render(f"{winner} ПОБЕДИЛ!", True, WHITE)
            WIN.blit(end_text, (WIDTH//2 - end_text.get_width()//2, HEIGHT//2))
            WIN.blit(author_text, (WIDTH - author_text.get_width() - 10, HEIGHT - author_text.get_height() - 10))
            pygame.display.update()
            pygame.time.delay(3000)
            running = False

# ================= ЗАПУСК =================
if __name__ == "__main__":
    while True:
        mode = menu()
        game(mode)
