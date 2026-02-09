<img width="1002" height="790" alt="image" src="https://github.com/user-attachments/assets/4c0146f1-5854-4efd-9dc8-0bc02e3e474f" />


# 🚀 Galaga: Classic Arcade Action

![Python Version](https://img.shields.io/badge/python-3.10+-blue.svg)
![Pygame](https://img.shields.io/badge/library-Pygame-green.svg)
![License](https://img.shields.io/badge/license-All%20Rights%20Reserved-red.svg)

**Galaga Enhanced** is a high-fidelity recreation of the legendary arcade space shooter. Built with a focus on smooth gameplay mechanics and **procedural visual effects**, this version brings classic 8-bit action into a modern Python environment.

---

## 🌟 Key Features

* **Advanced Procedural Graphics:** All game entities, including the player's starship, diverse enemy types, and explosive effects, are rendered dynamically through code.
* **Dynamic Background System:** Features an animated starfield with twinkling effects and parallax scrolling to simulate deep space.
* **Power-Up System:** Enhance your combat capabilities with multiple collectible upgrades:
    * 🛡️ **Shield:** Temporary invulnerability.
    * ⚡ **Rapid Fire:** Significantly increased firing rate.
    * ⚔️ **Triple Shot:** Multi-directional projectile spread.
    * 💣 **Bomb:** Tactical screen-clear of all active enemies.
* **Global Scoring:** Integrated Top 5 High Score system with persistent JSON storage.

---

## 🛠️ Technical Specification

The project utilizes an Object-Oriented Programming (OOP) architecture for modularity and performance:

* **`Player` & `Enemy` Classes:** Specialized sprite classes handling complex movement patterns, automated firing logic, and state management.
* **`Particle & Effect Engine`:** Manages real-time visual feedback, including engine exhaust, muzzle flashes, and multi-stage explosions.
* **`ConfigManager`:** Robust system for cross-platform data persistence, managing user settings and scores in a dedicated `.polsoft` directory.

---

## 🚀 Installation and Launch

### Requirements
* Python 3.10 or newer
* Pygame library

### Quick Start
1.  **Install Pygame:**
    ```bash
    pip install pygame
    ```
2.  **Run the game:**
    ```bash
    python "New Galaga.py"
    ```

---

## 🎮 Controls

| Key | Action |
| :--- | :--- |
| **Left / Right Arrows** | Move Starship |
| **Spacebar** | Fire Primary Weapon |
| **Enter** | Menu Selection |
| **Esc** | Return to Menu / Exit |

---

## 📂 Data Location
Your high scores and game settings are stored in:
* **Windows:** `%USERPROFILE%\.polsoft\games\Galaga.json`
* **Linux/Mac:** `~/.polsoft/games/Galaga.json`

---

## 📝 Author Information
* **Author:** Sebastian Januchowski
* **Organization:** polsoft.ITS™ London
* **Version:** 2.0 (Production)
* **Contact:** polsoft.its@fastservice.com

© 2026 Sebastian Januchowski. All Rights Reserved. A polsoft.ITS™ London project.
