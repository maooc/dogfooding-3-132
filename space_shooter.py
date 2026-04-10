import pygame
import random
import math

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("太空射击游戏")
clock = pygame.time.Clock()

font = pygame.font.Font(None, 36)
game_over_font = pygame.font.Font(None, 72)

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 40))
        self.image.fill(BLACK)
        self.image.set_colorkey(BLACK)
        pygame.draw.polygon(self.image, BLUE, [(25, 0), (0, 40), (50, 40)])
        pygame.draw.polygon(self.image, GREEN, [(25, 5), (10, 35), (40, 35)])
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 10
        self.speed = 5
        self.hp = 100
        self.max_hp = 100
        self.last_shot = 0
        self.shoot_delay = 250

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed

        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            bullet = Bullet(self.rect.centerx, self.rect.top, -10, BLUE)
            all_sprites.add(bullet)
            player_bullets.add(bullet)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, speed, color):
        super().__init__()
        self.image = pygame.Surface((6, 15))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.speed = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
            self.kill()

class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((40, 35))
        self.image.fill(BLACK)
        self.image.set_colorkey(BLACK)
        pygame.draw.polygon(self.image, RED, [(20, 35), (0, 0), (40, 0)])
        pygame.draw.polygon(self.image, ORANGE, [(20, 30), (8, 5), (32, 5)])
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(20, SCREEN_WIDTH - 60)
        self.rect.y = random.randint(-100, -40)
        self.speed_y = random.randint(2, 4)
        self.speed_x = random.choice([-1, 1]) * random.randint(0, 1)
        self.last_shot = pygame.time.get_ticks()
        self.shoot_delay = random.randint(1500, 3000)
        self.hp = 2

    def update(self):
        self.rect.y += self.speed_y
        self.rect.x += self.speed_x

        if self.rect.left < 0 or self.rect.right > SCREEN_WIDTH:
            self.speed_x *= -1

        if self.rect.top > SCREEN_HEIGHT:
            global game_over
            game_over = True
            self.kill()

        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            self.shoot()

    def shoot(self):
        bullet = Bullet(self.rect.centerx, self.rect.bottom, 5, RED)
        all_sprites.add(bullet)
        enemy_bullets.add(bullet)

class Explosion(pygame.sprite.Sprite):
    def __init__(self, center, size=30):
        super().__init__()
        self.size = size
        self.image = pygame.Surface((size, size))
        self.image.fill(BLACK)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.frame = 0
        self.max_frames = 8
        self.last_update = pygame.time.get_ticks()
        self.frame_rate = 50

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > self.frame_rate:
            self.last_update = now
            self.frame += 1
            if self.frame >= self.max_frames:
                self.kill()
            else:
                self.draw_explosion()

    def draw_explosion(self):
        self.image.fill(BLACK)
        radius = int(self.size // 2 * (1 - self.frame / self.max_frames))
        color_intensity = int(255 * (1 - self.frame / self.max_frames))
        pygame.draw.circle(self.image, (color_intensity, color_intensity // 2, 0), 
                          (self.size // 2, self.size // 2), radius)

class Star(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.size = random.randint(1, 3)
        self.image = pygame.Surface((self.size, self.size))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH)
        self.rect.y = random.randint(0, SCREEN_HEIGHT)
        self.speed = random.randint(1, 3)

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.rect.y = random.randint(-10, -1)
            self.rect.x = random.randint(0, SCREEN_WIDTH)

def draw_hp_bar(surface, x, y, hp, max_hp):
    bar_width = 200
    bar_height = 20
    fill = (hp / max_hp) * bar_width
    outline_rect = pygame.Rect(x, y, bar_width, bar_height)
    fill_rect = pygame.Rect(x, y, fill, bar_height)
    pygame.draw.rect(surface, RED, fill_rect)
    pygame.draw.rect(surface, WHITE, outline_rect, 2)

def draw_text(surface, text, font, color, x, y):
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.topleft = (x, y)
    surface.blit(text_surface, text_rect)

def show_game_over(screen, score):
    screen.fill(BLACK)
    game_over_text = game_over_font.render("GAME OVER", True, RED)
    score_text = font.render(f"最终得分: {score}", True, WHITE)
    restart_text = font.render("按 R 重新开始 或 按 ESC 退出", True, WHITE)
    
    screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 80))
    screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))
    screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 80))
    pygame.display.flip()

def reset_game():
    global all_sprites, player_bullets, enemy_bullets, enemies, stars
    global player, score, game_over, enemy_spawn_timer, enemy_spawn_delay

    all_sprites = pygame.sprite.Group()
    player_bullets = pygame.sprite.Group()
    enemy_bullets = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    stars = pygame.sprite.Group()

    for _ in range(50):
        star = Star()
        stars.add(star)
        all_sprites.add(star)

    player = Player()
    all_sprites.add(player)

    score = 0
    game_over = False
    enemy_spawn_timer = pygame.time.get_ticks()
    enemy_spawn_delay = 1500

all_sprites = pygame.sprite.Group()
player_bullets = pygame.sprite.Group()
enemy_bullets = pygame.sprite.Group()
enemies = pygame.sprite.Group()
stars = pygame.sprite.Group()

for _ in range(50):
    star = Star()
    stars.add(star)
    all_sprites.add(star)

player = Player()
all_sprites.add(player)

score = 0
game_over = False
enemy_spawn_timer = pygame.time.get_ticks()
enemy_spawn_delay = 1500

running = True
while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_r and game_over:
                reset_game()
            if event.key == pygame.K_SPACE and not game_over:
                player.shoot()

    if not game_over:
        all_sprites.update()

        now = pygame.time.get_ticks()
        if now - enemy_spawn_timer > enemy_spawn_delay:
            enemy_spawn_timer = now
            enemy = Enemy()
            all_sprites.add(enemy)
            enemies.add(enemy)
            if enemy_spawn_delay > 500:
                enemy_spawn_delay -= 20

        hits = pygame.sprite.groupcollide(enemies, player_bullets, False, True)
        for enemy, bullets in hits.items():
            enemy.hp -= len(bullets)
            if enemy.hp <= 0:
                explosion = Explosion(enemy.rect.center)
                all_sprites.add(explosion)
                enemy.kill()
                score += 10

        if pygame.sprite.spritecollide(player, enemy_bullets, True):
            player.hp -= 20
            if player.hp <= 0:
                game_over = True

        if pygame.sprite.spritecollide(player, enemies, True):
            player.hp -= 30
            if player.hp <= 0:
                game_over = True

        screen.fill(BLACK)
        stars.draw(screen)
        all_sprites.draw(screen)

        draw_text(screen, f"得分: {score}", font, WHITE, 10, 10)
        draw_text(screen, "血量:", font, WHITE, 10, 50)
        draw_hp_bar(screen, 70, 52, player.hp, player.max_hp)

    else:
        show_game_over(screen, score)

    pygame.display.flip()

pygame.quit()
