import pygame
import sys
import math
import random
import json
import os
from random import randint

pygame.init()
pygame.font.init()

FPS = 60
WIDTH = 800
HEIGHT = 600
clock = pygame.time.Clock()
screen = pygame.display.set_mode((WIDTH, HEIGHT))

MODE = 'ALGO'
MODEL_FILE = "brain.json"


class NeuralNetwork:
    def __init__(self):
        self.q_table = {}
        if os.path.exists(MODEL_FILE):
            with open(MODEL_FILE, 'r') as f:
                self.q_table = json.load(f)
        else:
            for direction in [0, 1]:
                for diff in range(-10, 11):
                    state = f"{direction}_{diff}"
                    if direction == 1:
                        if diff > 0:
                            self.q_table[state] = [0.9, -0.1, 0.0]
                        elif diff < 0:
                            self.q_table[state] = [-0.1, 0.9, 0.0]
                        else:
                            self.q_table[state] = [0.0, 0.0, 0.5]
                    else:
                        if diff > 0:
                            self.q_table[state] = [0.5, 0.0, 0.0]
                        elif diff < 0:
                            self.q_table[state] = [0.0, 0.5, 0.0]
                        else:
                            self.q_table[state] = [0.0, 0.0, 0.0]

    def get_state(self, ball_y, paddle_center, moving_right):
        diff = int((ball_y - paddle_center) / 25)
        diff = max(-10, min(10, diff))
        return f"{1 if moving_right else 0}_{diff}"

    def choose_action(self, state, is_training=False):
        if state not in self.q_table:
            self.q_table[state] = [0.0, 0.0, 0.0]
        if is_training and random.uniform(0, 1) < 0.05:
            return random.choice([0, 1, 2])
        return self.q_table[state].index(max(self.q_table[state]))

    def learn(self, state, action, reward, next_state):
        if state not in self.q_table:
            self.q_table[state] = [0.0, 0.0, 0.0]
        if next_state not in self.q_table:
            self.q_table[next_state] = [0.0, 0.0, 0.0]
        max_future_q = max(self.q_table[next_state])
        current_q = self.q_table[state][action]
        new_q = current_q + 0.2 * (reward + 0.9 * max_future_q - current_q)
        self.q_table[state][action] = new_q

    def save_brain(self):
        with open(MODEL_FILE, 'w') as f:
            json.dump(self.q_table, f)


ai_brain = NeuralNetwork()
prev_state = None
prev_action = None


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
        global prev_state, prev_action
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

        if MODE == 'ALGO':
            if not hasattr(platforms, 'target_offset'):
                platforms.target_offset = 0
                platforms.error_timer = 0

            if ball.velocity[0] > 0:
                if platforms.error_timer <= 0:
                    platforms.target_offset = randint(-80, 80)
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

        elif MODE == 'AI':
            paddle_center = platforms.rightRect.centery
            state = ai_brain.get_state(ball.Y, paddle_center, ball.velocity[0] > 0)
            action = ai_brain.choose_action(state, is_training=False)

            if action == 0:
                platforms.rightRect.y -= 7
            elif action == 1:
                platforms.rightRect.y += 7

            prev_state = state
            prev_action = action

        if platforms.rightRect.y < 0: platforms.rightRect.y = 0
        if platforms.rightRect.y > HEIGHT - platforms.height: platforms.rightRect.y = HEIGHT - platforms.height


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
        global prev_state, prev_action
        if ball.cooldown != 0:
            ball.cooldown -= 1

        if ball.Y <= 0 or ball.Y >= HEIGHT:
            ball.alpha = -1 * ball.alpha

        rect = ball.surf.get_rect(topleft=(ball.X, ball.Y))

        if not ball.cooldown:
            if rect.colliderect(platforms.rightRect):
                ball.alpha = randint(120, 240)
                ball.cooldown = 15
                if MODE == 'AI':
                    state = ai_brain.get_state(ball.Y, platforms.rightRect.centery, False)
                    ai_brain.learn(prev_state, prev_action, 1.0, state)

            if rect.colliderect(platforms.leftRect):
                ball.alpha = randint(-60, 60)
                ball.cooldown = 15

    @staticmethod
    def count():
        global prev_state, prev_action
        if ball.X <= 0:
            ball.score[1] += 1
            ball.X = WIDTH / 2
            ball.Y = HEIGHT / 2
            ball.alpha = randint(120, 240)

        if ball.X >= WIDTH:
            ball.score[0] += 1
            if MODE == 'AI':
                state = ai_brain.get_state(ball.Y, platforms.rightRect.centery, False)
                ai_brain.learn(prev_state, prev_action, -1.0, state)
            ball.X = WIDTH / 2
            ball.Y = HEIGHT / 2
            ball.alpha = randint(-60, 60)

    @staticmethod
    def float():
        if ball.is_paused: return

        ball.velocity[0] = math.cos(math.pi * ball.alpha / 180 * -1)
        ball.velocity[1] = math.sin(math.pi * ball.alpha / 180 * -1)
        ball.X += ball.velocity[0] * ball.speed
        ball.Y += ball.velocity[1] * ball.speed

    @staticmethod
    def process():
        ball.control()
        ball.ricoshet()
        ball.count()
        ball.float()
        screen.blit(ball.surf, (ball.X, ball.Y))
        pygame.draw.ellipse(ball.surf, (100, 100, 100), ball.surf.get_rect())


def train_ai_quickly():
    global prev_state, prev_action
    ball.is_paused = False

    hits = 0
    misses = 0

    for episode in range(1000):
        pygame.event.pump()
        v_ball_x = WIDTH / 2
        v_ball_y = HEIGHT / 2
        v_paddle_y = HEIGHT / 2 - 50
        v_alpha = randint(-60, 60)

        ep_prev_s = None
        ep_prev_a = None

        for step in range(300):
            v_vel_x = math.cos(math.pi * v_alpha / 180 * -1) * 5
            v_vel_y = math.sin(math.pi * v_alpha / 180 * -1) * 5
            v_ball_x += v_vel_x
            v_ball_y += v_vel_y

            if v_ball_y <= 0 or v_ball_y >= HEIGHT:
                v_alpha = -v_alpha
                v_ball_y = max(1, min(HEIGHT - 1, v_ball_y))

            paddle_center = v_paddle_y + 50
            state = ai_brain.get_state(v_ball_y, paddle_center, v_vel_x > 0)
            action = ai_brain.choose_action(state, is_training=True)

            if action == 0:
                v_paddle_y -= 8
            elif action == 1:
                v_paddle_y += 8
            v_paddle_y = max(0, min(HEIGHT - 100, v_paddle_y))

            reward = 0
            done = False

            if 730 <= v_ball_x <= 750:
                if v_paddle_y <= v_ball_y <= v_paddle_y + 100:
                    v_alpha = randint(120, 240)
                    reward = 1.0
                    hits += 1
                    v_ball_x = 700
                elif v_ball_x >= 750:
                    reward = -1.0
                    misses += 1
                    done = True

            if v_ball_x <= 0: done = True
            next_state = ai_brain.get_state(v_ball_y, v_paddle_y + 50, v_vel_x > 0)

            if ep_prev_s is not None:
                ai_brain.learn(ep_prev_s, ep_prev_a, reward, next_state)

            ep_prev_s = state
            ep_prev_a = action
            if done: break

    ai_brain.save_brain()


font = pygame.font.Font(None, 24)

while True:
    background.draw()
    platforms.update()
    platforms.draw()
    ball.process()

    mode_text = font.render(f"Режим: {MODE}  |  [M] Сменить  |  [T] Обучить  |  [P] Пауза", True, (150, 150, 150))
    screen.blit(mode_text, (10, 10))

    pygame.display.update()

    for i in pygame.event.get():
        if i.type == pygame.QUIT:
            ai_brain.save_brain()
            pygame.quit()
            sys.exit()
        if i.type == pygame.KEYDOWN:
            if i.key == pygame.K_p:
                ball.is_paused = not ball.is_paused
            if i.key == pygame.K_m:
                MODE = 'AI' if MODE == 'ALGO' else 'ALGO'
            if i.key == pygame.K_t:
                train_ai_quickly()

    clock.tick(FPS)