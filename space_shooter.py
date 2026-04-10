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
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)

PLAYER_SPEED = 7
PLAYER_BULLET_SPEED = 10
ENEMY_SPEED = 3
ENEMY_BULLET_SPEED = 5
ENEMY_SPAWN_RATE = 60
ENEMY_SHOOT_RATE = 120

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("太空射击游戏")
clock = pygame.time.Clock()


class Player:
    def __init__(self):
        self.width = 50
        self.height = 40
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - self.height - 20
        self.speed = PLAYER_SPEED
        self.health = 100
        self.max_health = 100
        self.color = CYAN
        self.shoot_cooldown = 0
        self.shoot_delay = 15

    def move(self, direction):
        if direction == "left" and self.x > 0:
            self.x -= self.speed
        elif direction == "right" and self.x < SCREEN_WIDTH - self.width:
            self.x += self.speed

    def shoot(self):
        if self.shoot_cooldown <= 0:
            self.shoot_cooldown = self.shoot_delay
            return Bullet(self.x + self.width // 2, self.y, PLAYER_BULLET_SPEED, "player")
        return None

    def update(self):
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def draw(self, surface):
        points = [
            (self.x + self.width // 2, self.y),
            (self.x, self.y + self.height),
            (self.x + self.width // 4, self.y + self.height - 10),
            (self.x + self.width * 3 // 4, self.y + self.height - 10),
            (self.x + self.width, self.y + self.height)
        ]
        pygame.draw.polygon(surface, self.color, points)
        pygame.draw.polygon(surface, WHITE, points, 2)
        engine_glow = pygame.Rect(self.x + self.width // 3, self.y + self.height - 5, self.width // 3, 8)
        pygame.draw.rect(surface, ORANGE, engine_glow)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Enemy:
    def __init__(self):
        self.width = 40
        self.height = 35
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.speed = ENEMY_SPEED + random.randint(0, 2)
        self.color = RED
        self.shoot_cooldown = random.randint(60, ENEMY_SHOOT_RATE)
        self.points = 10

    def move(self):
        self.y += self.speed

    def shoot(self):
        if self.shoot_cooldown <= 0:
            self.shoot_cooldown = ENEMY_SHOOT_RATE
            return Bullet(self.x + self.width // 2, self.y + self.height, ENEMY_BULLET_SPEED, "enemy")
        return None

    def update(self):
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def draw(self, surface):
        points = [
            (self.x + self.width // 2, self.y + self.height),
            (self.x, self.y),
            (self.x + self.width // 4, self.y + 10),
            (self.x + self.width * 3 // 4, self.y + 10),
            (self.x + self.width, self.y)
        ]
        pygame.draw.polygon(surface, self.color, points)
        pygame.draw.polygon(surface, WHITE, points, 2)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Bullet:
    def __init__(self, x, y, speed, owner):
        self.width = 6
        self.height = 15
        self.x = x - self.width // 2
        self.y = y
        self.speed = speed
        self.owner = owner
        self.color = YELLOW if owner == "player" else RED

    def move(self):
        if self.owner == "player":
            self.y -= self.speed
        else:
            self.y += self.speed

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height))
        if self.owner == "player":
            glow_color = (255, 255, 100)
        else:
            glow_color = (255, 100, 100)
        pygame.draw.rect(surface, glow_color, (self.x + 1, self.y + 1, self.width - 2, self.height - 2))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def is_off_screen(self):
        return self.y < -self.height or self.y > SCREEN_HEIGHT


class Game:
    def __init__(self):
        self.player = Player()
        self.enemies = []
        self.player_bullets = []
        self.enemy_bullets = []
        self.score = 0
        self.game_over = False
        self.enemy_spawn_timer = 0
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        self.stars = [(random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT)) for _ in range(100)]

    def spawn_enemy(self):
        self.enemy_spawn_timer += 1
        if self.enemy_spawn_timer >= ENEMY_SPAWN_RATE:
            self.enemies.append(Enemy())
            self.enemy_spawn_timer = 0

    def handle_input(self):
        if self.game_over:
            return
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player.move("left")
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player.move("right")
        if keys[pygame.K_SPACE]:
            bullet = self.player.shoot()
            if bullet:
                self.player_bullets.append(bullet)

    def update(self):
        if self.game_over:
            return

        self.player.update()

        self.spawn_enemy()

        for enemy in self.enemies[:]:
            enemy.move()
            enemy.update()
            bullet = enemy.shoot()
            if bullet:
                self.enemy_bullets.append(bullet)
            if enemy.y + enemy.height >= SCREEN_HEIGHT:
                self.game_over = True

        for bullet in self.player_bullets[:]:
            bullet.move()
            if bullet.is_off_screen():
                self.player_bullets.remove(bullet)

        for bullet in self.enemy_bullets[:]:
            bullet.move()
            if bullet.is_off_screen():
                self.enemy_bullets.remove(bullet)

        self.check_collisions()

    def check_collisions(self):
        player_rect = self.player.get_rect()

        for bullet in self.player_bullets[:]:
            bullet_rect = bullet.get_rect()
            for enemy in self.enemies[:]:
                enemy_rect = enemy.get_rect()
                if bullet_rect.colliderect(enemy_rect):
                    self.player_bullets.remove(bullet)
                    self.enemies.remove(enemy)
                    self.score += enemy.points
                    break

        for bullet in self.enemy_bullets[:]:
            bullet_rect = bullet.get_rect()
            if bullet_rect.colliderect(player_rect):
                self.enemy_bullets.remove(bullet)
                self.player.health -= 20
                if self.player.health <= 0:
                    self.game_over = True

        for enemy in self.enemies[:]:
            enemy_rect = enemy.get_rect()
            if enemy_rect.colliderect(player_rect):
                self.enemies.remove(enemy)
                self.player.health -= 30
                if self.player.health <= 0:
                    self.game_over = True

    def draw_background(self):
        screen.fill(BLACK)
        for i, (x, y) in enumerate(self.stars):
            pygame.draw.circle(screen, WHITE, (x, y), 1)
            new_y = y + 1
            if new_y > SCREEN_HEIGHT:
                new_y = 0
            self.stars[i] = (x, new_y)

    def draw_ui(self):
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 10))

        health_text = self.font.render(f"Health: {self.player.health}", True, WHITE)
        screen.blit(health_text, (10, 50))

        health_bar_width = 200
        health_bar_height = 20
        health_bar_x = 10
        health_bar_y = 85
        pygame.draw.rect(screen, RED, (health_bar_x, health_bar_y, health_bar_width, health_bar_height))
        health_width = int(health_bar_width * (self.player.health / self.player.max_health))
        pygame.draw.rect(screen, GREEN, (health_bar_x, health_bar_y, health_width, health_bar_height))
        pygame.draw.rect(screen, WHITE, (health_bar_x, health_bar_y, health_bar_width, health_bar_height), 2)

    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        game_over_text = self.big_font.render("GAME OVER", True, RED)
        text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        screen.blit(game_over_text, text_rect)

        final_score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        screen.blit(final_score_text, score_rect)

        restart_text = self.font.render("Press R to Restart or Q to Quit", True, YELLOW)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        screen.blit(restart_text, restart_rect)

    def draw(self):
        self.draw_background()

        for bullet in self.player_bullets:
            bullet.draw(screen)

        for bullet in self.enemy_bullets:
            bullet.draw(screen)

        for enemy in self.enemies:
            enemy.draw(screen)

        self.player.draw(screen)

        self.draw_ui()

        if self.game_over:
            self.draw_game_over()

        pygame.display.flip()

    def reset(self):
        self.player = Player()
        self.enemies = []
        self.player_bullets = []
        self.enemy_bullets = []
        self.score = 0
        self.game_over = False
        self.enemy_spawn_timer = 0

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        running = False
                    elif event.key == pygame.K_r and self.game_over:
                        self.reset()

            self.handle_input()
            self.update()
            self.draw()
            clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
