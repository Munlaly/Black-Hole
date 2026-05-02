# Black Hole - Game Documentation
**Author:** [Bence Nemet-Deak]
**Assignment:** 4. Black Hole (Assignment 2)

## 1. Task Analysis and Architecture (Overview)
The application is a desktop graphical game built on a three-layer (View - Model - Persistence) architecture using the PySide6 (Qt) framework.
*   **Model (Game Logic):** Manages the rules of the game (sliding, collision, falling into the black hole, winning conditions) and the game state (the grid, current player). It contains no graphical interface elements.
*   **View (GUI):** Responsible for drawing the dynamic $n \times n$ game board and handling user interactions (mouse clicks, button presses).
*   **Persistence (Data Access):** Ensures game states can be saved to and loaded from JSON files using custom filenames.

---

## 2. User Stories

### UML Use Case Diagram
```mermaid
flowchart LR
    Player((Player))
    U1([Start New Game])
    U2([Move / Slide Ship])
    U3([Save Game State])
    U4([Load Game State])
    
    Player --> U1
    Player --> U2
    Player --> U3
    Player --> U4