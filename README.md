# DFS Maze Generator

An interactive Python maze game and procedural generation demonstration built with Pygame.

## Features
- Randomized depth-first search (DFS) generates a new perfect maze each time.
- Breadth-first search (BFS) calculates the shortest route for a computer-controlled racer.
- Wall collision detection and keyboard-controlled movement.
- Random maze regeneration without restarting the program.

## Getting started

Requires Python 3.

```bash
python -m pip install -r requirements.txt
python maze_runner.py
```

## Controls

| Key | Action |
|---|---|
| Arrow keys or WASD | Move |
| Space | Generate a new maze |
| Esc | Quit |

## How it works

DFS explores unvisited grid cells, removing walls as it goes. When there are no unvisited neighbors, it backtracks using a stack. This creates a connected maze with one path between any two cells. BFS then explores the maze in increasing distance from the starting cell to find the shortest route to the exit.

The project is an educational demonstration of graph traversal and procedural generation.
