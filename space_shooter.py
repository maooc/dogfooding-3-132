import pygame
import random
import sys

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

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("太空射击游戏")
clock = pygame.time.Clock()

font = pygame.font.Font(None, 36)


class Player:
    def __init__(self):
        self.width = 50
        self.height = 40
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - 80
        self.speed = 7
        self.health = 100
        self.shoot_cooldown = 0
        self.shoot_delay = 200

    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < SCREEN_WIDTH - self.width:
            self.x += self.speed

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.shoot_cooldown > self.shoot_delay:
            self.shoot_cooldown = now
            return Bullet(self.x + self.width // 2, self.y, True)
        return None

    def draw(self):
        pygame.draw.polygon(screen, GREEN, [
            (self.x + self.width // 2, self.y),
            (self.x, self.y + self.height),
            (self.x + self.width, self.y + self.height)
        ])
        pygame.draw.rect(screen, BLUE, (self.x + 10, self.y + 10, 30, 20))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Enemy:
    def __init__(self):
        self.width = 40
        self.height = 35
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.speed = random.randint(2, 4)
        self.shoot_cooldown = random.randint(1000, 3000)
        self.last_shot = pygame.time.get_ticks()

    def update(self):
        self.y += self.speed

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_cooldown:
            self.last_shot = now
            return Bullet(self.x + self.width // 2, self.y + self.height, False)
        return None

    def draw(self):
        pygame.draw.polygon(screen, RED, [
            (self.x, self.y),
            (self.x + self.width, self.y),
            (self.x + self.width // 2, self.y + self.height)
        ])

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def reached_bottom(self):
        return self.y + self.height >= SCREEN_HEIGHT


class Bullet:
    def __init__(self, x, y, is_player):
        self.x = x
        self.y = y
        self.width = 6
        self.height = 15
        self.speed = 10 if is_player else -6
        self.is_player = is_player

    def update(self):
        self.y -= self.speed

    def draw(self):
        color = YELLOW if self.is_player else RED
        pygame.draw.rect(screen, color, (self.x - self.width // 2, self.y, self.width, self.height))

    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y, self.width, self.height)

    def off_screen(self):
        return self.y < 0 or self.y > SCREEN_HEIGHT


def draw_text(text, x, y, color=WHITE):
    text_surface = font.render(text, True, color)
    screen.blit(text_surface, (x, y))


def game_over(score):
    screen.fill(BLACK)
    draw_text("GAME OVER", SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 50, RED)
    draw_text(f"最终得分: {score}", SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 10, WHITE)
    draw_text("按任意键退出", SCREEN_WIDTH // 2 - 90, SCREEN_HEIGHT // 2 + 70, WHITE)
    pygame.display.flip()
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                waiting = False


def main():
    player = Player()
    enemies = []
    player_bullets = []
    enemy_bullets = []
    score = 0
    enemy_spawn_timer = 0
    enemy_spawn_delay = 1500
    game_running = True

    while game_running:
        clock.tick(FPS)
        screen.fill(BLACK)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        keys = pygame.key.get_pressed()
        player.move(keys)

        if keys[pygame.K_SPACE]:
            bullet = player.shoot()
            if bullet:
                player_bullets.append(bullet)

        now = pygame.time.get_ticks()
        if now - enemy_spawn_timer > enemy_spawn_delay:
            enemy_spawn_timer = now
            enemies.append(Enemy())
            if enemy_spawn_delay > 600:
                enemy_spawn_delay -= 20

        for enemy in enemies[:]:
            enemy.update()
            bullet = enemy.shoot()
            if bullet:
                enemy_bullets.append(bullet)

            if enemy.reached_bottom():
                game_running = False
                break

            if enemy.get_rect().colliderect(player.get_rect()):
                player.health -= 30
                enemies.remove(enemy)
                if player.health <= 0:
                    game_running = False
                    break

        if not game_running:
            break

        for bullet in player_bullets[:]:
            bullet.update()
            if bullet.off_screen():
                player_bullets.remove(bullet)
                continue
            for enemy in enemies[:]:
                if bullet.get_rect().colliderect(enemy.get_rect()):
                    enemies.remove(enemy)
                    player_bullets.remove(bullet)
                    score += 10
                    break

        for bullet in enemy_bullets[:]:
            bullet.update()
            if bullet.off_screen():
                enemy_bullets.remove(bullet)
                continue
            if bullet.get_rect().colliderect(player.get_rect()):
                player.health -= 20
                enemy_bullets.remove(bullet)
                if player.health <= 0:
                    game_running = False
                    break

        player.draw()
        for enemy in enemies:
            enemy.draw()
        for bullet in player_bullets:
            bullet.draw()
        for bullet in enemy_bullets:
            bullet.draw()

        draw_text(f"分数: {score}", 10, 10)
        draw_text(f"血量: {player.health}", 10, 50)

        health_bar_width = 200
        health_bar_height = 20
        health_ratio = player.health / 100
        pygame.draw.rect(screen, RED, (SCREEN_WIDTH - health_bar_width - 20, 20, health_bar_width, health_bar_height))
        pygame.draw.rect(screen, GREEN, (SCREEN_WIDTH - health_bar_width - 20, 20, int(health_bar_width * health_ratio), health_bar_height))

        pygame.display.flip()

    game_over(score)
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
