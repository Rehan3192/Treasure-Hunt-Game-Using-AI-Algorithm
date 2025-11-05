#!/usr/bin/env python
# coding: utf-8

# In[ ]:





# In[ ]:





# In[5]:


import pygame
import heapq
import sys

# Constants
WIDTH, HEIGHT = 600, 600
GRID_SIZE = 12
CELL_SIZE = WIDTH // GRID_SIZE

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)

# Constants for custom obstacles
ROCK = 3
TREE = 4

class Grid:
    def __init__(self, layout, fixed_treasures):
        self.rows = len(layout)
        self.cols = len(layout[0])
        self.grid = layout
        self.fixed_treasures = fixed_treasures

    def generate_treasures(self):
        return self.fixed_treasures

class AStar:
    def __init__(self, grid):
        self.grid = grid
        self.rows = grid.rows
        self.cols = grid.cols
        self.obstacles = {(i, j) for i in range(self.rows) for j in range(self.cols) if grid.grid[i][j] == 1}

    def heuristic(self, node, goal):
        return ((node[0] - goal[0]) ** 2 + (node[1] - goal[1]) ** 2) ** 0.5

    def is_valid(self, node):
        return (
            0 <= node[0] < self.rows
            and 0 <= node[1] < self.cols
            and node not in self.obstacles
            and self.grid.grid[node[0]][node[1]] not in {1, ROCK, TREE}
        )

    def get_neighbors(self, node):
        neighbors = [(node[0] + 1, node[1]), (node[0] - 1, node[1]), (node[0], node[1] + 1), (node[0], node[1] - 1)]
        return [neighbor for neighbor in neighbors if self.is_valid(neighbor)]

    def find_path(self, start, goal):
        frontier = [(0, start)]
        came_from = {start: None}
        cost_so_far = {start: 0}
        visited = set()

        while frontier:
            current_cost, current_node = heapq.heappop(frontier)

            if current_node == goal:
                path = []
                while current_node:
                    path.append(current_node)
                    current_node = came_from[current_node]
                return path[::-1]

            visited.add(current_node)

            for next_node in self.get_neighbors(current_node):
                if next_node not in visited and self.grid.grid[next_node[0]][next_node[1]] not in {2, ROCK, TREE}:
                    new_cost = cost_so_far[current_node] + 1  # Assuming uniform cost for simplicity

                    if next_node not in cost_so_far or new_cost < cost_so_far[next_node]:
                        cost_so_far[next_node] = new_cost
                        priority = new_cost + self.heuristic(next_node, goal)
                        heapq.heappush(frontier, (priority, next_node))
                        came_from[next_node] = current_node

        return None  # No path found

def draw_grid(screen, grid, bomb_image, rock_image, tree_image):
    for row in range(grid.rows):
        for col in range(grid.cols):
            color = WHITE if grid.grid[row][col] == 0 else BLACK
            pygame.draw.rect(screen, color, (col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE))

            # Check if the current cell contains an obstacle
            if grid.grid[row][col] == ROCK:
                rock_rect = rock_image.get_rect()
                rock_rect.topleft = (col * CELL_SIZE, row * CELL_SIZE)
                screen.blit(rock_image, rock_rect)
            elif grid.grid[row][col] == TREE:
                tree_rect = tree_image.get_rect()
                tree_rect.topleft = (col * CELL_SIZE, row * CELL_SIZE)
                screen.blit(tree_image, tree_rect)
            elif grid.grid[row][col] == 2:  # Bomb
                bomb_rect = bomb_image.get_rect()
                bomb_rect.topleft = (col * CELL_SIZE, row * CELL_SIZE)
                screen.blit(bomb_image, bomb_rect)

    pygame.display.flip()

def draw_treasures(screen, treasures):
    for treasure in treasures:
        pygame.draw.rect(screen, RED, (treasure[1] * CELL_SIZE, treasure[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
    pygame.display.flip()

def draw_path(screen, path, cursor_image):
    for node in path:
        pygame.draw.rect(screen, WHITE, (node[1] * CELL_SIZE, node[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
        cursor_rect = cursor_image.get_rect()
        cursor_rect.topleft = (node[1] * CELL_SIZE, node[0] * CELL_SIZE)
        screen.blit(cursor_image, cursor_rect)
        pygame.display.flip()
        pygame.time.delay(200)  # Delay for visualization purposes

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Treasure Hunt Game")

    # Updated maze layout with treasures and obstacles
    maze_layout = [
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0],
        [0, 1, 1, 0, 0, 1, 1, 0, 1, 0, 0, 0],
        [0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1],
        [0, 1, 0, 0, 0, 1, 1, 0, 1, 0, 1, 0],
        [0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
        [0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1],
        [0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 0, 0],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1],
        [0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1],
        [0, 1, 0, 1, 0, 1, 1, 0, 0, 0, 0, 1],
        [0, 1, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1],
    ]

    fixed_treasures = [(2, 6), (4, 2), (6, 6)]

    # Set bomb locations (grid value of 2 represents a bomb)
    bomb_locations = [(1, 4), (3, 4), (5, 4), (7, 8), (9, 3), (11, 7)]

    # Set grid values for bombs
    for loc in bomb_locations:
        maze_layout[loc[0]][loc[1]] = 2

    # Set grid values for custom obstacles
    maze_layout[2][2] = ROCK
    maze_layout[5][8] = TREE

    maze = Grid(maze_layout, fixed_treasures)
    treasures = maze.generate_treasures()

    start = (0, 0)
    a_star = AStar(maze)

    found_treasures = 0
    total_treasures = len(treasures)

    # Load bomb image
    bomb_image_path = r"C:\Users\ABID COMPUTERS\Desktop\download.jpeg"  # Change this to the correct path
    bomb_image = pygame.image.load(bomb_image_path)
    bomb_image = pygame.transform.scale(bomb_image, (CELL_SIZE, CELL_SIZE))

    # Load obstacle images
    rock_image_path = r"C:\Users\ABID COMPUTERS\Desktop\obstacle.png"
    tree_image_path = r"C:\Users\ABID COMPUTERS\Desktop\obstacle.png"

    rock_image = pygame.image.load(rock_image_path)
    rock_image = pygame.transform.scale(rock_image, (CELL_SIZE, CELL_SIZE))

    tree_image = pygame.image.load(tree_image_path)
    tree_image = pygame.transform.scale(tree_image, (CELL_SIZE, CELL_SIZE))

    # Load AI cursor image
    cursor_image_path = r"C:\Users\ABID COMPUTERS\Desktop\robot.png"  # Change this to the correct path
    cursor_image = pygame.image.load(cursor_image_path)
    cursor_image = pygame.transform.scale(cursor_image, (CELL_SIZE, CELL_SIZE))

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        draw_grid(screen, maze, bomb_image, rock_image, tree_image)
        draw_treasures(screen, treasures)

        # Check if all treasures have been found
        if found_treasures == total_treasures:
            print(f"AI won! All treasures found. AI Score: {found_treasures}")
            break

        # Choose the next closest available treasure
        if treasures:
            min_distance = float('inf')
            closest_treasure = None

            for treasure in treasures:
                path = a_star.find_path(start, treasure)
                if path and len(path) < min_distance:
                    min_distance = len(path)
                    closest_treasure = treasure

            if closest_treasure:
                path = a_star.find_path(start, closest_treasure)

                # Check for obstacles in the path
                if any(cell in {ROCK, TREE} for cell in path):
                    print("AI detected an obstacle in the path! Choosing another treasure.")
                else:
                    draw_path(screen, path, cursor_image)
                    start = closest_treasure
                    found_treasures += 1
                    pygame.display.set_caption(
                        f"Treasure Hunt Game - Treasure Found ({found_treasures}/{total_treasures})"
                    )
                    treasures.remove(closest_treasure)  # Remove the found treasure

                    # Pause before searching for the next treasure
                    pygame.time.delay(500)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()


# In[ ]:





# In[ ]:





# In[ ]:




