import random
import pygame
from collections import deque



class Wall(pygame.sprite.Sprite):
    """A solid wall segment that blocks the player and NPC."""

    def __init__(self, x, y, width, height):
        super().__init__()
        self.image = pygame.Surface((width, height))
        self.image.fill((190, 198, 210))
        self.rect = self.image.get_rect(topleft=(x, y))


class Player(pygame.sprite.Sprite):
    """Player controlled with arrow keys or WASD."""

    def __init__(self, x, y, size, color):
        super().__init__()
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(
            self.image, color, (size // 2, size // 2), max(3, size // 2 - 2)
        )
        self.rect = self.image.get_rect(topleft=(x, y))
        self.speed = 3

    def move(self, dx, dy, walls):
        # Move horizontally first, then vertically, checking collisions each time.
        self.rect.x += dx
        for wall in walls:
            if self.rect.colliderect(wall.rect):
                if dx > 0:
                    self.rect.right = wall.rect.left
                elif dx < 0:
                    self.rect.left = wall.rect.right

        self.rect.y += dy
        for wall in walls:
            if self.rect.colliderect(wall.rect):
                if dy > 0:
                    self.rect.bottom = wall.rect.top
                elif dy < 0:
                    self.rect.top = wall.rect.bottom


class Cell:
    # Wall order: top, right, bottom, left.
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.walls = [True, True, True, True]
        self.visited = False


def generate_maze(cols, rows):
    """Generate a perfect maze using randomized DFS and an explicit stack."""
    grid = [[Cell(x, y) for x in range(cols)] for y in range(rows)]
    stack = []
    current = grid[0][0]
    current.visited = True
    visited_count = 1

    directions = [(0, -1, 0, 2), (1, 0, 1, 3),
                  (0, 1, 2, 0), (-1, 0, 3, 1)]

    while visited_count < cols * rows:
        neighbors = []
        for dx, dy, wall_here, wall_there in directions:
            nx, ny = current.x + dx, current.y + dy
            if 0 <= nx < cols and 0 <= ny < rows:
                neighbor = grid[ny][nx]
                if not neighbor.visited:
                    neighbors.append((neighbor, wall_here, wall_there))

        if neighbors:
            neighbor, wall_here, wall_there = random.choice(neighbors)
            current.walls[wall_here] = False
            neighbor.walls[wall_there] = False
            stack.append(current)
            current = neighbor
            current.visited = True
            visited_count += 1
        elif stack:
            current = stack.pop()

    return grid


def build_wall_sprites(grid, cell_size, offset_x, offset_y, wall_thickness=4):
    """Convert the closed cell edges into drawable/collidable Wall sprites."""
    walls = pygame.sprite.Group()
    rows = len(grid)
    cols = len(grid[0])

    for y in range(rows):
        for x in range(cols):
            cell = grid[y][x]
            px = offset_x + x * cell_size
            py = offset_y + y * cell_size

            if cell.walls[0]:
                walls.add(Wall(px, py, cell_size + wall_thickness, wall_thickness))
            if cell.walls[3]:
                walls.add(Wall(px, py, wall_thickness, cell_size + wall_thickness))
            # Add only the outside bottom and right borders to avoid duplicate walls.
            if y == rows - 1 and cell.walls[2]:
                walls.add(Wall(px, py + cell_size, cell_size + wall_thickness, wall_thickness))
            if x == cols - 1 and cell.walls[1]:
                walls.add(Wall(px + cell_size, py, wall_thickness, cell_size + wall_thickness))

    return walls


def find_path(grid, start, goal):
    """Return a shortest path of (x, y) cells using breadth-first search."""
    cols = len(grid[0])
    rows = len(grid)
    queue = deque([start])
    came_from = {start: None}
    directions = [
        (0, -1, 0, 2),  # up: current top wall, neighbor bottom wall
        (1, 0, 1, 3),   # right
        (0, 1, 2, 0),   # down
        (-1, 0, 3, 1),  # left
    ]

    while queue:
        x, y = queue.popleft()
        if (x, y) == goal:
            break

        cell = grid[y][x]
        for dx, dy, wall_here, wall_there in directions:
            nx, ny = x + dx, y + dy
            if not (0 <= nx < cols and 0 <= ny < rows):
                continue
            if cell.walls[wall_here]:
                continue
            if grid[ny][nx].walls[wall_there]:
                continue
            nxt = (nx, ny)
            if nxt not in came_from:
                came_from[nxt] = (x, y)
                queue.append(nxt)

    if goal not in came_from:
        return []

    path = []
    current = goal
    while current is not None:
        path.append(current)
        current = came_from[current]
    path.reverse()
    return path


pygame.init()

# Window and maze settings
WIDTH, HEIGHT = 900, 760
COLS, ROWS = 25, 25
CELL_SIZE = 26
WALL_SIZE = 4
OFFSET_X, OFFSET_Y = 120, 55
FPS = 60

BACKGROUND = (22, 25, 34)
FLOOR = (35, 43, 57)
START_COLOR = (46, 204, 113)
GOAL_COLOR = (231, 76, 60)
PLAYER_COLOR = (52, 152, 219)
NPC_COLOR = (190, 120, 255)
TEXT_COLOR = (240, 243, 247)
PATH_COLOR = (70, 82, 100)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("DFS Maze Runner")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 26)
small_font = pygame.font.Font(None, 21)

MAZE_WIDTH = COLS * CELL_SIZE
MAZE_HEIGHT = ROWS * CELL_SIZE
GOAL = (COLS - 1, ROWS - 1)


def cell_center(cell):
    x, y = cell
    return (OFFSET_X + x * CELL_SIZE + CELL_SIZE // 2,
            OFFSET_Y + y * CELL_SIZE + CELL_SIZE // 2)


def create_game():
    grid = generate_maze(COLS, ROWS)
    walls = build_wall_sprites(grid, CELL_SIZE, OFFSET_X, OFFSET_Y, WALL_SIZE)
    player = Player(OFFSET_X + 5, OFFSET_Y + 5, CELL_SIZE - 7, PLAYER_COLOR)
    npc = Player(OFFSET_X + 5, OFFSET_Y + 5, CELL_SIZE - 7, NPC_COLOR)
    path = find_path(grid, (0, 0), GOAL)
    return grid, walls, player, npc, path


def main():
    grid, walls, player, npc, npc_path = create_game()
    path_index = 1
    npc_timer = 0
    npc_step_delay = 5
    player_won = False
    npc_won = False
    running = True

    while running:
        dt = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    grid, walls, player, npc, npc_path = create_game()
                    path_index = 1
                    npc_timer = 0
                    player_won = False
                    npc_won = False

        keys = pygame.key.get_pressed()
        if not player_won and not npc_won:
            dx = dy = 0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx -= player.speed
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx += player.speed
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                dy -= player.speed
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                dy += player.speed
            player.move(dx, dy, walls)

            # Move the NPC one cell along the BFS route every few frames.
            npc_timer += 1
            if npc_timer >= npc_step_delay and path_index < len(npc_path):
                npc_timer = 0
                npc.rect.center = cell_center(npc_path[path_index])
                path_index += 1

            goal_rect = pygame.Rect(
                OFFSET_X + GOAL[0] * CELL_SIZE + 2,
                OFFSET_Y + GOAL[1] * CELL_SIZE + 2,
                CELL_SIZE - 4, CELL_SIZE - 4
            )
            if player.rect.colliderect(goal_rect):
                player_won = True
            if npc.rect.colliderect(goal_rect):
                npc_won = True

        screen.fill(BACKGROUND)
        pygame.draw.rect(screen, FLOOR, (OFFSET_X, OFFSET_Y, MAZE_WIDTH, MAZE_HEIGHT))

        # Start and goal markers
        pygame.draw.rect(screen, START_COLOR,
                         (OFFSET_X + 2, OFFSET_Y + 2, CELL_SIZE - 4, CELL_SIZE - 4))
        pygame.draw.rect(screen, GOAL_COLOR,
                         (OFFSET_X + GOAL[0] * CELL_SIZE + 2,
                          OFFSET_Y + GOAL[1] * CELL_SIZE + 2,
                          CELL_SIZE - 4, CELL_SIZE - 4))

        walls.draw(screen)
        screen.blit(player.image, player.rect)
        screen.blit(npc.image, npc.rect)

        title = font.render("DFS MAZE RUNNER", True, TEXT_COLOR)
        controls = small_font.render("Move: Arrows / WASD     New maze: SPACE     Quit: ESC", True, TEXT_COLOR)
        screen.blit(title, (OFFSET_X, 15))
        screen.blit(controls, (OFFSET_X, HEIGHT - 35))

        if player_won:
            message = font.render("You reached the exit first!", True, START_COLOR)
            screen.blit(message, (OFFSET_X, HEIGHT - 58))
        elif npc_won:
            message = font.render("The NPC reached the exit first!", True, NPC_COLOR)
            screen.blit(message, (OFFSET_X, HEIGHT - 58))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
