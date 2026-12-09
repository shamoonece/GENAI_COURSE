import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Game window settings
WIDTH = 600
HEIGHT = 400
BLOCK_SIZE = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Python Snake Game")

clock = pygame.time.Clock()

# Colors
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)

font = pygame.font.SysFont("Arial", 25)

def display_score(score):
    text = font.render("Score: " + str(score), True, WHITE)
    screen.blit(text, [10, 10])

def game_over(score):
    screen.fill(BLACK)

    message = font.render(
        "Game Over! Score: " + str(score), True, RED
    )
    restart = font.render(
        "Press R to Restart or Q to Quit", True, WHITE
    )

    screen.blit(message, [120, 150])
    screen.blit(restart, [100, 200])

    pygame.display.update()

def main():
    snake = [[100, 100], [80, 100], [60, 100]]
    direction = "RIGHT"
    change = direction

    food = [
        random.randrange(0, WIDTH, BLOCK_SIZE),
        random.randrange(0, HEIGHT, BLOCK_SIZE)
    ]

    score = 0
    running = True
    lost = False

    while running:

        while lost:
            game_over(score)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()

                    if event.key == pygame.K_r:
                        main()
                        return

            clock.tick(10)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and direction != "DOWN":
                    change = "UP"
                elif event.key == pygame.K_DOWN and direction != "UP":
                    change = "DOWN"
                elif event.key == pygame.K_LEFT and direction != "RIGHT":
                    change = "LEFT"
                elif event.key == pygame.K_RIGHT and direction != "LEFT":
                    change = "RIGHT"

        direction = change

        head = snake[0].copy()

        if direction == "UP":
            head[1] -= BLOCK_SIZE
        elif direction == "DOWN":
            head[1] += BLOCK_SIZE
        elif direction == "LEFT":
            head[0] -= BLOCK_SIZE
        elif direction == "RIGHT":
            head[0] += BLOCK_SIZE

        snake.insert(0, head)

        # Check food collision
        if head == food:
            score += 10
            food = [
                random.randrange(0, WIDTH, BLOCK_SIZE),
                random.randrange(0, HEIGHT, BLOCK_SIZE)
            ]
        else:
            snake.pop()

        # Check wall collision
        if (head[0] < 0 or head[0] >= WIDTH or
            head[1] < 0 or head[1] >= HEIGHT):
            lost = True

        # Check self collision
        if head in snake[1:]:
            lost = True

        # Draw game
        screen.fill(BLACK)

        for segment in snake:
            pygame.draw.rect(
                screen, GREEN,
                [segment[0], segment[1], BLOCK_SIZE, BLOCK_SIZE]
            )

        pygame.draw.rect(
            screen, RED,
            [food[0], food[1], BLOCK_SIZE, BLOCK_SIZE]
        )

        display_score(score)

        pygame.display.update()
        clock.tick(10)


if __name__ == "__main__":
    main()
    pygame.quit()
