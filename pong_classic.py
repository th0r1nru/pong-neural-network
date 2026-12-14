import pygame
import sys
import math
from random import randint

FPS = 60
WIDTH = 800
HEIGHT = 600
clock = pygame.time.Clock()
screen = pygame.display.set_mode((WIDTH, HEIGHT))


def sigh(num):
    if num > 0:
        return 1
    elif num < 0:
        return -1
    else:
        return 0

class background:
    left_side = pygame.Surface((WIDTH / 2, HEIGHT))
    right_side = pygame.Surface((WIDTH / 2, HEIGHT))

    @staticmethod
    def draw():
        background.left_side.fill((0, 0, 0))
        background.right_side.fill((255, 255, 255))
        screen.blit(background.left_side, (0, 0))
        screen.blit(background.right_side, (WIDTH / 2, 0))


class platforms():
    leftCords = [50, HEIGHT / 2]
    rightCords = [730, HEIGHT / 2]
    speed = 10
    width = 20
    height = 100
    leftRect = pygame.Rect(leftCords[0], leftCords[1], width, height)
    rightRect = pygame.Rect(rightCords[0], rightCords[1], width, height)

    @staticmethod
    def draw():
        pygame.draw.rect(screen, (255, 255, 255), platforms.leftRect)
        pygame.draw.rect(screen, (0, 0, 0), platforms.rightRect)

    @staticmethod
    def update():
        keys = pygame.key.get_pressed()

        if keys[pygame.K_r]:
            platforms.leftRect.y = HEIGHT / 2
            platforms.rightRect.y = HEIGHT / 2
        if ball.is_paused:
            return

        if keys[pygame.K_w] and not platforms.leftRect.y == 0:
            platforms.leftRect.y = platforms.leftRect.y - platforms.speed
        if keys[pygame.K_s] and not platforms.leftRect.y == HEIGHT - platforms.height:
            platforms.leftRect.y = platforms.leftRect.y + platforms.speed

        if not hasattr(platforms, 'target_offset'):
            platforms.target_offset = 0
            platforms.error_timer = 0
        if ball.velocity[0] > 0:
            if platforms.error_timer <= 0:
                platforms.target_offset = randint(-50, 50)
                platforms.error_timer = 60

            platforms.error_timer -= 1
            target_y = ball.Y + 10 + platforms.target_offset
        else:
            target_y = HEIGHT / 2
        distance = target_y - platforms.rightRect.centery
        step = distance * 0.15

        max_ai_speed = 5
        if step > max_ai_speed:
            step = max_ai_speed
        elif step < -max_ai_speed:
            step = -max_ai_speed

        if abs(distance) > 5:
            platforms.rightRect.y += step
        if platforms.rightRect.y < 0:
            platforms.rightRect.y = 0
        if platforms.rightRect.y > HEIGHT - platforms.height:
            platforms.rightRect.y = HEIGHT - platforms.height


class ball:
    surf = pygame.Surface((20, 20), pygame.SRCALPHA)
    alpha = 60
    velocity = [0.0, 0.0]
    speed = 5
    surf.fill((0, 0, 0, 0))
    X = WIDTH / 2
    Y = HEIGHT / 2
    cooldown = 0
    score = [0, 0]
    is_paused = False

    @staticmethod
    def control():
        keys = pygame.key.get_pressed()
        if keys[pygame.K_r]:
            ball.X = WIDTH / 2
            ball.Y = HEIGHT / 2
            ball.alpha = 60
            ball.score = [0, 0]

    @staticmethod
    def ricoshet():
        if ball.cooldown != 0:
            ball.cooldown -= 1

        if ball.Y <= 0 or ball.Y >= HEIGHT:
            ball.alpha = -1 * ball.alpha

        rect = ball.surf.get_rect(topleft=(ball.X, ball.Y))

        if not ball.cooldown:
            if rect.colliderect(platforms.rightRect):
                ball.alpha = randint(120, 240)
                ball.cooldown = 15
            if rect.colliderect(platforms.leftRect):
                ball.alpha = randint(-60, 60)
                ball.cooldown = 15

    @staticmethod
    def count():
        if ball.X <= 0:
            ball.score[1] += 1
            print(ball.score)
            ball.X = WIDTH / 2
            ball.Y = HEIGHT / 2
            ball.alpha = randint(120, 240)

        if ball.X >= WIDTH:
            ball.score[0] += 1
            print(ball.score)
            ball.X = WIDTH / 2
            ball.Y = HEIGHT / 2
            ball.alpha = randint(-60, 60)

    @staticmethod
    def float():
        if ball.is_paused:
            return

        ball.velocity[0] = math.cos(math.pi * ball.alpha / 180 * -1)
        ball.velocity[1] = math.sin(math.pi * ball.alpha / 180 * -1)
        ball.X += ball.velocity[0] * ball.speed
        ball.Y += ball.velocity[1] * ball.speed

    @staticmethod
    def project():
        final_y = ball.Y * ball.velocity[1] * WIDTH / (ball.X * ball.velocity[0])
        return final_y

    @staticmethod
    def process():
        ball.control()
        ball.ricoshet()
        ball.count()
        ball.float()
        ball.project()

        screen.blit(ball.surf, (ball.X, ball.Y))
        pygame.draw.ellipse(ball.surf, (100, 100, 100), ball.surf.get_rect())


while True:
    background.draw()
    platforms.update()
    platforms.draw()
    ball.process()
    pygame.display.update()

    for i in pygame.event.get():
        if i.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if i.type == pygame.KEYDOWN:
            if i.key == pygame.K_p:
                ball.is_paused = not ball.is_paused

    clock.tick(FPS)