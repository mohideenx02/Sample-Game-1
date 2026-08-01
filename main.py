import pygame
import sys
import random
import math
import json
import os

# Initialize Pygame & Mixer
pygame.init()
pygame.mixer.init()

# Screen Dimensions
WIDTH, HEIGHT = 800, 650
SCREEN = pygame.display.set_caption("Turbo Racer 2D - Armed & Wanted Edition")
screen = pygame.display.set_mode((WIDTH, HEIGHT))

# Color Palette (Dark modern neon aesthetic)
COLOR_BG = (20, 24, 33)
COLOR_GRASS = (28, 40, 32)
COLOR_ROAD = (40, 44, 52)
COLOR_LINE = (240, 240, 242)
COLOR_YELLOW_LINE = (255, 204, 0)
COLOR_HUD_BG = (15, 18, 25, 210)

# Colors for enemy cars
ENEMY_COLORS = [
    {"body": (235, 50, 50), "accent": (160, 20, 20)},   # Crimson Red
    {"body": (155, 48, 255), "accent": (100, 20, 180)}, # Purple Fury
    {"body": (46, 204, 113), "accent": (30, 140, 75)},   # Neon Emerald
    {"body": (241, 196, 15), "accent": (180, 140, 10)}, # Vibrant Gold
    {"body": (230, 126, 34), "accent": (170, 80, 20)},  # Blaze Orange
]

# Audio Synthesizer
class SoundFx:
    def __init__(self):
        self.enabled = True
        try:
            pygame.mixer.set_num_channels(12)
            self.coin_sound = self._make_beep(880, 0.1, 0.3)
            self.shield_sound = self._make_beep(523, 0.2, 0.4, chord=659)
            self.crash_sound = self._make_noise(0.4)
            self.switch_sound = self._make_beep(600, 0.06, 0.2)
            self.siren_sound = self._make_beep(1050, 0.2, 0.4, chord=750)
            self.click_sound = self._make_beep(440, 0.05, 0.25)
            self.escape_sound = self._make_beep(700, 0.15, 0.3, chord=900)
            self.radio_sound = self._make_noise(0.12, volume=0.25)
            self.shoot_sound = self._make_beep(950, 0.05, 0.35, chord=1200)
        except Exception as e:
            print("Audio setup skipped:", e)
            self.enabled = False

    def _make_beep(self, freq, duration, volume=0.3, chord=None):
        if not pygame.mixer.get_init():
            return None
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        buf = bytearray()
        for i in range(n_samples):
            t = float(i) / sample_rate
            val = math.sin(2.0 * math.pi * freq * t)
            if chord:
                val += math.sin(2.0 * math.pi * chord * t)
                val *= 0.5
            val *= math.exp(-3 * t / duration)
            int_val = int(val * 32767 * volume)
            buf.extend(int_val.to_bytes(2, byteorder='little', signed=True))
            buf.extend(int_val.to_bytes(2, byteorder='little', signed=True))
        return pygame.mixer.Sound(buffer=bytes(buf))

    def _make_noise(self, duration, volume=0.4):
        if not pygame.mixer.get_init():
            return None
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        buf = bytearray()
        for i in range(n_samples):
            t = float(i) / sample_rate
            val = (random.random() * 2 - 1) * math.exp(-2 * t / duration)
            int_val = int(val * 32767 * volume)
            buf.extend(int_val.to_bytes(2, byteorder='little', signed=True))
            buf.extend(int_val.to_bytes(2, byteorder='little', signed=True))
        return pygame.mixer.Sound(buffer=bytes(buf))

    def play(self, sound):
        if self.enabled and sound:
            try:
                sound.play()
            except Exception:
                pass

sound_fx = SoundFx()

# Save System
SAVE_FILE = "highscore.json"

def load_save_data():
    default_data = {"highscore": 0, "selected_car": 0}
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, 'r') as f:
                data = json.load(f)
                return {
                    "highscore": data.get("highscore", 0),
                    "selected_car": data.get("selected_car", 0)
                }
        except Exception:
            return default_data
    return default_data

def save_game_data(highscore=None, selected_car=None):
    try:
        current = load_save_data()
        if highscore is not None and highscore > current["highscore"]:
            current["highscore"] = highscore
        if selected_car is not None:
            current["selected_car"] = selected_car
        with open(SAVE_FILE, 'w') as f:
            json.dump(current, f)
    except Exception:
        pass

# Road Layout Setup
ROAD_MARGIN = 160
ROAD_WIDTH = WIDTH - 2 * ROAD_MARGIN
NUM_LANES = 4
LANE_WIDTH = ROAD_WIDTH // NUM_LANES
LANE_CENTERS = [ROAD_MARGIN + LANE_WIDTH * i + LANE_WIDTH // 2 for i in range(NUM_LANES)]

# Playable Car Database
CAR_MODELS = [
    {
        "id": "cyber_streak",
        "name": "CYBER STREAK",
        "tagline": "Dual Machine Gun Sportscar",
        "body_color": (0, 210, 255),
        "accent_color": (240, 245, 255),
        "glass_color": (120, 200, 255),
        "light_color": (220, 255, 255),
        "base_speed": 8.0,
        "max_speed": 18.0,
        "accel": 0.25,
        "steering_speed": 7.5,
        "shield_boost": 450,
        "particle_type": "smoke",
        "stats": {"Speed": 7, "Accel": 7, "Handling": 7}
    },
    {
        "id": "crimson_phantom",
        "name": "CRIMSON PHANTOM",
        "tagline": "Heavy Cannon Supercar",
        "body_color": (235, 35, 60),
        "accent_color": (30, 30, 35),
        "glass_color": (255, 160, 160),
        "light_color": (255, 220, 100),
        "base_speed": 9.5,
        "max_speed": 22.0,
        "accel": 0.35,
        "steering_speed": 7.0,
        "shield_boost": 450,
        "particle_type": "spark",
        "stats": {"Speed": 10, "Accel": 9, "Handling": 6}
    },
    {
        "id": "neon_viper",
        "name": "NEON VIPER",
        "tagline": "Rapid Plasma Gun Hypercar",
        "body_color": (50, 230, 100),
        "accent_color": (255, 230, 0),
        "glass_color": (160, 255, 200),
        "light_color": (200, 255, 100),
        "base_speed": 8.5,
        "max_speed": 19.5,
        "accel": 0.30,
        "steering_speed": 9.2,
        "shield_boost": 450,
        "particle_type": "smoke",
        "stats": {"Speed": 8, "Accel": 8, "Handling": 10}
    },
    {
        "id": "solar_flare",
        "name": "SOLAR FLARE",
        "tagline": "Golden Vulcan Flame Car",
        "body_color": (255, 190, 0),
        "accent_color": (255, 80, 0),
        "glass_color": (255, 220, 150),
        "light_color": (255, 255, 200),
        "base_speed": 8.8,
        "max_speed": 20.5,
        "accel": 0.28,
        "steering_speed": 8.0,
        "shield_boost": 500,
        "particle_type": "spark",
        "stats": {"Speed": 9, "Accel": 8, "Handling": 8}
    },
    {
        "id": "shadow_stealth",
        "name": "SHADOW STEALTH",
        "tagline": "Stealth Turret Cruiser",
        "body_color": (28, 28, 36),
        "accent_color": (170, 50, 250),
        "glass_color": (200, 140, 255),
        "light_color": (220, 120, 255),
        "base_speed": 9.0,
        "max_speed": 21.0,
        "accel": 0.32,
        "steering_speed": 8.5,
        "shield_boost": 700,
        "particle_type": "smoke",
        "stats": {"Speed": 9, "Accel": 9, "Handling": 9}
    }
]

# Bullet Class for Unlimited Mounted Machine Gun & Rear Heavy Cannon
class Bullet:
    def __init__(self, x, y, direction="UP", is_heavy=False):
        self.x = x
        self.y = y
        self.direction = direction
        self.is_heavy = is_heavy
        if is_heavy:
            self.w = 14
            self.h = 24
            self.speed = -15.0 if direction == "UP" else 15.0
        else:
            self.w = 6
            self.h = 16
            self.speed = -18.0 if direction == "UP" else 18.0

    def get_rect(self):
        return pygame.Rect(self.x - self.w // 2, self.y - self.h // 2, self.w, self.h)

    def update(self):
        self.y += self.speed

    def draw(self, surface):
        ox, oy = int(self.x), int(self.y)
        color = (255, 230, 50) if self.direction == "UP" else (255, 80, 20)
        
        if self.is_heavy:
            pygame.draw.rect(surface, color, (ox - self.w // 2, oy - self.h // 2, self.w, self.h), border_radius=4)
            s = pygame.Surface((self.w + 16, self.h + 16), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (*color, 120), (0, 0, self.w + 16, self.h + 16))
            surface.blit(s, (ox - (self.w + 16) // 2, oy - (self.h + 16) // 2))
        else:
            pygame.draw.rect(surface, color, (ox - 3, oy - 8, 6, 16), border_radius=3)
            # Bullet glow
            s = pygame.Surface((18, 24), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (*color, 90), (0, 0, 18, 24))
            surface.blit(s, (ox - 9, oy - 12))

# Particle Class
class Particle:
    def __init__(self, x, y, p_type="smoke", color_override=None):
        self.x = x
        self.y = y
        self.type = p_type
        if p_type == "smoke":
            self.vx = random.uniform(-0.5, 0.5)
            self.vy = random.uniform(3.0, 6.0)
            self.radius = random.uniform(3, 7)
            self.life = 1.0
            self.decay = random.uniform(0.03, 0.06)
            self.color = color_override if color_override else (180, 200, 220)
        elif p_type == "spark":
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3, 10)
            self.vx = math.cos(angle) * speed
            self.vy = math.sin(angle) * speed
            self.radius = random.uniform(2, 5)
            self.life = 1.0
            self.decay = random.uniform(0.02, 0.04)
            self.color = color_override if color_override else random.choice([(255, 215, 0), (255, 100, 0), (255, 50, 50), (255, 255, 255)])

    def update(self, road_speed=0):
        if self.type == "smoke":
            self.y += self.vy + road_speed * 0.2
        else:
            self.y += self.vy
        self.x += self.vx
        self.life -= self.decay
        self.radius = max(0.5, self.radius * 0.96)

    def draw(self, surface):
        if self.life > 0:
            alpha = max(0, min(255, int(self.life * 255)))
            s = pygame.Surface((int(self.radius * 2 + 2), int(self.radius * 2 + 2)), pygame.SRCALPHA)
            color_with_alpha = (*self.color[:3], alpha)
            pygame.draw.circle(s, color_with_alpha, (int(self.radius + 1), int(self.radius + 1)), int(self.radius))
            surface.blit(s, (self.x - self.radius - 1, self.y - self.radius - 1))

# Roadside Speed Limit Sign Post
class SpeedLimitSign:
    def __init__(self, speed_kph):
        self.speed_kph = speed_kph
        self.x = WIDTH - ROAD_MARGIN + 25
        self.y = -90
        self.w = 50
        self.h = 65

    def update(self, player_speed):
        self.y += player_speed

    def draw(self, surface):
        ox, oy = self.x, self.y
        pygame.draw.rect(surface, (120, 130, 140), (ox + 22, oy + self.h, 6, 40))
        pygame.draw.rect(surface, (245, 245, 250), (ox, oy, self.w, self.h), border_radius=6)
        pygame.draw.rect(surface, (20, 20, 25), (ox, oy, self.w, self.h), width=2, border_radius=6)
        pygame.draw.circle(surface, (220, 30, 30), (ox + self.w // 2, oy + 28), 20, width=4)

        font = pygame.font.SysFont("arial", 16, bold=True)
        txt = font.render(str(self.speed_kph), True, (20, 20, 25))
        surface.blit(txt, txt.get_rect(center=(ox + self.w // 2, oy + 28)))

        font_sub = pygame.font.SysFont("arial", 10, bold=True)
        lbl = font_sub.render("LIMIT", True, (80, 90, 100))
        surface.blit(lbl, lbl.get_rect(center=(ox + self.w // 2, oy + 53)))

# Police Interceptor Cruiser & SWAT SUV Units
class PoliceCar:
    def __init__(self, player_x, unit_type="cruiser", offset_x=0):
        self.w = 46 if unit_type == "cruiser" else 52
        self.h = 82 if unit_type == "cruiser" else 92
        self.unit_type = unit_type
        self.x = player_x + offset_x
        self.y = HEIGHT + 120
        self.light_timer = 0

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def update(self, player_x, player_y, player_speed):
        if self.x < player_x:
            self.x += min(3.4, player_x - self.x)
        elif self.x > player_x:
            self.x -= min(3.4, self.x - player_x)

        target_y = player_y + 86
        if self.y > target_y:
            self.y -= 4.8 if self.unit_type == "cruiser" else 5.2
        elif self.y < target_y:
            self.y += 2.0

        self.light_timer += 1

    def draw(self, surface):
        ox, oy = self.x, self.y
        # Drop Shadow
        s = pygame.Surface((self.w + 16, self.h + 16), pygame.SRCALPHA)
        pygame.draw.rect(s, (0, 0, 0, 140), (8, 10, self.w, self.h), border_radius=10)
        surface.blit(s, (ox - 4, oy - 4))

        wheel_w, wheel_h = 8, 16
        pygame.draw.rect(surface, (10, 10, 10), (ox - 2, oy + 8, wheel_w, wheel_h), border_radius=3)
        pygame.draw.rect(surface, (10, 10, 10), (ox + self.w - 6, oy + 8, wheel_w, wheel_h), border_radius=3)
        pygame.draw.rect(surface, (10, 10, 10), (ox - 2, oy + self.h - 22, wheel_w, wheel_h), border_radius=3)
        pygame.draw.rect(surface, (10, 10, 10), (ox + self.w - 6, oy + self.h - 22, wheel_w, wheel_h), border_radius=3)

        if self.unit_type == "cruiser":
            pygame.draw.rect(surface, (10, 12, 18), (ox, oy, self.w, self.h), border_radius=10) # 3D Base
            pygame.draw.rect(surface, (22, 28, 35), (ox + 2, oy + 2, self.w - 4, self.h - 4), border_radius=8) # Top
            pygame.draw.rect(surface, (200, 200, 205), (ox + 4, oy + 18, self.w - 8, 44), border_radius=4) # Roof Base
            pygame.draw.rect(surface, (255, 255, 255), (ox + 6, oy + 20, self.w - 12, 40), border_radius=3) # Roof Top
            label = "POLICE"
        else:
            pygame.draw.rect(surface, (8, 10, 12), (ox, oy, self.w, self.h), border_radius=8) # 3D Base
            pygame.draw.rect(surface, (18, 22, 28), (ox + 2, oy + 2, self.w - 4, self.h - 4), border_radius=6) # Top
            pygame.draw.rect(surface, (40, 45, 55), (ox + 4, oy + 12, self.w - 8, 64), border_radius=4) # Roof Base
            pygame.draw.rect(surface, (60, 65, 75), (ox + 6, oy + 14, self.w - 12, 60), border_radius=3) # Roof Top
            label = "S.W.A.T"

        pygame.draw.rect(surface, (30, 45, 60), (ox + 8, oy + 20, self.w - 16, 12), border_radius=3)
        pygame.draw.rect(surface, (30, 45, 60), (ox + 8, oy + 48, self.w - 16, 10), border_radius=2)
        # Glass Reflection
        pygame.draw.rect(surface, (150, 180, 210), (ox + 10, oy + 22, self.w - 20, 2), border_radius=1)

        font = pygame.font.SysFont("arial", 9, bold=True)
        txt = font.render(label, True, (255, 255, 255) if self.unit_type == "swat" else (20, 20, 20))
        surface.blit(txt, txt.get_rect(center=(ox + self.w // 2, oy + 40)))

        flash_state = (self.light_timer // 5) % 2
        color_left = (255, 30, 30) if flash_state == 0 else (30, 110, 255)
        color_right = (30, 110, 255) if flash_state == 0 else (255, 30, 30)

        pygame.draw.rect(surface, color_left, (ox + 8, oy + 32, 13, 6), border_radius=2)
        pygame.draw.rect(surface, color_right, (ox + self.w - 21, oy + 32, 13, 6), border_radius=2)

        glow_surf = pygame.Surface((self.w + 40, self.h + 40), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (*color_left, 45), (self.w // 2 + 20, 40), 30)
        surface.blit(glow_surf, (ox - 20, oy - 20))

# Police Roadblock Unit
class Roadblock:
    def __init__(self, lane):
        self.w = 54
        self.h = 85
        self.lane = lane
        self.x = LANE_CENTERS[lane] - self.w // 2
        self.y = -self.h - random.randint(20, 80)
        self.light_timer = 0

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def update(self, player_speed):
        self.y += player_speed
        self.light_timer += 1

    def draw(self, surface):
        ox, oy = self.x, self.y
        # Drop Shadow
        s = pygame.Surface((self.w + 16, self.h + 16), pygame.SRCALPHA)
        pygame.draw.rect(s, (0, 0, 0, 150), (8, 10, self.w, self.h), border_radius=6)
        surface.blit(s, (ox - 4, oy - 4))

        # 3D Base
        pygame.draw.rect(surface, (10, 10, 15), (ox, oy, self.w, self.h), border_radius=6)
        pygame.draw.rect(surface, (30, 30, 35), (ox + 2, oy + 2, self.w - 4, self.h - 4), border_radius=5)
        
        # Red Section
        pygame.draw.rect(surface, (180, 20, 20), (ox + 4, oy + 4, self.w - 8, self.h - 8), border_radius=4) # Darker base
        pygame.draw.rect(surface, (230, 40, 40), (ox + 6, oy + 6, self.w - 12, self.h - 12), border_radius=3) # Top

        stripe_h = 14
        pygame.draw.rect(surface, (255, 200, 0), (ox, oy + 35, self.w, stripe_h))
        for x_off in range(0, self.w, 14):
            pygame.draw.polygon(surface, (20, 20, 20), [(ox + x_off, oy + 35), (ox + x_off + 7, oy + 35), (ox + x_off, oy + 49)])

        font = pygame.font.SysFont("arial", 10, bold=True)
        txt = font.render("STOP", True, (255, 255, 255))
        surface.blit(txt, txt.get_rect(center=(ox + self.w // 2, oy + 18)))

        flash_state = (self.light_timer // 6) % 2
        l_color = (255, 30, 30) if flash_state == 0 else (30, 110, 255)
        pygame.draw.circle(surface, l_color, (ox + self.w // 2, oy + 6), 6)

# Police Helicopter Unit (5-Star Wanted Level)
class PoliceHelicopter:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = 100
        self.rotor_angle = 0.0

    def update(self, player_x):
        self.x += (player_x - self.x) * 0.05
        self.rotor_angle += 0.4

    def draw(self, surface, player_x, player_y):
        beam_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        poly = [(int(self.x), int(self.y)), (int(player_x - 70), int(player_y + 120)), (int(player_x + 70), int(player_y + 120))]
        pygame.draw.polygon(beam_surf, (255, 255, 220, 40), poly)
        pygame.draw.circle(beam_surf, (255, 255, 200, 70), (int(player_x), int(player_y + 20)), 70)
        surface.blit(beam_surf, (0, 0))

        cx, cy = int(self.x), int(self.y)
        
        # High Altitude Drop Shadow
        shadow_surf = pygame.Surface((200, 200), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (0, 0, 0, 70), (50, 80, 100, 60))
        surface.blit(shadow_surf, (cx - 100, cy - 20))

        # Helicopter Body Bevel
        pygame.draw.ellipse(surface, (20, 25, 30), (cx - 24, cy - 14, 48, 28)) # Dark Base
        pygame.draw.ellipse(surface, (40, 45, 55), (cx - 22, cy - 12, 44, 24)) # Light Top
        
        pygame.draw.ellipse(surface, (90, 160, 210), (cx - 16, cy - 10, 32, 16))
        # Glass Specular
        pygame.draw.ellipse(surface, (200, 230, 255), (cx - 10, cy - 8, 20, 6))

        pygame.draw.line(surface, (20, 25, 35), (cx, cy + 12), (cx, cy + 38), 5)

        r_len = 50
        rx1 = cx + math.cos(self.rotor_angle) * r_len
        ry1 = cy + math.sin(self.rotor_angle) * 10
        rx2 = cx - math.cos(self.rotor_angle) * r_len
        ry2 = cy - math.sin(self.rotor_angle) * 10
        
        # Draw Rotor with motion blur
        pygame.draw.line(surface, (180, 190, 200), (rx1, ry1), (rx2, ry2), 4)
        pygame.draw.line(surface, (100, 110, 120), (cx + math.cos(self.rotor_angle + 1.5) * r_len, cy + math.sin(self.rotor_angle + 1.5) * 10), (cx - math.cos(self.rotor_angle + 1.5) * r_len, cy - math.sin(self.rotor_angle + 1.5) * 10), 4)

        pygame.draw.circle(surface, (255, 255, 180), (cx, cy + 10), 5)

# Player Car Class
class PlayerCar:
    def __init__(self, model_index=0):
        self.set_model(model_index)
        self.w = 44
        self.h = 80
        self.x = LANE_CENTERS[1] - self.w // 2
        self.y = HEIGHT - 140
        self.vx = 0
        self.vy = 0
        self.speed = self.base_speed
        self.min_speed = 4.0
        self.has_shield = False
        self.shield_timer = 0
        self.limiter_enabled = False
        self.tilt = 0.0
        self.shoot_cooldown = 0

    def set_model(self, model_index):
        self.model_index = model_index % len(CAR_MODELS)
        data = CAR_MODELS[self.model_index]
        self.name = data["name"]
        self.body_color = data["body_color"]
        self.accent_color = data["accent_color"]
        self.glass_color = data["glass_color"]
        self.light_color = data["light_color"]
        self.base_speed = data["base_speed"]
        self.max_speed = data["max_speed"]
        self.accel = data["accel"]
        self.steering_speed = data["steering_speed"]
        self.shield_boost = data["shield_boost"]
        self.particle_type = data["particle_type"]

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def get_kph(self):
        return int(self.speed * 12)

    def update(self, keys, active_limit_kph):
        steering = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            steering -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            steering += 1

        self.vx = steering * self.steering_speed
        self.x += self.vx

        target_tilt = steering * -7.0
        self.tilt += (target_tilt - self.tilt) * 0.2

        min_x = ROAD_MARGIN + 5
        max_x = WIDTH - ROAD_MARGIN - self.w - 5
        self.x = max(min_x, min(max_x, self.x))

        effective_max = self.max_speed
        if self.limiter_enabled:
            limit_speed_units = active_limit_kph / 12.0
            effective_max = min(self.max_speed, limit_speed_units)

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.speed = min(effective_max, self.speed + self.accel)
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.speed = max(self.min_speed, self.speed - self.accel * 1.5)
        else:
            if self.speed < self.base_speed:
                self.speed = min(self.base_speed, self.speed + self.accel * 0.5)
            elif self.speed > self.base_speed:
                self.speed = max(self.base_speed, self.speed - self.accel * 0.3)

        if self.has_shield:
            self.shield_timer -= 1
            if self.shield_timer <= 0:
                self.has_shield = False

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def draw(self, surface, custom_x=None, custom_y=None):
        rect = self.get_rect()
        cx = custom_x if custom_x is not None else rect.centerx
        cy = custom_y if custom_y is not None else rect.centery

        car_surf = pygame.Surface((self.w + 24, self.h + 24), pygame.SRCALPHA)
        ox, oy = 12, 12

        # Drop Shadow
        pygame.draw.rect(car_surf, (0, 0, 0, 130), (ox + 6, oy + 8, self.w, self.h), border_radius=12)

        wheel_w, wheel_h = 8, 16
        pygame.draw.rect(car_surf, (10, 10, 10), (ox, oy + 8, wheel_w, wheel_h), border_radius=3)
        pygame.draw.rect(car_surf, (10, 10, 10), (ox + self.w - wheel_w, oy + 8, wheel_w, wheel_h), border_radius=3)
        pygame.draw.rect(car_surf, (10, 10, 10), (ox, oy + self.h - 22, wheel_w, wheel_h), border_radius=3)
        pygame.draw.rect(car_surf, (10, 10, 10), (ox + self.w - wheel_w, oy + self.h - 22, wheel_w, wheel_h), border_radius=3)

        # 3D Body Base (Darker Bevel)
        body_rect_base = pygame.Rect(ox + 4, oy, self.w - 8, self.h)
        dark_body = (max(0, self.body_color[0]-45), max(0, self.body_color[1]-45), max(0, self.body_color[2]-45))
        pygame.draw.rect(car_surf, dark_body, body_rect_base, border_radius=12)
        
        # 3D Body Top (Main Color)
        body_rect_top = pygame.Rect(ox + 6, oy + 2, self.w - 12, self.h - 4)
        pygame.draw.rect(car_surf, self.body_color, body_rect_top, border_radius=10)

        stripe_rect = pygame.Rect(ox + self.w // 2 - 3, oy + 4, 6, self.h - 8)
        pygame.draw.rect(car_surf, self.accent_color, stripe_rect, border_radius=2)
        
        # Specular Highlight on Hood
        pygame.draw.rect(car_surf, (255, 255, 255, 60), (ox + 10, oy + 6, self.w - 20, 6), border_radius=2)

        # Mounted Machine Gun Barrels on Hood
        pygame.draw.rect(car_surf, (30, 30, 30), (ox + 10, oy - 4, 4, 10))
        pygame.draw.rect(car_surf, (30, 30, 30), (ox + self.w - 14, oy - 4, 4, 10))

        # High Load Weapon on the back side
        pygame.draw.rect(car_surf, (40, 40, 45), (ox + self.w // 2 - 10, oy + self.h - 18, 20, 14), border_radius=4)
        pygame.draw.rect(car_surf, (20, 20, 20), (ox + self.w // 2 - 5, oy + self.h - 8, 10, 18))
        pygame.draw.rect(car_surf, (255, 50, 0), (ox + self.w // 2 - 3, oy + self.h + 8, 6, 4))

        if self.model_index in [1, 2, 4]:
            wing_rect = pygame.Rect(ox + 2, oy + self.h - 6, self.w - 4, 5)
            pygame.draw.rect(car_surf, self.accent_color, wing_rect, border_radius=2)

        cabin_rect = pygame.Rect(ox + 8, oy + 22, self.w - 16, 32)
        pygame.draw.rect(car_surf, (25, 32, 40), cabin_rect, border_radius=6)

        front_glass = pygame.Rect(ox + 10, oy + 24, self.w - 20, 10)
        rear_glass = pygame.Rect(ox + 10, oy + 42, self.w - 20, 8)
        pygame.draw.rect(car_surf, self.glass_color, front_glass, border_radius=3)
        pygame.draw.rect(car_surf, self.glass_color, rear_glass, border_radius=2)

        pygame.draw.circle(car_surf, self.light_color, (ox + 8, oy + 4), 4)
        pygame.draw.circle(car_surf, self.light_color, (ox + self.w - 8, oy + 4), 4)

        pygame.draw.rect(car_surf, (255, 30, 30), (ox + 6, oy + self.h - 4, 8, 3), border_radius=1)
        pygame.draw.rect(car_surf, (255, 30, 30), (ox + self.w - 14, oy + self.h - 4, 8, 3), border_radius=1)

        rotated_surf = pygame.transform.rotate(car_surf, self.tilt)
        rot_rect = rotated_surf.get_rect(center=(cx, cy))
        surface.blit(rotated_surf, rot_rect)

        if custom_x is None:
            beam_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            beam_poly1 = [(cx - 15, cy - 20), (cx - 50, cy - 180), (cx - 5, cy - 180)]
            beam_poly2 = [(cx + 15, cy - 20), (cx + 5, cy - 180), (cx + 50, cy - 180)]
            pygame.draw.polygon(beam_surf, (*self.light_color[:3], 25), beam_poly1)
            pygame.draw.polygon(beam_surf, (*self.light_color[:3], 25), beam_poly2)
            surface.blit(beam_surf, (0, 0))

        if self.has_shield and custom_x is None:
            pulse = math.sin(pygame.time.get_ticks() * 0.01) * 3
            shield_radius = int(self.h // 2 + 12 + pulse)
            shield_surf = pygame.Surface((shield_radius * 2 + 10, shield_radius * 2 + 10), pygame.SRCALPHA)
            pygame.draw.circle(shield_surf, (0, 180, 255, 80), (shield_radius + 5, shield_radius + 5), shield_radius)
            pygame.draw.circle(shield_surf, (0, 230, 255, 200), (shield_radius + 5, shield_radius + 5), shield_radius, width=3)
            surface.blit(shield_surf, (cx - shield_radius - 5, cy - shield_radius - 5))

# Enemy Car Class
class EnemyCar:
    def __init__(self, lane, speed):
        self.w = 44
        self.h = 80
        self.lane = lane
        self.x = LANE_CENTERS[lane] - self.w // 2
        self.y = -self.h - random.randint(10, 100)
        self.speed = speed
        color_scheme = random.choice(ENEMY_COLORS)
        self.body_color = color_scheme["body"]
        self.accent_color = color_scheme["accent"]
        self.passed = False

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def update(self, player_speed):
        rel_speed = self.speed - (player_speed - 8.0)
        self.y += rel_speed

    def draw(self, surface):
        ox, oy = self.x, self.y
        # Drop Shadow
        s = pygame.Surface((self.w + 16, self.h + 16), pygame.SRCALPHA)
        pygame.draw.rect(s, (0, 0, 0, 120), (8, 10, self.w, self.h), border_radius=10)
        surface.blit(s, (ox - 4, oy - 4))

        wheel_w, wheel_h = 8, 16
        pygame.draw.rect(surface, (10, 10, 10), (ox - 2, oy + 8, wheel_w, wheel_h), border_radius=3)
        pygame.draw.rect(surface, (10, 10, 10), (ox + self.w - 6, oy + 8, wheel_w, wheel_h), border_radius=3)
        pygame.draw.rect(surface, (10, 10, 10), (ox - 2, oy + self.h - 22, wheel_w, wheel_h), border_radius=3)
        pygame.draw.rect(surface, (10, 10, 10), (ox + self.w - 6, oy + self.h - 22, wheel_w, wheel_h), border_radius=3)

        # 3D Body Base
        dark_body = (max(0, self.body_color[0]-50), max(0, self.body_color[1]-50), max(0, self.body_color[2]-50))
        pygame.draw.rect(surface, dark_body, (ox, oy, self.w, self.h), border_radius=10)
        pygame.draw.rect(surface, self.body_color, (ox + 2, oy + 2, self.w - 4, self.h - 4), border_radius=8)

        # Roof & Specular
        pygame.draw.rect(surface, self.accent_color, (ox + 6, oy + 12, self.w - 12, self.h - 24), border_radius=6)
        h_surf = pygame.Surface((self.w - 12, 4), pygame.SRCALPHA)
        h_surf.fill((255, 255, 255, 70))
        surface.blit(h_surf, (ox + 6, oy + 12))

        front_glass = pygame.Rect(ox + 8, oy + self.h - 26, self.w - 16, 10)
        rear_glass = pygame.Rect(ox + 8, oy + 14, self.w - 16, 8)
        pygame.draw.rect(surface, (30, 45, 60), front_glass, border_radius=2)
        pygame.draw.rect(surface, (30, 45, 60), rear_glass, border_radius=2)
        # Glass Reflection
        pygame.draw.rect(surface, (200, 220, 255), (ox + 10, oy + self.h - 24, self.w - 20, 2), border_radius=1)

        pygame.draw.circle(surface, (255, 40, 40), (int(ox + 8), int(oy + 5)), 3)
        pygame.draw.circle(surface, (255, 40, 40), (int(ox + self.w - 8), int(oy + 5)), 3)

# Collectibles
class Collectible:
    def __init__(self, lane, item_type="coin"):
        self.item_type = item_type
        self.radius = 16
        self.x = LANE_CENTERS[lane]
        self.y = -self.radius * 2
        self.angle = 0

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)

    def update(self, player_speed):
        self.y += 4.0 + (player_speed - 8.0) * 0.5
        self.angle += 0.1

    def draw(self, surface):
        # Drop shadow
        shadow_r = int(self.radius * 0.8)
        shadow_y = int(self.y + self.radius + 5)
        s = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (0, 0, 0, 90), (self.radius, self.radius * 2, shadow_r * 2, shadow_r))
        surface.blit(s, (int(self.x) - self.radius * 2, int(self.y) - self.radius * 2))
        
        if self.item_type == "coin":
            width_factor = abs(math.cos(self.angle))
            curr_w = max(4, int(self.radius * 2 * width_factor))
            coin_rect = pygame.Rect(self.x - curr_w // 2, self.y - self.radius, curr_w, self.radius * 2)
            pygame.draw.ellipse(surface, (200, 160, 0), coin_rect) # 3D Dark Edge
            
            coin_rect_inner = pygame.Rect(self.x - curr_w // 2 + 1, self.y - self.radius + 1, curr_w - 2, self.radius * 2 - 2)
            pygame.draw.ellipse(surface, (255, 215, 0), coin_rect_inner) # Bright center
            pygame.draw.ellipse(surface, (255, 255, 180), coin_rect, width=2)
        elif self.item_type == "shield":
            pulse = math.sin(pygame.time.get_ticks() * 0.008) * 2
            r = int(self.radius + pulse)
            pygame.draw.circle(surface, (0, 120, 200), (int(self.x), int(self.y)), r) # 3D Base
            pygame.draw.circle(surface, (0, 180, 255), (int(self.x), int(self.y) - 2), r) # Top bright
            pygame.draw.circle(surface, (255, 255, 255), (int(self.x), int(self.y) - 2), r - 4, width=2)
            font = pygame.font.SysFont("arial", 16, bold=True)
            txt = font.render("S", True, (255, 255, 255))
            surface.blit(txt, txt.get_rect(center=(int(self.x), int(self.y) - 2)))

# Main Game Engine Class
class Game:
    def __init__(self):
        self.clock = pygame.time.Clock()
        self.state = "MENU"
        save_data = load_save_data()
        self.high_score = save_data["highscore"]
        self.selected_car_index = save_data["selected_car"]
        self.player = PlayerCar(self.selected_car_index)
        self.enemies = []
        self.collectibles = []
        self.particles = []
        self.signs = []
        self.police_units = []
        self.roadblocks = []
        self.bullets = []
        self.helicopter = None

        # GTA Wanted Level System (0 to 5 Stars)
        self.wanted_level = 0
        self.heat_points = 0
        self.escape_timer = 0
        self.escape_banner_timer = 0
        self.combat_banner_timer = 0
        self.combat_banner_text = ""

        self.score = 0
        self.coins_collected = 0
        self.distance = 0.0
        self.road_offset = 0.0
        self.spawn_timer = 0
        self.collectible_timer = 0
        self.sign_timer = 0
        self.game_over_reason = "CRASHED!"

        self.speed_limits_pool = [140, 160, 180, 200]
        self.active_speed_limit = 160
        self.speeding_ticks = 0
        self.camera_flash = 0
        self.game_over_delay = 0

        # Fonts
        self.font_large = pygame.font.SysFont("arial", 46, bold=True)
        self.font_medium = pygame.font.SysFont("arial", 26, bold=True)
        self.font_small = pygame.font.SysFont("arial", 19, bold=True)

    def reset(self):
        self.player = PlayerCar(self.selected_car_index)
        self.enemies = []
        self.collectibles = []
        self.particles = []
        self.signs = []
        self.police_units = []
        self.roadblocks = []
        self.bullets = []
        self.helicopter = None

        self.wanted_level = 0
        self.heat_points = 0
        self.escape_timer = 0
        self.escape_banner_timer = 0
        self.combat_banner_timer = 0
        self.combat_banner_text = ""

        self.score = 0
        self.coins_collected = 0
        self.distance = 0.0
        self.spawn_timer = 0
        self.collectible_timer = 0
        self.sign_timer = 0
        self.active_speed_limit = 160
        self.speeding_ticks = 0
        self.camera_flash = 0
        self.game_over_delay = 0
        self.game_over_reason = "CRASHED!"
        save_data = load_save_data()
        self.high_score = save_data["highscore"]

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(60) / 1000.0

            keys = pygame.key.get_pressed()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == "PLAYING":
                            self.state = "PAUSED"
                        elif self.state == "PAUSED":
                            self.state = "PLAYING"
                        elif self.state == "GARAGE":
                            self.state = "MENU"
                    elif event.key == pygame.K_p and self.state in ["PLAYING", "PAUSED"]:
                        self.state = "PAUSED" if self.state == "PLAYING" else "PLAYING"

                    elif event.key == pygame.K_l and self.state == "PLAYING":
                        self.player.limiter_enabled = not self.player.limiter_enabled
                        sound_fx.play(sound_fx.click_sound)

                    elif self.state in ["MENU", "GARAGE"]:
                        if event.key in [pygame.K_LEFT, pygame.K_a]:
                            self.selected_car_index = (self.selected_car_index - 1) % len(CAR_MODELS)
                            self.player.set_model(self.selected_car_index)
                            save_game_data(selected_car=self.selected_car_index)
                            sound_fx.play(sound_fx.switch_sound)
                        elif event.key in [pygame.K_RIGHT, pygame.K_d]:
                            self.selected_car_index = (self.selected_car_index + 1) % len(CAR_MODELS)
                            self.player.set_model(self.selected_car_index)
                            save_game_data(selected_car=self.selected_car_index)
                            sound_fx.play(sound_fx.switch_sound)
                        elif event.key == pygame.K_g:
                            self.state = "GARAGE" if self.state == "MENU" else "MENU"
                            sound_fx.play(sound_fx.switch_sound)
                        elif event.key in [pygame.K_SPACE, pygame.K_RETURN]:
                            self.reset()
                            self.state = "PLAYING"

                    elif self.state == "GAMEOVER" and self.game_over_delay <= 0:
                        if event.key in [pygame.K_SPACE, pygame.K_RETURN, pygame.K_r]:
                            self.reset()
                            self.state = "PLAYING"
                        elif event.key == pygame.K_m:
                            self.state = "MENU"

            if self.state == "PLAYING":
                self.update_playing(keys)
            elif self.state in ["MENU", "GARAGE"]:
                self.road_offset = (self.road_offset + 3.0) % 60
            elif self.state == "GAMEOVER":
                if self.game_over_delay > 0:
                    self.game_over_delay -= 1
                for p in self.particles:
                    p.update(0)
                self.particles = [p for p in self.particles if p.life > 0]

            self.draw()

        pygame.quit()
        sys.exit()

    def update_playing(self, keys):
        self.player.update(keys, self.active_speed_limit)

        # Fire Mounted Cannon Bullets (Spacebar / J / Ctrl) - UNLIMITED AMMO
        if (keys[pygame.K_SPACE] or keys[pygame.K_j] or keys[pygame.K_LCTRL] or keys[pygame.K_f]) and self.player.shoot_cooldown <= 0:
            self.player.shoot_cooldown = 5  # Fire rapid round every 5 ticks
            cx = self.player.x + self.player.w // 2

            # Fire Forward Bullets (Up)
            self.bullets.append(Bullet(cx - 12, self.player.y, "UP"))
            self.bullets.append(Bullet(cx + 12, self.player.y, "UP"))

            # Fire High Load Rear Weapon (Down)
            self.bullets.append(Bullet(cx, self.player.y + self.player.h + 10, "DOWN", is_heavy=True))

            sound_fx.play(sound_fx.shoot_sound)

        # Update Bullets & Ballistics Collisions
        for bullet in list(self.bullets):
            bullet.update()
            b_rect = bullet.get_rect()

            # Destroy bullets off-screen
            if bullet.y < -30 or bullet.y > HEIGHT + 30:
                if bullet in self.bullets:
                    self.bullets.remove(bullet)
                continue

            # Bullet vs Police Cruiser / SWAT SUV
            bullet_hit = False
            for p_unit in list(self.police_units):
                if b_rect.colliderect(p_unit.get_rect()):
                    self.trigger_explosion(p_unit.x + p_unit.w // 2, p_unit.y + p_unit.h // 2)
                    self.police_units.remove(p_unit)
                    self.distance += 100  # +100 bonus pts for destroying police
                    self.heat_points = max(0, self.heat_points - 80)
                    self.combat_banner_text = "💥 POLICE UNIT DESTROYED! +100 PTS"
                    self.combat_banner_timer = 90
                    sound_fx.play(sound_fx.crash_sound)
                    bullet_hit = True
                    break

            if bullet_hit:
                if bullet in self.bullets:
                    self.bullets.remove(bullet)
                continue

            # Bullet vs Roadblock
            for rb in list(self.roadblocks):
                if b_rect.colliderect(rb.get_rect()):
                    self.trigger_explosion(rb.x + rb.w // 2, rb.y + rb.h // 2)
                    self.roadblocks.remove(rb)
                    self.distance += 75
                    self.combat_banner_text = "💥 ROADBLOCK DESTROYED! +75 PTS"
                    self.combat_banner_timer = 90
                    sound_fx.play(sound_fx.crash_sound)
                    bullet_hit = True
                    break

            if bullet_hit:
                if bullet in self.bullets:
                    self.bullets.remove(bullet)
                continue

            # Bullet vs Police Chopper
            if self.helicopter:
                chopper_rect = pygame.Rect(self.helicopter.x - 30, self.helicopter.y - 20, 60, 40)
                if b_rect.colliderect(chopper_rect):
                    self.trigger_explosion(self.helicopter.x, self.helicopter.y)
                    self.helicopter = None
                    self.wanted_level = max(1, self.wanted_level - 2)
                    self.distance += 500  # +500 pts for shooting down chopper!
                    self.combat_banner_text = "🚁 POLICE CHOPPER SHOT DOWN! +500 PTS"
                    self.combat_banner_timer = 120
                    sound_fx.play(sound_fx.crash_sound)
                    bullet_hit = True

            if bullet_hit:
                if bullet in self.bullets:
                    self.bullets.remove(bullet)
                continue

            # Bullet vs Traffic Obstacles
            for enemy in list(self.enemies):
                if b_rect.colliderect(enemy.get_rect()):
                    self.trigger_explosion(enemy.x + enemy.w // 2, enemy.y + enemy.h // 2)
                    self.enemies.remove(enemy)
                    sound_fx.play(sound_fx.crash_sound)
                    bullet_hit = True
                    break

            if bullet_hit and bullet in self.bullets:
                self.bullets.remove(bullet)

        self.distance += self.player.speed * 0.05
        self.score = int(self.distance) + (self.coins_collected * 50)
        if self.score > self.high_score:
            self.high_score = self.score

        self.road_offset = (self.road_offset + self.player.speed) % 60

        speed_kph = self.player.get_kph()

        # GTA Wanted Level System Mechanics (1 to 5 Stars)
        if speed_kph > self.active_speed_limit + 5:
            self.heat_points += 1
            self.escape_timer = 0
            if self.heat_points % 120 == 0 and self.wanted_level < 5:
                self.wanted_level = min(5, self.wanted_level + 1)
                sound_fx.play(sound_fx.siren_sound)

            if self.heat_points % 150 == 149:
                self.score = max(0, self.score - 25)
                self.camera_flash = 220
                sound_fx.play(sound_fx.radio_sound)
        else:
            if self.wanted_level > 0:
                self.escape_timer += 1
                if self.escape_timer >= 240:
                    self.wanted_level = max(0, self.wanted_level - 1)
                    self.escape_timer = 0
                    if self.wanted_level == 0:
                        self.police_units.clear()
                        self.roadblocks.clear()
                        self.helicopter = None
                        self.escape_banner_timer = 120
                        self.distance += 250
                        sound_fx.play(sound_fx.escape_sound)

        # Dynamic Unit Spawning based on Wanted Level Stars
        if self.wanted_level >= 1 and len(self.police_units) < 1:
            self.police_units.append(PoliceCar(self.player.x, "cruiser"))

        if self.wanted_level >= 2 and len(self.police_units) < 2:
            self.police_units.append(PoliceCar(self.player.x, "cruiser", offset_x=random.choice([-80, 80])))

        if self.wanted_level >= 3 and not any(p.unit_type == "swat" for p in self.police_units):
            self.police_units.append(PoliceCar(self.player.x, "swat"))

        if self.wanted_level >= 4 and random.random() < 0.015 and len(self.roadblocks) < 2:
            lane = random.randint(0, NUM_LANES - 1)
            self.roadblocks.append(Roadblock(lane))

        if self.wanted_level >= 5 and self.helicopter is None:
            self.helicopter = PoliceHelicopter()

        if self.helicopter:
            self.helicopter.update(self.player.x)

        # Update Police Units
        for p_unit in list(self.police_units):
            p_unit.update(self.player.x, self.player.y, self.player.speed)

            if self.player.get_rect().colliderect(p_unit.get_rect()):
                if self.player.has_shield:
                    self.player.has_shield = False
                    self.trigger_explosion(p_unit.x + p_unit.w // 2, p_unit.y + p_unit.h // 2)
                    self.police_units.remove(p_unit)
                    sound_fx.play(sound_fx.crash_sound)
                else:
                    self.trigger_explosion(self.player.x + self.player.w // 2, self.player.y + self.player.h // 2)
                    sound_fx.play(sound_fx.crash_sound)
                    save_game_data(highscore=self.score)
                    self.game_over_reason = f"BUSTED! ({self.wanted_level}-STAR WANTED)"
                    self.state = "GAMEOVER"
                    self.game_over_delay = 20
                    return

        # Update Roadblocks
        for rb in list(self.roadblocks):
            rb.update(self.player.speed)
            if self.player.get_rect().colliderect(rb.get_rect()):
                if self.player.has_shield:
                    self.player.has_shield = False
                    self.trigger_explosion(rb.x + rb.w // 2, rb.y + rb.h // 2)
                    self.roadblocks.remove(rb)
                    sound_fx.play(sound_fx.crash_sound)
                else:
                    self.trigger_explosion(self.player.x + self.player.w // 2, self.player.y + self.player.h // 2)
                    sound_fx.play(sound_fx.crash_sound)
                    save_game_data(highscore=self.score)
                    self.game_over_reason = "BUSTED! SWATTED AT ROADBLOCK"
                    self.state = "GAMEOVER"
                    self.game_over_delay = 20
                    return
            elif rb.y > HEIGHT + 120:
                self.roadblocks.remove(rb)

        if self.camera_flash > 0:
            self.camera_flash = max(0, self.camera_flash - 15)

        if self.escape_banner_timer > 0:
            self.escape_banner_timer -= 1

        if self.combat_banner_timer > 0:
            self.combat_banner_timer -= 1

        # Exhaust Particles
        if random.random() < 0.6:
            p_x = self.player.x + self.player.w // 2 + random.uniform(-6, 6)
            p_y = self.player.y + self.player.h - 4
            p_color = self.player.accent_color if self.player.particle_type == "spark" else (180, 200, 220)
            self.particles.append(Particle(p_x, p_y, self.player.particle_type, p_color))

        for p in self.particles:
            p.update(self.player.speed)
        self.particles = [p for p in self.particles if p.life > 0]

        # Roadside Speed Limit Signs
        self.sign_timer += 1
        if self.sign_timer >= 350:
            self.sign_timer = 0
            new_limit = random.choice(self.speed_limits_pool)
            self.active_speed_limit = new_limit
            self.signs.append(SpeedLimitSign(new_limit))

        for sign in list(self.signs):
            sign.update(self.player.speed)
            if sign.y > HEIGHT + 120:
                self.signs.remove(sign)

        # Enemy Traffic
        self.spawn_timer += 1
        spawn_threshold = max(25, 75 - int(self.score / 150))
        if self.spawn_timer >= spawn_threshold:
            self.spawn_timer = 0
            lane = random.randint(0, NUM_LANES - 1)
            if not any(e.y < 120 for e in self.enemies if e.lane == lane):
                enemy_speed = random.uniform(3.0, 6.0)
                self.enemies.append(EnemyCar(lane, enemy_speed))

        # Enemy Collisions
        player_rect = self.player.get_rect()
        for enemy in list(self.enemies):
            enemy.update(self.player.speed)

            if not enemy.passed and enemy.y > self.player.y + self.player.h:
                enemy.passed = True
                self.distance += 10

            if player_rect.colliderect(enemy.get_rect()):
                if self.player.has_shield:
                    self.player.has_shield = False
                    self.trigger_explosion(enemy.x + enemy.w // 2, enemy.y + enemy.h // 2)
                    self.enemies.remove(enemy)
                    sound_fx.play(sound_fx.crash_sound)
                else:
                    self.trigger_explosion(self.player.x + self.player.w // 2, self.player.y + self.player.h // 2)
                    sound_fx.play(sound_fx.crash_sound)
                    save_game_data(highscore=self.score)
                    self.game_over_reason = "CRASHED INTO TRAFFIC!"
                    self.state = "GAMEOVER"
                    self.game_over_delay = 20
                    return

            if enemy.y > HEIGHT + 100:
                self.enemies.remove(enemy)

        # Collectibles
        self.collectible_timer += 1
        if self.collectible_timer >= 100:
            self.collectible_timer = 0
            if random.random() < 0.7:
                lane = random.randint(0, NUM_LANES - 1)
                item_type = "shield" if random.random() < 0.15 else "coin"
                self.collectibles.append(Collectible(lane, item_type))

        for item in list(self.collectibles):
            item.update(self.player.speed)
            if player_rect.colliderect(item.get_rect()):
                if item.item_type == "coin":
                    self.coins_collected += 1
                    sound_fx.play(sound_fx.coin_sound)
                elif item.item_type == "shield":
                    self.player.has_shield = True
                    self.player.shield_timer = self.player.shield_boost
                    sound_fx.play(sound_fx.shield_sound)
                self.collectibles.remove(item)
            elif item.y > HEIGHT + 50:
                self.collectibles.remove(item)

    def trigger_explosion(self, cx, cy):
        for _ in range(40):
            self.particles.append(Particle(cx, cy, "spark"))

    def draw_road(self):
        screen.fill(COLOR_GRASS)
        
        # 3D Depth for Road Base (Drop Shadow)
        pygame.draw.rect(screen, (10, 15, 20), (ROAD_MARGIN - 20, 0, ROAD_WIDTH + 40, HEIGHT))
        
        pygame.draw.rect(screen, COLOR_ROAD, (ROAD_MARGIN, 0, ROAD_WIDTH, HEIGHT))
        
        # 3D Curb Barriers
        curb_w = 16
        pygame.draw.rect(screen, (80, 85, 95), (ROAD_MARGIN - curb_w, 0, curb_w, HEIGHT))
        pygame.draw.rect(screen, (40, 45, 55), (ROAD_MARGIN, 0, 4, HEIGHT))
        
        pygame.draw.rect(screen, (80, 85, 95), (WIDTH - ROAD_MARGIN, 0, curb_w, HEIGHT))
        pygame.draw.rect(screen, (20, 22, 28), (WIDTH - ROAD_MARGIN + curb_w, 0, 4, HEIGHT))
        
        stripe_len = 60
        start_y = (self.road_offset * 1.5 % (stripe_len * 2)) - (stripe_len * 2)
        for y in range(int(start_y), HEIGHT + stripe_len * 2, stripe_len * 2):
            pygame.draw.rect(screen, (200, 30, 30), (ROAD_MARGIN - curb_w, y, curb_w, stripe_len))
            pygame.draw.rect(screen, (200, 30, 30), (WIDTH - ROAD_MARGIN, y, curb_w, stripe_len))
            pygame.draw.rect(screen, (140, 15, 15), (ROAD_MARGIN, y, 4, stripe_len))
            pygame.draw.rect(screen, (140, 15, 15), (WIDTH - ROAD_MARGIN + curb_w, y, 4, stripe_len))
            
        pygame.draw.line(screen, COLOR_YELLOW_LINE, (ROAD_MARGIN + 12, 0), (ROAD_MARGIN + 12, HEIGHT), 4)
        pygame.draw.line(screen, COLOR_YELLOW_LINE, (WIDTH - ROAD_MARGIN - 12, 0), (WIDTH - ROAD_MARGIN - 12, HEIGHT), 4)

        dash_length = 30
        gap_length = 30
        total_dash = dash_length + gap_length

        for i in range(1, NUM_LANES):
            lane_x = ROAD_MARGIN + i * LANE_WIDTH
            start_y = (self.road_offset % total_dash) - total_dash
            for y in range(int(start_y), HEIGHT + total_dash, total_dash):
                pygame.draw.line(screen, COLOR_LINE, (lane_x, y), (lane_x, y + dash_length), 3)

    def draw_gta_stars(self, surface, x, y):
        star_size = 14
        spacing = 20
        flash_state = (pygame.time.get_ticks() // 200) % 2

        for i in range(5):
            sx = x + i * spacing
            sy = y
            is_active = (i < self.wanted_level)
            color = (255, 215, 0) if is_active else (70, 80, 95)
            if is_active and flash_state == 1:
                color = (255, 255, 255)

            points = []
            for k in range(10):
                r = star_size if k % 2 == 0 else star_size // 2
                angle = k * math.pi / 5 - math.pi / 2
                points.append((sx + r * math.cos(angle), sy + r * math.sin(angle)))
            pygame.draw.polygon(surface, color, points)

    def draw_hud(self):
        hud_surface = pygame.Surface((WIDTH, 65), pygame.SRCALPHA)
        pygame.draw.rect(hud_surface, COLOR_HUD_BG, (0, 0, WIDTH, 65))
        pygame.draw.line(hud_surface, (0, 210, 255, 100), (0, 65), (WIDTH, 65), 2)
        screen.blit(hud_surface, (0, 0))

        score_text = self.font_medium.render(f"SCORE: {self.score}", True, (255, 255, 255))
        screen.blit(score_text, (20, 15))

        coin_text = self.font_small.render(f"COINS: {self.coins_collected}", True, (255, 215, 0))
        screen.blit(coin_text, (180, 20))

        # Unlimited Ammo HUD Indicator Badge
        ammo_txt = self.font_small.render("GUN: ♾️ UNLIMITED [SPACE]", True, (255, 200, 50))
        screen.blit(ammo_txt, (180, 42))

        speed_kph = self.player.get_kph()
        if speed_kph > self.active_speed_limit + 5:
            speed_color = (255, 50, 50) if (pygame.time.get_ticks() // 200) % 2 == 0 else (255, 150, 150)
        elif speed_kph >= self.active_speed_limit - 5:
            speed_color = (255, 200, 0)
        else:
            speed_color = (0, 230, 255)

        speed_text = self.font_medium.render(f"{speed_kph} KM/H", True, speed_color)
        limit_text = self.font_small.render(f"LIMIT: {self.active_speed_limit}", True, (255, 215, 0))

        screen.blit(speed_text, (WIDTH - 170, 8))
        screen.blit(limit_text, (WIDTH - 170, 36))

        # GTA Wanted Stars Gauge (Top Right)
        self.draw_gta_stars(screen, WIDTH - 275, 25)

        limiter_status = "LIMITER: ON" if self.player.limiter_enabled else "LIMITER: OFF [L]"
        limiter_color = (46, 204, 113) if self.player.limiter_enabled else (160, 170, 185)
        limiter_txt = self.font_small.render(limiter_status, True, limiter_color)
        screen.blit(limiter_txt, (WIDTH // 2 - 120, 20))

        if self.player.has_shield:
            shield_ratio = self.player.shield_timer / float(self.player.shield_boost)
            bar_w = 120
            bar_h = 8
            bar_x = WIDTH // 2 - bar_w // 2
            bar_y = 48
            pygame.draw.rect(screen, (40, 50, 60), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
            pygame.draw.rect(screen, (0, 210, 255), (bar_x, bar_y, int(bar_w * shield_ratio), bar_h), border_radius=4)

        # Combat Destroyed Banner
        if self.combat_banner_timer > 0:
            c_surf = pygame.Surface((360, 30), pygame.SRCALPHA)
            pygame.draw.rect(c_surf, (255, 140, 0, 235), (0, 0, 360, 30), border_radius=6)
            c_txt = self.font_small.render(self.combat_banner_text, True, (255, 255, 255))
            c_surf.blit(c_txt, c_txt.get_rect(center=(180, 15)))
            screen.blit(c_surf, (WIDTH // 2 - 180, 75))
        elif self.wanted_level > 0:
            chase_surf = pygame.Surface((340, 32), pygame.SRCALPHA)
            bg_color = (230, 30, 30, 230) if (pygame.time.get_ticks() // 150) % 2 == 0 else (30, 100, 240, 230)
            pygame.draw.rect(chase_surf, bg_color, (0, 0, 340, 32), border_radius=6)
            chase_txt = self.font_small.render(f"🚨 WANTED {self.wanted_level} STARS! BLAST POLICE!", True, (255, 255, 255))
            chase_surf.blit(chase_txt, chase_txt.get_rect(center=(170, 16)))
            screen.blit(chase_surf, (WIDTH // 2 - 170, 75))

        if self.escape_banner_timer > 0:
            esc_surf = pygame.Surface((320, 30), pygame.SRCALPHA)
            pygame.draw.rect(esc_surf, (46, 204, 113, 230), (0, 0, 320, 30), border_radius=6)
            esc_txt = self.font_small.render("🚓 CHASE ESCAPED! +250 BONUS PTS", True, (255, 255, 255))
            esc_surf.blit(esc_txt, esc_txt.get_rect(center=(160, 15)))
            screen.blit(esc_surf, (WIDTH // 2 - 160, 115))

        if self.camera_flash > 0:
            flash_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            flash_surf.fill((255, 255, 255, self.camera_flash))
            screen.blit(flash_surf, (0, 0))

    def draw_stat_bar(self, surface, label, val, max_val, x, y, width=160, height=12, color=(0, 210, 255)):
        lbl_surf = self.font_small.render(label, True, (200, 210, 225))
        surface.blit(lbl_surf, (x, y - 2))
        bar_x = x + 95
        pygame.draw.rect(surface, (40, 48, 60), (bar_x, y, width, height), border_radius=4)
        fill_w = int((val / float(max_val)) * width)
        pygame.draw.rect(surface, color, (bar_x, y, fill_w, height), border_radius=4)

    def draw_menu(self):
        self.draw_road()

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 14, 22, 210))
        screen.blit(overlay, (0, 0))

        title_text = self.font_large.render("TURBO RACER 2D", True, (0, 230, 255))
        subtitle_text = self.font_medium.render("ARMED & WANTED EDITION", True, (255, 204, 0))

        screen.blit(title_text, title_text.get_rect(center=(WIDTH // 2, 70)))
        screen.blit(subtitle_text, subtitle_text.get_rect(center=(WIDTH // 2, 115)))

        car_data = CAR_MODELS[self.selected_car_index]
        card_w, card_h = 560, 290
        card_x, card_y = WIDTH // 2 - card_w // 2, 145

        card_surf = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        pygame.draw.rect(card_surf, (22, 28, 40, 230), (0, 0, card_w, card_h), border_radius=16)
        pygame.draw.rect(card_surf, car_data["body_color"], (0, 0, card_w, card_h), width=2, border_radius=16)
        screen.blit(card_surf, (card_x, card_y))

        arrow_left = self.font_large.render("<", True, (0, 230, 255))
        arrow_right = self.font_large.render(">", True, (0, 230, 255))
        screen.blit(arrow_left, (card_x - 35, card_y + card_h // 2 - 25))
        screen.blit(arrow_right, (card_x + card_w + 15, card_y + card_h // 2 - 25))

        preview_car = PlayerCar(self.selected_car_index)
        preview_car.draw(screen, custom_x=card_x + 120, custom_y=card_y + 140)

        name_txt = self.font_medium.render(f"{self.selected_car_index + 1}/{len(CAR_MODELS)}: {car_data['name']}", True, car_data["body_color"])
        tag_txt = self.font_small.render(car_data["tagline"], True, (180, 190, 210))
        screen.blit(name_txt, (card_x + 220, card_y + 25))
        screen.blit(tag_txt, (card_x + 220, card_y + 60))

        stats = car_data["stats"]
        self.draw_stat_bar(screen, "Speed:", stats["Speed"], 10, card_x + 220, card_y + 105, color=car_data["body_color"])
        self.draw_stat_bar(screen, "Accel:", stats["Accel"], 10, card_x + 220, card_y + 145, color=(255, 204, 0))
        self.draw_stat_bar(screen, "Handling:", stats["Handling"], 10, card_x + 220, card_y + 185, color=(46, 204, 113))

        switch_hint = self.font_small.render("[LEFT / RIGHT ARROW or A / D] Change Car", True, (255, 215, 0))
        screen.blit(switch_hint, switch_hint.get_rect(center=(WIDTH // 2, card_y + card_h - 25)))

        hs_text = self.font_medium.render(f"HIGH SCORE: {self.high_score}", True, (255, 255, 255))
        screen.blit(hs_text, hs_text.get_rect(center=(WIDTH // 2, 460)))

        start_prompt = self.font_medium.render("PRESS ENTER TO DRIVE", True, (46, 204, 113))
        alpha = int(180 + 75 * math.sin(pygame.time.get_ticks() * 0.005))
        prompt_surf = start_prompt.copy()
        prompt_surf.set_alpha(alpha)
        screen.blit(prompt_surf, prompt_surf.get_rect(center=(WIDTH // 2, 510)))

        ctrl_1 = self.font_small.render("Controls: [A / D] Steer | [W / S] Speed | [SPACE / J] Fire Guns (Unlimited)", True, (180, 190, 210))
        ctrl_2 = self.font_small.render("Blast Police Cruisers, SWAT Roadblocks & Choppers!", True, (255, 215, 0))
        screen.blit(ctrl_1, ctrl_1.get_rect(center=(WIDTH // 2, 565)))
        screen.blit(ctrl_2, ctrl_2.get_rect(center=(WIDTH // 2, 595)))

    def draw_pause(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        pause_text = self.font_large.render("PAUSED", True, (255, 255, 255))
        resume_text = self.font_medium.render("Press 'P' or ESC to Resume", True, (0, 210, 255))

        screen.blit(pause_text, pause_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30)))
        screen.blit(resume_text, resume_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30)))

    def draw_game_over(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((20, 5, 8, 230))
        screen.blit(overlay, (0, 0))

        busted_font = pygame.font.SysFont("impact", 64, bold=True)
        go_text = busted_font.render("BUSTED", True, (235, 40, 40))
        reason_text = self.font_small.render(self.game_over_reason, True, (255, 204, 0))

        screen.blit(go_text, go_text.get_rect(center=(WIDTH // 2, 160)))
        screen.blit(reason_text, reason_text.get_rect(center=(WIDTH // 2, 220)))

        score_txt = self.font_medium.render(f"Final Score: {self.score}", True, (255, 255, 255))
        coins_txt = self.font_medium.render(f"Coins Picked: {self.coins_collected}", True, (255, 215, 0))
        high_txt = self.font_medium.render(f"Best Score: {self.high_score}", True, (0, 230, 255))

        screen.blit(score_txt, score_txt.get_rect(center=(WIDTH // 2, 270)))
        screen.blit(coins_txt, coins_txt.get_rect(center=(WIDTH // 2, 310)))
        screen.blit(high_txt, high_txt.get_rect(center=(WIDTH // 2, 350)))

        restart_prompt = self.font_medium.render("PRESS [R] OR [ENTER] TO RESTART", True, (46, 204, 113))
        menu_prompt = self.font_small.render("PRESS [M] FOR MAIN MENU / GARAGE", True, (180, 190, 210))

        screen.blit(restart_prompt, restart_prompt.get_rect(center=(WIDTH // 2, 440)))
        screen.blit(menu_prompt, menu_prompt.get_rect(center=(WIDTH // 2, 490)))

    def draw(self):
        if self.state in ["MENU", "GARAGE"]:
            self.draw_menu()
        else:
            self.draw_road()

            for sign in self.signs:
                sign.draw(screen)

            for item in self.collectibles:
                item.draw(screen)

            for enemy in self.enemies:
                enemy.draw(screen)

            for rb in self.roadblocks:
                rb.draw(screen)

            for p_unit in self.police_units:
                p_unit.draw(screen)

            for bullet in self.bullets:
                bullet.draw(screen)

            for p in self.particles:
                p.draw(screen)

            if self.state != "GAMEOVER":
                self.player.draw(screen)

            if self.wanted_level >= 5 and self.helicopter:
                self.helicopter.draw(screen, self.player.x + self.player.w // 2, self.player.y + self.player.h // 2)

            self.draw_hud()

            if self.state == "PAUSED":
                self.draw_pause()
            elif self.state == "GAMEOVER":
                self.draw_game_over()

        pygame.display.flip()

if __name__ == "__main__":
    game = Game()
    game.run()