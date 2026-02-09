#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Galaga - Klasyczna gra arcade

Autor: Sebastian Januchowski
Email: polsoft.its@fastservice.com
GitHub: https://github.com/seb07uk
Organization: polsoft.ITS™ London

Copyright © 2026 Sebastian Januchowski. All rights reserved.
"""

__author__ = "Sebastian Januchowski"
__email__ = "polsoft.its@fastservice.com"
__copyright__ = "Copyright © 2026 Sebastian Januchowski. All rights reserved."
__license__ = "All rights reserved"
__version__ = "2.0"
__organization__ = "polsoft.ITS™ London"

import pygame
import random
import json
import os
from pathlib import Path

# Inicjalizacja pygame
pygame.init()

# Stałe
WIDTH = 800
HEIGHT = 600
FPS = 60

# Kolory
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)

# Tworzenie okna
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Galaga - polsoft.ITS™ London")
clock = pygame.time.Clock()

# Ścieżka do pliku z ustawieniami i wynikami
def get_config_path():
    """Zwraca ścieżkę do pliku konfiguracyjnego w profilu użytkownika"""
    if os.name == 'nt':  # Windows
        user_profile = os.environ.get('USERPROFILE')
    else:  # Linux/Mac
        user_profile = os.path.expanduser('~')
    
    config_dir = Path(user_profile) / '.polsoft' / 'games'
    config_dir.mkdir(parents=True, exist_ok=True)
    
    return config_dir / 'Galaga.json'

SETTINGS_FILE = get_config_path()

# Domyślne ustawienia gry
DEFAULT_SETTINGS = {
    "highscores": [],
    "settings": {
        "sound_enabled": True,
        "music_enabled": True,
        "difficulty": "normal"
    },
    "metadata": {
        "author": "Sebastian Januchowski",
        "email": "polsoft.its@fastservice.com",
        "github": "https://github.com/seb07uk",
        "organization": "polsoft.ITS™ London",
        "copyright": "2026© Sebastian Januchowski. All rights reserved.",
        "version": "2.0"
    }
}

# Funkcje zarządzania ustawieniami i wynikami
def load_settings():
    """Wczytuje ustawienia i wyniki z pliku"""
    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Upewnij się, że struktura jest kompletna
                if "metadata" not in data:
                    data["metadata"] = DEFAULT_SETTINGS["metadata"]
                if "settings" not in data:
                    data["settings"] = DEFAULT_SETTINGS["settings"]
                if "highscores" not in data:
                    data["highscores"] = []
                return data
        except Exception as e:
            print(f"Błąd wczytywania ustawień: {e}")
            return DEFAULT_SETTINGS.copy()
    return DEFAULT_SETTINGS.copy()

def save_settings(data):
    """Zapisuje ustawienia i wyniki do pliku"""
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Błąd zapisywania ustawień: {e}")

def load_highscores():
    """Wczytuje najlepsze wyniki"""
    data = load_settings()
    return data.get("highscores", [])

def save_highscores(highscores):
    """Zapisuje najlepsze wyniki"""
    data = load_settings()
    data["highscores"] = highscores
    save_settings(data)

def add_highscore(score, name="GRACZ"):
    """Dodaje nowy wynik do listy najlepszych"""
    highscores = load_highscores()
    highscores.append({"name": name, "score": score})
    highscores.sort(key=lambda x: x["score"], reverse=True)
    highscores = highscores[:5]  # Zachowaj tylko top 5
    save_highscores(highscores)
    return highscores

# Klasy gry
class Player(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((50, 40), pygame.SRCALPHA)
        self.draw_ship()
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH / 2
        self.rect.bottom = HEIGHT - 10
        self.speedx = 0
        self.base_speed = 6
        self.shoot_delay = 250
        self.last_shot = pygame.time.get_ticks()
        self.lives = 3
        self.shield_active = False
        self.shield_timer = 0
        self.animation_frame = 0
        
        # Powerupy
        self.rapid_fire_timer = 0
        self.triple_shot = False
        self.triple_shot_timer = 0
        self.speed_boost = False
        self.speed_boost_timer = 0
        
    def draw_ship(self):
        """Rysuje dopracowany statek gracza"""
        # Korpus główny
        pygame.draw.polygon(self.image, (0, 255, 100), [(25, 0), (5, 35), (20, 28), (30, 28), (45, 35)])
        # Kabina
        pygame.draw.polygon(self.image, CYAN, [(25, 8), (18, 20), (32, 20)])
        # Skrzydła
        pygame.draw.polygon(self.image, (0, 200, 80), [(5, 35), (0, 40), (15, 38)])
        pygame.draw.polygon(self.image, (0, 200, 80), [(45, 35), (50, 40), (35, 38)])
        # Silniki
        pygame.draw.rect(self.image, (100, 100, 255), (10, 35, 5, 5))
        pygame.draw.rect(self.image, (100, 100, 255), (35, 35, 5, 5))
        # Światła
        pygame.draw.circle(self.image, YELLOW, (25, 5), 2)
        pygame.draw.circle(self.image, RED, (10, 30), 1)
        pygame.draw.circle(self.image, RED, (40, 30), 1)

    def update(self):
        self.speedx = 0
        current_speed = self.base_speed * 1.5 if self.speed_boost else self.base_speed
        
        keystate = pygame.key.get_pressed()
        if keystate[pygame.K_LEFT]:
            self.speedx = -current_speed
        if keystate[pygame.K_RIGHT]:
            self.speedx = current_speed
        self.rect.x += self.speedx
        
        # Ograniczenia ekranu
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        if self.rect.left < 0:
            self.rect.left = 0
            
        # Animacja silników
        self.animation_frame += 1
        if self.animation_frame % 5 == 0:
            self.draw_engine_particles()
            
        # Aktualizacja timerów powerupów
        if self.shield_active:
            self.shield_timer -= 1
            if self.shield_timer <= 0:
                self.shield_active = False
                
        if self.rapid_fire_timer > 0:
            self.rapid_fire_timer -= 1
            self.shoot_delay = 100
        else:
            self.shoot_delay = 250
            
        if self.triple_shot_timer > 0:
            self.triple_shot_timer -= 1
        else:
            self.triple_shot = False
            
        if self.speed_boost_timer > 0:
            self.speed_boost_timer -= 1
        else:
            self.speed_boost = False
    
    def draw_engine_particles(self):
        """Rysuje cząsteczki z silników"""
        if hasattr(self, 'rect'):
            for offset in [12, 37]:
                particle = EngineParticle(self.rect.left + offset, self.rect.bottom)
                all_sprites.add(particle)
                engine_particles.add(particle)

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            
            if self.triple_shot:
                # Potrójny strzał - lewo, środek, prawo
                bullet1 = Bullet(self.rect.left + 12, self.rect.top, -15)
                bullet2 = Bullet(self.rect.centerx, self.rect.top, 0)
                bullet3 = Bullet(self.rect.right - 12, self.rect.top, 15)
                all_sprites.add(bullet1, bullet2, bullet3)
                bullets.add(bullet1, bullet2, bullet3)
            else:
                # Podwójny strzał z obu stron statku
                bullet1 = Bullet(self.rect.left + 12, self.rect.top)
                bullet2 = Bullet(self.rect.right - 12, self.rect.top)
                all_sprites.add(bullet1, bullet2)
                bullets.add(bullet1, bullet2)
            
            # Efekt błysku
            flash = MuzzleFlash(self.rect.centerx, self.rect.top)
            all_sprites.add(flash)
            effects.add(flash)

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, enemy_type=0):
        pygame.sprite.Sprite.__init__(self)
        self.enemy_type = enemy_type
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        self.original_image = self.image.copy()
        self.animation_frame = 0
        self.wobble = 0
        
        # Różne typy wrogów z lepszą grafiką
        if enemy_type == 0:  # Czerwony - podstawowy
            # Korpus
            pygame.draw.polygon(self.image, RED, [(20, 5), (5, 25), (35, 25)])
            pygame.draw.polygon(self.image, (200, 0, 0), [(20, 8), (10, 20), (30, 20)])
            # Oczy
            pygame.draw.circle(self.image, YELLOW, (15, 15), 3)
            pygame.draw.circle(self.image, YELLOW, (25, 15), 3)
            pygame.draw.circle(self.image, BLACK, (15, 15), 1)
            pygame.draw.circle(self.image, BLACK, (25, 15), 1)
            # Czułki
            pygame.draw.line(self.image, RED, (10, 10), (5, 2), 2)
            pygame.draw.line(self.image, RED, (30, 10), (35, 2), 2)
            self.points = 50
        elif enemy_type == 1:  # Niebieski - średni
            # Korpus
            pygame.draw.ellipse(self.image, CYAN, (8, 8, 24, 24))
            pygame.draw.ellipse(self.image, (0, 200, 255), (12, 12, 16, 16))
            # Wzory
            pygame.draw.circle(self.image, (0, 100, 200), (20, 20), 8)
            pygame.draw.circle(self.image, YELLOW, (20, 20), 3)
            # Skrzydła
            pygame.draw.polygon(self.image, (0, 150, 200), [(8, 15), (2, 20), (8, 25)])
            pygame.draw.polygon(self.image, (0, 150, 200), [(32, 15), (38, 20), (32, 25)])
            self.points = 80
        else:  # Żółty - mocny
            # Korpus
            pygame.draw.polygon(self.image, YELLOW, [(20, 2), (5, 35), (35, 35)])
            pygame.draw.polygon(self.image, ORANGE, [(20, 8), (12, 28), (28, 28)])
            # Pancerz
            for i in range(3):
                pygame.draw.line(self.image, (200, 150, 0), (15, 12 + i*6), (25, 12 + i*6), 2)
            # Silniki
            pygame.draw.circle(self.image, RED, (12, 30), 3)
            pygame.draw.circle(self.image, RED, (28, 30), 3)
            self.points = 100
            
        self.original_image = self.image.copy()
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speedx = 1
        self.speedy = 0
        self.shoot_delay = random.randint(2000, 5000)
        self.last_shot = pygame.time.get_ticks()

    def update(self):
        self.rect.x += self.speedx
        self.rect.y += self.speedy
        
        # Ruch w lewo i prawo
        if self.rect.right > WIDTH - 20 or self.rect.left < 20:
            self.speedx = -self.speedx
            self.rect.y += 10
        
        # Animacja kołysania
        self.animation_frame += 1
        self.wobble = int(3 * pygame.math.Vector2(0, 1).rotate(self.animation_frame * 3).y)
        
        # Losowe strzelanie
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            self.shoot_delay = random.randint(2000, 5000)
            if random.random() > 0.7:
                self.shoot()
    
    def shoot(self):
        enemy_bullet = EnemyBullet(self.rect.centerx, self.rect.bottom)
        all_sprites.add(enemy_bullet)
        enemy_bullets.add(enemy_bullet)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle=0):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((6, 16), pygame.SRCALPHA)
        # Gradient pocisku
        for i in range(16):
            alpha = 255 - (i * 10)
            color = (255, 255 - i * 10, 0, max(0, alpha))
            pygame.draw.rect(self.image, color, (0, i, 6, 1))
        # Rdzeń jasny
        pygame.draw.rect(self.image, WHITE, (2, 0, 2, 12))
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speedy = -12
        self.speedx = angle / 10  # Konwersja kąta na prędkość poziomą
        
        # Dodaj smugę
        self.trail = BulletTrail(x, y, YELLOW)
        all_sprites.add(self.trail)
        effects.add(self.trail)

    def update(self):
        self.rect.y += self.speedy
        self.rect.x += self.speedx
        if self.rect.bottom < 0 or self.rect.left < 0 or self.rect.right > WIDTH:
            self.kill()

class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((8, 12), pygame.SRCALPHA)
        # Pocisk wroga - czerwony gradient
        for i in range(12):
            alpha = 255 - (i * 15)
            color = (255, 0, 0, max(0, alpha))
            pygame.draw.rect(self.image, color, (0, i, 8, 1))
        # Rdzeń
        pygame.draw.rect(self.image, (255, 100, 100), (2, 0, 4, 8))
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.top = y
        self.speedy = 6
        self.rotation = 0

    def update(self):
        self.rect.y += self.speedy
        # Rotacja pocisku
        self.rotation += 10
        if self.rect.top > HEIGHT:
            self.kill()

class Explosion(pygame.sprite.Sprite):
    def __init__(self, center, size='normal'):
        pygame.sprite.Sprite.__init__(self)
        self.size = size
        if size == 'large':
            self.image = pygame.Surface((80, 80), pygame.SRCALPHA)
            self.max_frame = 20
        else:
            self.image = pygame.Surface((60, 60), pygame.SRCALPHA)
            self.max_frame = 15
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.frame = 0
        
    def update(self):
        self.frame += 1
        if self.frame > self.max_frame:
            self.kill()
        else:
            # Animacja eksplozji
            self.image.fill((0, 0, 0, 0))
            radius = int(20 + (self.frame * 2))
            
            # Fale eksplozji
            if self.frame < self.max_frame * 0.3:
                # Biały błysk
                pygame.draw.circle(self.image, WHITE, (self.rect.width//2, self.rect.height//2), radius)
            elif self.frame < self.max_frame * 0.6:
                # Żółta fala
                pygame.draw.circle(self.image, YELLOW, (self.rect.width//2, self.rect.height//2), radius)
                pygame.draw.circle(self.image, ORANGE, (self.rect.width//2, self.rect.height//2), radius - 5)
            else:
                # Czerwony dym
                pygame.draw.circle(self.image, RED, (self.rect.width//2, self.rect.height//2), radius)
                pygame.draw.circle(self.image, (100, 0, 0), (self.rect.width//2, self.rect.height//2), radius - 8)
            
            # Iskry
            for i in range(8):
                angle = (self.frame * 20 + i * 45) % 360
                distance = self.frame * 3
                spark_x = self.rect.width//2 + int(distance * pygame.math.Vector2(1, 0).rotate(angle).x)
                spark_y = self.rect.height//2 + int(distance * pygame.math.Vector2(1, 0).rotate(angle).y)
                if 0 <= spark_x < self.rect.width and 0 <= spark_y < self.rect.height:
                    pygame.draw.circle(self.image, YELLOW, (spark_x, spark_y), 2)

# Nowe klasy efektów
class EngineParticle(pygame.sprite.Sprite):
    """Cząsteczki z silników statku"""
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((4, 8), pygame.SRCALPHA)
        colors = [(100, 150, 255), (150, 200, 255), (200, 220, 255)]
        color = random.choice(colors)
        pygame.draw.ellipse(self.image, color, (0, 0, 4, 8))
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.top = y
        self.speedy = random.randint(2, 4)
        self.lifetime = 15
        
    def update(self):
        self.rect.y += self.speedy
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()

class BulletTrail(pygame.sprite.Sprite):
    """Smuga za pociskiem"""
    def __init__(self, x, y, color):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((4, 30), pygame.SRCALPHA)
        for i in range(30):
            alpha = max(0, 255 - i * 10)
            pygame.draw.rect(self.image, (*color[:3], alpha), (0, i, 4, 1))
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.lifetime = 8
        
    def update(self):
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()

class MuzzleFlash(pygame.sprite.Sprite):
    """Błysk z lufy"""
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.circle(self.image, WHITE, (10, 10), 10)
        pygame.draw.circle(self.image, YELLOW, (10, 10), 6)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.lifetime = 3
        
    def update(self):
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()

class Star(pygame.sprite.Sprite):
    """Gwiazda w tle z efektem migotania"""
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.size = random.choice([1, 1, 1, 2, 2, 3])
        self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        self.brightness = random.randint(100, 255)
        self.update_image()
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH)
        self.rect.y = random.randint(0, HEIGHT)
        self.twinkle_speed = random.randint(1, 3)
        self.twinkle_offset = random.randint(0, 100)
        
    def update_image(self):
        self.image.fill((0, 0, 0, 0))
        color = (self.brightness, self.brightness, self.brightness)
        pygame.draw.circle(self.image, color, (self.size, self.size), self.size)
        
    def update(self):
        # Efekt migotania
        self.twinkle_offset += self.twinkle_speed
        self.brightness = int(150 + 105 * abs(pygame.math.Vector2(0, 1).rotate(self.twinkle_offset).y))
        self.update_image()

class ScorePopup(pygame.sprite.Sprite):
    """Wyświetla zdobyte punkty nad zniszczonym wrogiem"""
    def __init__(self, x, y, points):
        pygame.sprite.Sprite.__init__(self)
        font = pygame.font.Font(None, 28)
        self.image = font.render(f"+{points}", True, YELLOW)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speedy = -2
        self.lifetime = 30
        
    def update(self):
        self.rect.y += self.speedy
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()

class PowerUp(pygame.sprite.Sprite):
    """Różne rodzaje power-upów"""
    TYPES = {
        'shield': {'color': CYAN, 'symbol': '🛡', 'name': 'Tarcza'},
        'rapid_fire': {'color': ORANGE, 'symbol': '⚡', 'name': 'Szybki ogień'},
        'triple_shot': {'color': PURPLE, 'symbol': '⚔', 'name': 'Potrójny strzał'},
        'life': {'color': GREEN, 'symbol': '❤', 'name': 'Dodatkowe życie'},
        'bomb': {'color': RED, 'symbol': '💣', 'name': 'Bomba'},
        'speed': {'color': YELLOW, 'symbol': '⚡', 'name': 'Prędkość'}
    }
    
    def __init__(self, x, y, powerup_type=None):
        pygame.sprite.Sprite.__init__(self)
        if powerup_type is None:
            # Losowy powerup z wagami
            types = ['shield', 'rapid_fire', 'triple_shot', 'life', 'bomb', 'speed']
            weights = [20, 25, 20, 10, 15, 10]  # Rzadsze życie
            self.powerup_type = random.choices(types, weights=weights)[0]
        else:
            self.powerup_type = powerup_type
        
        self.info = self.TYPES[self.powerup_type]
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.speedy = 2
        self.animation_frame = 0
        self.draw_powerup()
        
    def draw_powerup(self):
        """Rysuje powerup z efektami"""
        # Zewnętrzna poświata
        glow_size = int(45 + 5 * abs(pygame.math.Vector2(0, 1).rotate(self.animation_frame * 5).y))
        for i in range(3):
            alpha = 60 - i * 20
            radius = glow_size - i * 8
            glow_surface = pygame.Surface((80, 80), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (*self.info['color'], alpha), (40, 40), radius)
            self.image.blit(glow_surface, (-20, -20))
        
        # Główny kształt - sześciokąt
        points = []
        for i in range(6):
            angle = i * 60 + self.animation_frame * 2
            x = 20 + int(15 * pygame.math.Vector2(1, 0).rotate(angle).x)
            y = 20 + int(15 * pygame.math.Vector2(1, 0).rotate(angle).y)
            points.append((x, y))
        pygame.draw.polygon(self.image, self.info['color'], points)
        pygame.draw.polygon(self.image, WHITE, points, 2)
        
        # Wewnętrzny krąg
        pygame.draw.circle(self.image, BLACK, (20, 20), 10)
        pygame.draw.circle(self.image, self.info['color'], (20, 20), 10, 2)
        
        # Symbol (tekst zamiast emoji dla lepszej kompatybilności)
        font = pygame.font.Font(None, 24)
        symbols = {
            'shield': 'S',
            'rapid_fire': 'R',
            'triple_shot': '3',
            'life': '+',
            'bomb': 'B',
            'speed': '>>'
        }
        symbol_text = font.render(symbols[self.powerup_type], True, WHITE)
        symbol_rect = symbol_text.get_rect(center=(20, 20))
        self.image.blit(symbol_text, symbol_rect)
        
    def update(self):
        self.rect.y += self.speedy
        self.animation_frame += 1
        
        # Odrysuj co kilka klatek dla animacji
        if self.animation_frame % 3 == 0:
            self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
            self.draw_powerup()
        
        # Usuń jeśli wyleciał poza ekran
        if self.rect.top > HEIGHT:
            self.kill()
    
    def apply(self, player):
        """Aplikuje efekt powerupu do gracza"""
        if self.powerup_type == 'shield':
            player.shield_active = True
            player.shield_timer = 300  # 5 sekund
            return "Tarcza aktywowana!"
            
        elif self.powerup_type == 'rapid_fire':
            player.shoot_delay = 100  # Szybszy strzał
            player.rapid_fire_timer = 300
            return "Szybki ogień!"
            
        elif self.powerup_type == 'triple_shot':
            player.triple_shot = True
            player.triple_shot_timer = 300
            return "Potrójny strzał!"
            
        elif self.powerup_type == 'life':
            player.lives += 1
            return "Dodatkowe życie!"
            
        elif self.powerup_type == 'bomb':
            # Zniszcz wszystkich wrogów na ekranie
            for enemy in enemies:
                explosion = Explosion(enemy.rect.center, 'normal')
                all_sprites.add(explosion)
                explosions.add(explosion)
            enemies.empty()
            return "BOMBA! Wszyscy wrogowie zniszczeni!"
            
        elif self.powerup_type == 'speed':
            player.speed_boost = True
            player.speed_boost_timer = 300
            return "Zwiększona prędkość!"

class PowerUpNotification(pygame.sprite.Sprite):
    """Powiadomienie o zebranym powerupie"""
    def __init__(self, text, color):
        pygame.sprite.Sprite.__init__(self)
        font = pygame.font.Font(None, 32)
        self.image = font.render(text, True, color)
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH / 2
        self.rect.y = HEIGHT / 2 - 50
        self.lifetime = 60
        self.alpha = 255
        
    def update(self):
        self.lifetime -= 1
        self.rect.y -= 1
        
        # Zanikanie
        if self.lifetime < 30:
            self.alpha = int((self.lifetime / 30) * 255)
            self.image.set_alpha(self.alpha)
        
        if self.lifetime <= 0:
            self.kill()

# Funkcje pomocnicze
def create_enemy_formation():
    for row in range(4):
        for col in range(8):
            enemy_type = row % 3
            x = 100 + col * 80
            y = 50 + row * 60
            enemy = Enemy(x, y, enemy_type)
            all_sprites.add(enemy)
            enemies.add(enemy)

def draw_text(surf, text, size, x, y, color=WHITE, align="center"):
    """Rysuje tekst na ekranie"""
    font = pygame.font.Font(None, size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    if align == "center":
        text_rect.midtop = (x, y)
    elif align == "left":
        text_rect.topleft = (x, y)
    elif align == "right":
        text_rect.topright = (x, y)
    surf.blit(text_surface, text_rect)

def show_menu():
    """Wyświetla menu główne"""
    menu_options = ["NOWA GRA", "TOP 5", "POMOC", "WYJDŹ"]
    selected = 0
    
    # Animowane gwiazdy w tle
    background_stars = []
    for _ in range(100):
        background_stars.append({
            'x': random.randint(0, WIDTH),
            'y': random.randint(0, HEIGHT),
            'size': random.choice([1, 2, 3]),
            'speed': random.uniform(0.1, 0.5),
            'brightness': random.randint(100, 255)
        })
    
    menu_running = True
    animation_offset = 0
    
    while menu_running:
        clock.tick(FPS)
        animation_offset += 1
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(menu_options)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(menu_options)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    if selected == 0:
                        return "new_game"
                    elif selected == 1:
                        return "highscores"
                    elif selected == 2:
                        return "help"
                    elif selected == 3:
                        return "quit"
        
        screen.fill(BLACK)
        
        # Animowane gwiazdy w tle
        for star in background_stars:
            star['y'] += star['speed']
            if star['y'] > HEIGHT:
                star['y'] = 0
                star['x'] = random.randint(0, WIDTH)
            
            # Efekt migotania
            twinkle = int(star['brightness'] + 50 * pygame.math.Vector2(0, 1).rotate(animation_offset * 2).y)
            twinkle = max(50, min(255, twinkle))
            pygame.draw.circle(screen, (twinkle, twinkle, twinkle), (int(star['x']), int(star['y'])), star['size'])
        
        # Tytuł z cieniem i efektem gradientu
        title_colors = [
            (255, 255, 0),   # Żółty
            (255, 200, 0),   # Pomarańczowy
            (255, 150, 0),   # Ciemny pomarańczowy
        ]
        
        # Cień tytułu
        draw_text(screen, "GALAGA", 82, WIDTH / 2 + 4, 84, (50, 50, 0))
        
        # Główny tytuł z animacją
        for i, color in enumerate(title_colors):
            offset = int(5 * pygame.math.Vector2(0, 1).rotate(animation_offset * 2 + i * 30).y)
            draw_text(screen, "GALAGA", 80 - i * 2, WIDTH / 2, 80 + offset, color)
        
        # Podtytuł
        draw_text(screen, "Classic Arcade Action", 22, WIDTH / 2, 170, CYAN)
        
        # Linia ozdobna
        for i in range(3):
            y = 200 + i * 2
            pygame.draw.line(screen, (0, 200 - i * 50, 200 - i * 50), (WIDTH / 2 - 150, y), (WIDTH / 2 + 150, y), 1)
        
        # Opcje menu z efektami
        for i, option in enumerate(menu_options):
            y_pos = 250 + i * 70
            
            if i == selected:
                # Wyróżnienie wybranej opcji
                color = GREEN
                size = 45
                
                # Pulsujące tło
                pulse = int(50 + 30 * abs(pygame.math.Vector2(0, 1).rotate(animation_offset * 5).y))
                glow_rect = pygame.Surface((300, 60), pygame.SRCALPHA)
                pygame.draw.rect(glow_rect, (0, pulse, 0, 80), glow_rect.get_rect(), border_radius=10)
                screen.blit(glow_rect, (WIDTH / 2 - 150, y_pos - 10))
                
                # Wskaźnik wyboru
                arrow_offset = int(5 * pygame.math.Vector2(0, 1).rotate(animation_offset * 8).x)
                draw_text(screen, "►", 45, WIDTH / 2 - 160 + arrow_offset, y_pos, GREEN)
                draw_text(screen, "◄", 45, WIDTH / 2 + 160 - arrow_offset, y_pos, GREEN)
            else:
                color = WHITE
                size = 35
            
            # Cień tekstu
            draw_text(screen, option, size, WIDTH / 2 + 2, y_pos + 2, (30, 30, 30))
            # Główny tekst
            draw_text(screen, option, size, WIDTH / 2, y_pos, color)
        
        # Instrukcja
        draw_text(screen, "Użyj strzałek ↑↓ i ENTER", 20, WIDTH / 2, HEIGHT - 80, CYAN)
        
        # Informacje o autorze i prawach autorskich
        draw_text(screen, "polsoft.ITS™ London", 18, WIDTH / 2, HEIGHT - 50, PURPLE)
        draw_text(screen, "2026© Sebastian Januchowski. All rights reserved.", 16, WIDTH / 2, HEIGHT - 25, (150, 150, 150))
        
        pygame.display.flip()
    
    return "quit"

def show_highscores():
    """Wyświetla najlepsze wyniki"""
    highscores = load_highscores()
    
    waiting = True
    while waiting:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                waiting = False
        
        screen.fill(BLACK)
        
        # Gwiazdki w tle
        for i in range(50):
            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)
            pygame.draw.circle(screen, (100, 100, 100), (x, y), 1)
        
        draw_text(screen, "TOP 5 WYNIKÓW", 60, WIDTH / 2, 50, YELLOW)
        
        # Linia oddzielająca
        pygame.draw.line(screen, WHITE, (WIDTH / 2 - 200, 120), (WIDTH / 2 + 200, 120), 2)
        
        # Wyświetl ścieżkę do pliku z danymi (mała czcionka)
        settings_path = str(SETTINGS_FILE)
        draw_text(screen, f"Dane: {settings_path}", 14, WIDTH / 2, 130, (120, 120, 120))
        
        if highscores:
            for i, hs in enumerate(highscores):
                # Kolor zależny od miejsca
                if i == 0:
                    color = ORANGE
                    medal = "🥇"
                elif i == 1:
                    color = (192, 192, 192)  # Srebrny
                    medal = "🥈"
                elif i == 2:
                    color = (205, 127, 50)  # Brązowy
                    medal = "🥉"
                else:
                    color = WHITE
                    medal = f"{i+1}."
                
                y_pos = 180 + i * 70
                draw_text(screen, medal, 35, WIDTH / 2 - 200, y_pos, color, "left")
                draw_text(screen, hs['name'], 35, WIDTH / 2 - 50, y_pos, color, "center")
                draw_text(screen, str(hs['score']), 35, WIDTH / 2 + 150, y_pos, color, "right")
        else:
            draw_text(screen, "Brak wyników", 30, WIDTH / 2, 270, WHITE)
            draw_text(screen, "Zagraj i ustanów rekord!", 25, WIDTH / 2, 320, GREEN)
        
        draw_text(screen, "Naciśnij dowolny klawisz, aby wrócić", 22, WIDTH / 2, HEIGHT - 50, GREEN)
        
        pygame.display.flip()
    
    return "menu"

def show_help():
    """Wyświetla ekran pomocy"""
    waiting = True
    while waiting:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                waiting = False
        
        screen.fill(BLACK)
        
        # Gwiazdki w tle
        for i in range(40):
            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)
            pygame.draw.circle(screen, (100, 100, 100), (x, y), 1)
        
        draw_text(screen, "JAK GRAĆ", 60, WIDTH / 2, 30, YELLOW)
        pygame.draw.line(screen, WHITE, (WIDTH / 2 - 150, 90), (WIDTH / 2 + 150, 90), 2)
        
        # Sterowanie
        draw_text(screen, "STEROWANIE:", 40, WIDTH / 2, 110, WHITE)
        draw_text(screen, "← →  Ruch statku w lewo/prawo", 28, WIDTH / 2, 160, GREEN)
        draw_text(screen, "SPACJA  Strzał", 28, GREEN, 195, GREEN)
        
        # Powerupy
        pygame.draw.line(screen, CYAN, (WIDTH / 2 - 250, 230), (WIDTH / 2 + 250, 230), 1)
        draw_text(screen, "POWER-UPY:", 35, WIDTH / 2, 240, WHITE)
        powerup_info = [
            ("S - Tarcza (5s ochrony)", CYAN, 275),
            ("R - Szybki ogień", ORANGE, 305),
            ("3 - Potrójny strzał", PURPLE, 335),
            ("+ - Dodatkowe życie", GREEN, 365),
            ("B - Bomba (niszczy wszystkich)", RED, 395),
            ("> - Zwiększona prędkość", YELLOW, 425),
        ]
        for text, color, y in powerup_info:
            draw_text(screen, text, 22, WIDTH / 2, y, color)
        
        # Punktacja
        pygame.draw.line(screen, CYAN, (WIDTH / 2 - 250, 455), (WIDTH / 2 + 250, 455), 1)
        draw_text(screen, "PUNKTACJA:", 35, WIDTH / 2, 465, WHITE)
        draw_text(screen, "Czerwony = 50 pkt | Niebieski = 80 pkt | Żółty = 100 pkt", 22, WIDTH / 2, 505, WHITE)
        
        # Informacje o autorze
        pygame.draw.line(screen, (100, 100, 100), (20, HEIGHT - 85), (WIDTH - 20, HEIGHT - 85), 1)
        draw_text(screen, f"v{__version__} | {__organization__}", 16, WIDTH / 2, HEIGHT - 70, PURPLE)
        draw_text(screen, f"{__author__} | {__email__}", 14, WIDTH / 2, HEIGHT - 50, (150, 150, 150))
        draw_text(screen, __copyright__, 14, WIDTH / 2, HEIGHT - 30, (150, 150, 150))
        
        draw_text(screen, "Naciśnij dowolny klawisz, aby wrócić", 20, WIDTH / 2, HEIGHT - 5, GREEN)
        
        pygame.display.flip()
    
    return "menu"

def show_game_over_screen(score):
    """Wyświetla ekran końca gry"""
    # Sprawdź czy wynik kwalifikuje się do Top 5
    highscores = load_highscores()
    is_highscore = len(highscores) < 5 or (score > 0 and score > highscores[-1]["score"])
    
    if is_highscore and score > 0:
        add_highscore(score)
    
    waiting = True
    while waiting:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                waiting = False
        
        screen.fill(BLACK)
        
        # Efekt eksplozji w tle
        for i in range(20):
            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)
            r = random.randint(1, 3)
            pygame.draw.circle(screen, RED if random.random() > 0.5 else YELLOW, (x, y), r)
        
        draw_text(screen, "KONIEC GRY", 70, WIDTH / 2, HEIGHT / 4, RED)
        
        # Wynik
        pygame.draw.rect(screen, PURPLE, (WIDTH / 2 - 180, HEIGHT / 2 - 30, 360, 70), 2)
        draw_text(screen, f"Twój wynik: {score}", 45, WIDTH / 2, HEIGHT / 2, WHITE)
        
        # Informacja o nowym rekordzie
        if is_highscore and score > 0:
            draw_text(screen, "★ NOWY REKORD! ★", 40, WIDTH / 2, HEIGHT / 2 + 70, YELLOW)
        
        draw_text(screen, "Naciśnij dowolny klawisz, aby kontynuować", 22, WIDTH / 2, HEIGHT * 3 / 4 + 50, GREEN)
        
        pygame.display.flip()
    
    return "menu"

def run_game():
    """Główna pętla gry"""
    global all_sprites, enemies, bullets, enemy_bullets, explosions, player, effects, engine_particles, stars, powerups
    
    # Inicjalizacja grup sprite'ów
    all_sprites = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    bullets = pygame.sprite.Group()
    enemy_bullets = pygame.sprite.Group()
    explosions = pygame.sprite.Group()
    effects = pygame.sprite.Group()
    engine_particles = pygame.sprite.Group()
    stars = pygame.sprite.Group()
    powerups = pygame.sprite.Group()
    
    # Tworzenie gwiazd w tle
    for _ in range(100):
        star = Star()
        all_sprites.add(star)
        stars.add(star)
    
    player = Player()
    all_sprites.add(player)
    create_enemy_formation()
    
    score = 0
    level = 1
    game_over = False
    enemies_killed = 0  # Licznik do powerupów
    
    # Pętla gry
    running = True
    while running:
        clock.tick(FPS)
        
        # Obsługa zdarzeń
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not game_over:
                    player.shoot()
                elif event.key == pygame.K_ESCAPE:
                    return "menu"
        
        # Aktualizacja
        if not game_over:
            all_sprites.update()
            
            # Kolizje - pociski gracza z wrogami
            hits = pygame.sprite.groupcollide(enemies, bullets, True, True)
            for hit in hits:
                score += hit.points
                enemies_killed += 1
                explosion = Explosion(hit.rect.center, 'normal')
                all_sprites.add(explosion)
                explosions.add(explosion)
                
                # Dodaj efekt punktów
                score_popup = ScorePopup(hit.rect.centerx, hit.rect.centery, hit.points)
                all_sprites.add(score_popup)
                effects.add(score_popup)
                
                # Szansa na powerup (co 5-10 wrogów)
                if enemies_killed % random.randint(5, 10) == 0:
                    powerup = PowerUp(hit.rect.centerx, hit.rect.centery)
                    all_sprites.add(powerup)
                    powerups.add(powerup)
            
            # Kolizje - powerupy z graczem
            powerup_hits = pygame.sprite.spritecollide(player, powerups, True)
            for powerup in powerup_hits:
                message = powerup.apply(player)
                notification = PowerUpNotification(message, powerup.info['color'])
                all_sprites.add(notification)
                effects.add(notification)
            
            # Kolizje - pociski wrogów z graczem
            hits = pygame.sprite.spritecollide(player, enemy_bullets, True)
            if hits and not player.shield_active:
                player.lives -= 1
                explosion = Explosion(player.rect.center, 'large')
                all_sprites.add(explosion)
                explosions.add(explosion)
                if player.lives <= 0:
                    game_over = True
                else:
                    # Tarcza czasowa po trafieniu
                    player.shield_active = True
                    player.shield_timer = 60
            
            # Kolizje - wrogowie z graczem
            hits = pygame.sprite.spritecollide(player, enemies, True)
            if hits and not player.shield_active:
                player.lives -= 1
                explosion = Explosion(player.rect.center, 'large')
                all_sprites.add(explosion)
                explosions.add(explosion)
                if player.lives <= 0:
                    game_over = True
            
            # Sprawdzanie czy wszyscy wrogowie zostali pokonani
            if len(enemies) == 0:
                level += 1
                create_enemy_formation()
                # Nagroda za ukończenie poziomu
                score += level * 100
                # Gwarantowany powerup życia co 3 poziomy
                if level % 3 == 0:
                    powerup = PowerUp(WIDTH / 2, 100, 'life')
                    all_sprites.add(powerup)
                    powerups.add(powerup)
        else:
            # Koniec gry
            return show_game_over_screen(score)
        
        # Rysowanie
        screen.fill(BLACK)
        
        # Gwiazdy w tle
        stars.draw(screen)
        
        # Pozostałe elementy
        engine_particles.draw(screen)
        bullets.draw(screen)
        enemy_bullets.draw(screen)
        enemies.draw(screen)
        powerups.draw(screen)
        explosions.draw(screen)
        effects.draw(screen)
        
        # Gracz
        screen.blit(player.image, player.rect)
        
        # Tarcza gracza
        if player.shield_active:
            shield_surface = pygame.Surface((player.rect.width + 20, player.rect.height + 20), pygame.SRCALPHA)
            alpha = int(100 + 50 * abs(pygame.math.Vector2(0, 1).rotate(player.shield_timer * 10).y))
            pygame.draw.ellipse(shield_surface, (0, 255, 255, alpha), shield_surface.get_rect(), 3)
            screen.blit(shield_surface, (player.rect.x - 10, player.rect.y - 10))
        
        # HUD - Wyświetlanie informacji z lepszą grafiką
        # Panel wyników
        pygame.draw.rect(screen, (20, 20, 60), (10, 5, 180, 40), border_radius=5)
        pygame.draw.rect(screen, CYAN, (10, 5, 180, 40), 2, border_radius=5)
        draw_text(screen, f"WYNIK: {score}", 24, 100, 15, YELLOW, "center")
        
        # Panel poziomu
        pygame.draw.rect(screen, (20, 20, 60), (WIDTH//2 - 80, 5, 160, 40), border_radius=5)
        pygame.draw.rect(screen, YELLOW, (WIDTH//2 - 80, 5, 160, 40), 2, border_radius=5)
        draw_text(screen, f"POZIOM {level}", 24, WIDTH // 2, 15, YELLOW)
        
        # Panel żyć
        pygame.draw.rect(screen, (20, 20, 60), (WIDTH - 190, 5, 180, 40), border_radius=5)
        pygame.draw.rect(screen, GREEN, (WIDTH - 190, 5, 180, 40), 2, border_radius=5)
        # Rysuj ikonki życia
        for i in range(player.lives):
            mini_ship = pygame.Surface((20, 15), pygame.SRCALPHA)
            pygame.draw.polygon(mini_ship, GREEN, [(10, 0), (0, 15), (7, 12), (13, 12), (20, 15)])
            screen.blit(mini_ship, (WIDTH - 170 + i * 25, 18))
        
        # Wskaźniki aktywnych powerupów (prawy górny róg)
        powerup_y = 55
        if player.rapid_fire_timer > 0:
            pygame.draw.rect(screen, (60, 30, 0), (WIDTH - 190, powerup_y, 180, 25), border_radius=3)
            pygame.draw.rect(screen, ORANGE, (WIDTH - 190, powerup_y, 180, 25), 2, border_radius=3)
            bar_width = int((player.rapid_fire_timer / 300) * 176)
            pygame.draw.rect(screen, ORANGE, (WIDTH - 188, powerup_y + 2, bar_width, 21), border_radius=2)
            draw_text(screen, "Szybki ogień", 18, WIDTH - 100, powerup_y + 5, WHITE, "center")
            powerup_y += 30
            
        if player.triple_shot_timer > 0:
            pygame.draw.rect(screen, (30, 0, 60), (WIDTH - 190, powerup_y, 180, 25), border_radius=3)
            pygame.draw.rect(screen, PURPLE, (WIDTH - 190, powerup_y, 180, 25), 2, border_radius=3)
            bar_width = int((player.triple_shot_timer / 300) * 176)
            pygame.draw.rect(screen, PURPLE, (WIDTH - 188, powerup_y + 2, bar_width, 21), border_radius=2)
            draw_text(screen, "Potrójny strzał", 18, WIDTH - 100, powerup_y + 5, WHITE, "center")
            powerup_y += 30
            
        if player.speed_boost_timer > 0:
            pygame.draw.rect(screen, (60, 60, 0), (WIDTH - 190, powerup_y, 180, 25), border_radius=3)
            pygame.draw.rect(screen, YELLOW, (WIDTH - 190, powerup_y, 180, 25), 2, border_radius=3)
            bar_width = int((player.speed_boost_timer / 300) * 176)
            pygame.draw.rect(screen, YELLOW, (WIDTH - 188, powerup_y + 2, bar_width, 21), border_radius=2)
            draw_text(screen, "Prędkość", 18, WIDTH - 100, powerup_y + 5, WHITE, "center")
            powerup_y += 30
        
        # Informacja o ESC
        draw_text(screen, "ESC - Menu", 18, WIDTH - 70, HEIGHT - 25, CYAN, "right")
        
        pygame.display.flip()
    
    return "menu"

# Główna pętla programu
def main():
    """Główna funkcja uruchamiająca grę"""
    # Wyświetl informacje o autorze w konsoli
    print("=" * 60)
    print(f"  GALAGA v{__version__}")
    print(f"  {__organization__}")
    print(f"  Autor: {__author__}")
    print(f"  Email: {__email__}")
    print(f"  GitHub: https://github.com/seb07uk")
    print(f"  {__copyright__}")
    print("=" * 60)
    print(f"\nPlik z ustawieniami i wynikami:")
    print(f"  {SETTINGS_FILE}")
    print("=" * 60)
    print()
    
    # Upewnij się, że plik konfiguracyjny istnieje
    if not SETTINGS_FILE.exists():
        print("Tworzenie nowego pliku z ustawieniami...")
        save_settings(DEFAULT_SETTINGS)
        print("✓ Plik utworzony pomyślnie!")
    else:
        print("✓ Plik z ustawieniami wczytany pomyślnie!")
    print()
    
    state = "menu"
    
    while state != "quit":
        if state == "menu":
            state = show_menu()
        elif state == "new_game":
            state = run_game()
        elif state == "highscores":
            state = show_highscores()
        elif state == "help":
            state = show_help()
    
    pygame.quit()

if __name__ == "__main__":
    main()