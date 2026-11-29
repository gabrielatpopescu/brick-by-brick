# Software Architecture Description

## Brick by Brick - 2D Puzzle Game in Python

**Team:**

- POPESCU GABRIELA-TEODORA - 322CB
- NEAMTU MARIA-DALIA - 324CA
- STOICA STEFAN-ALEXANDRU - 324CA

## 1. Introduction

### 1.1 Project Overview and Objectives

Brick by Brick is a 2D desktop puzzle game developed in Python. It is inspired by block-placement games such as Block Blast.

The player drags geometric pieces onto an 8 x 8 board. A row or column is cleared when it becomes full. The player earns points and combos and continues until no valid move remains.

### 1.2 Functionalities

#### Minimum Functionalities

- Interactive 8 x 8 game board
- Three generated block shapes per round
- Mouse drag-and-drop controls
- Boundary and occupied-cell validation
- Automatic clearing of complete rows and columns
- Real-time score display
- Automatic Game Over detection

#### Extended Functionalities

- Main Menu, Active Gameplay and Game Over screens
- Restart, Undo and Hint buttons
- Ghost preview for piece placement
- Multi-line and consecutive-turn combo points
- Local high-score storage in `highscores.json`
- Visual themes
- Sound effects

### 1.3 Target Audience

The game is intended for casual desktop players and students who want short logic-based puzzle sessions with simple mouse controls.

The project is developed collaboratively by three Python students. The source code is managed with Git and GitHub using branches and pull requests.

## 2. System Overview

### 2.1 Architectural Pattern

The application uses a **Model-View-Controller (MVC)** architecture with the **Command Pattern**.

- **Model:** stores the board, pieces, score and game state.
- **View:** renders the Pygame interface.
- **Controller:** converts user actions into commands.
- **Command Pattern:** prevents the interface from changing the game data directly.

This separation allows the game logic to be tested without opening a Pygame window.

### Architecture Diagram

![Brick by Brick architecture](diagram.png)

### 2.2 Main Game Loop

The application repeats the following steps:

1. **Read input**

   Pygame captures mouse and window events.

2. **Update game state**

   A command validates the requested action and updates `GameState`.

3. **Draw the screen**

   The interface reads the game state and draws the board, pieces, score and menus.

### 2.3 Technology Stack

- Python 3.10 or newer
- Pygame
- Standard Python modules
- Git and GitHub
- Python `unittest`

#### Design Patterns

- **MVC:** separates game rules from rendering.
- **Command:** wraps user actions in objects.
- **State:** separates MENU, PLAYING and GAME_OVER states.

## 3. Component Design

The source code is divided into small Python packages.

### 3.1 Model

The model contains the pure-Python game logic.

#### Board

`Board` represents the 8 x 8 grid.

- `0` means an empty cell.
- A number from 1 to 6 means a colored occupied cell.

Important methods:

- `can_place(piece, row, col)` - checks boundaries and occupied cells.
- `place_piece(piece, row, col)` - places the piece and clears lines.
- `clear_full_lines()` - finds and clears complete rows and columns.
- `has_valid_moves(hand)` - checks whether at least one piece can be placed.

#### Piece and PieceFactory

`Piece` represents a geometric shape.

`PieceFactory` generates three random pieces for the player's hand.

Supported shapes include dots, pairs, lines, squares, corners, T-shapes and rectangles.

#### GameState

`GameState` controls:

- the board;
- the three active pieces;
- the score;
- the high score;
- the combo;
- the game status;
- Undo and Hint operations.

### 3.2 Command Pattern

The command layer receives player actions and applies them to `GameState`.

Examples:

- `PlacePieceCommand` - places a piece.
- `RestartGameCommand` - starts a new game.
- `MenuCommand` - opens the menu.
- `UndoCommand` - restores the previous move.

The interface should call commands instead of changing model data directly.

### 3.3 View and User Interface

#### UserInterface

`UserInterface`:

- creates the Pygame window;
- captures mouse and keyboard events;
- converts input into commands;
- manages dragging and restarting;
- asks the renderer to draw the current state.

#### BoardRenderer

`BoardRenderer` draws:

- the board;
- available pieces;
- the ghost placement preview;
- the score and high score;
- the menu;
- the Game Over screen.

### 3.4 StorageManager

`StorageManager` reads and writes the local high score using `highscores.json`.

It does not require a database or external server.

## 4. Deployment and Testing

### 4.1 Runtime Requirements

The application requires:

- Python 3.10 or newer;
- Pygame;
- a Windows, Linux or macOS desktop environment;
- no dedicated GPU.

### 4.2 Setup and Execution

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Run the application:

```bash
python3 main.py
```

### 4.3 Testing Strategy

#### Automated Tests

Unit tests verify:

- board boundaries;
- overlapping pieces;
- row and column clearing;
- scoring and combos;
- Undo and Hint behavior;
- Game Over detection;
- high-score storage.

Run the tests:

```bash
python3 -m unittest discover -s tests -v
```

#### Manual Tests

Before merging a feature, test:

- drag-and-drop behavior;
- placement near board borders;
- ghost preview alignment;
- score calculations;
- restart and menu actions;
- Undo and Hint buttons;
- high-score persistence;
- window resizing and fullscreen behavior.

## 5. Conclusion

MVC and the Command Pattern keep the project modular and easy to maintain. The board and game rules are separated from Pygame rendering, allowing the team to work independently on the model, interface and commands.

The project is estimated to require approximately 25-30 hours of work per student. The team will gain practical experience with Pygame, matrix algorithms, software design patterns, unit testing and Git collaboration.
