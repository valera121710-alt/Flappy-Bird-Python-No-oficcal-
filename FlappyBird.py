import pygame
import random
import sys
import math
import os
from pygame import gfxdraw

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
WIDTH, HEIGHT = 900, 700
FPS = 120
GRAVITY = 0.3
FLAP_STRENGTH = -8
PIPE_SPEED = 5
PIPE_GAP = 220
PIPE_FREQUENCY = 1600

# Colors
BACKGROUND_TOP = (135, 206, 250)
BACKGROUND_BOTTOM = (70, 130, 180)
BIRD_MAIN = (255, 215, 0)
BIRD_WING = (255, 165, 0)
BIRD_BEAK = (255, 140, 0)
PIPE_MAIN = (34, 153, 84)
PIPE_EDGE = (30, 132, 73)
PARTICLE_COLORS = [(255, 255, 255), (255, 255, 200), (200, 230, 255)]

# Create window
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()

# Create assets folder if needed
try:
    os.makedirs("assets", exist_ok=True)
except:
    pass

class AdvancedParticle:
    def __init__(self, x, y, color=None):
        self.x = x
        self.y = y
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 0)
        self.life = random.uniform(30, 60)
        self.max_life = self.life
        self.size = random.uniform(2, 5)
        self.color = color or random.choice(PARTICLE_COLORS)
        self.glow = random.choice([True, False])
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.08
        self.life -= 1
        self.vx *= 0.98  # Air resistance
        
    def draw(self):
        progress = self.life / self.max_life
        alpha = int(255 * progress)
        size = self.size * progress
        
        if self.glow:
            # Glow effect
            for i in range(3, 0, -1):
                glow_size = size + i * 2
                glow_alpha = int(alpha * 0.3 / i)
                glow_color = (*self.color[:3], glow_alpha)
                surf = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
                gfxdraw.filled_circle(surf, int(glow_size), int(glow_size), int(glow_size), glow_color)
                screen.blit(surf, (self.x - glow_size, self.y - glow_size))
        
        # Main particle
        color_with_alpha = (*self.color[:3], alpha)
        surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        gfxdraw.filled_circle(surf, int(size), int(size), int(size), color_with_alpha)
        screen.blit(surf, (self.x - size, self.y - size))

class PremiumBird:
    def __init__(self):
        self.x = 250
        self.y = HEIGHT // 2
        self.velocity = 0
        self.width = 45
        self.height = 35
        self.angle = 0
        self.particles = []
        self.wing_angle = 0
        self.trail = []
        self.last_flap = 0
        
    def flap(self):
        self.velocity = FLAP_STRENGTH
        self.last_flap = pygame.time.get_ticks()
        
        # Visual effects for flapping
        for _ in range(8):
            self.particles.append(AdvancedParticle(
                self.x - 10, 
                self.y + self.height//2,
                (255, 255, 200)
            ))
        
    def update(self):
        # Wing animation
        flap_time = pygame.time.get_ticks() - self.last_flap
        if flap_time < 150:
            self.wing_angle = math.sin(flap_time * 0.05) * 25
        else:
            self.wing_angle = math.sin(pygame.time.get_ticks() * 0.01) * 5
        
        # Flight physics
        self.angle = max(-35, min(35, self.velocity * 2.5))
        self.velocity += GRAVITY
        self.y += self.velocity
        
        # Add point to trail
        self.trail.append((self.x + self.width//2, self.y + self.height//2))
        if len(self.trail) > 8:
            self.trail.pop(0)
        
        # Update particles
        for particle in self.particles[:]:
            particle.update()
            if particle.life <= 0:
                self.particles.remove(particle)
        
        # Boundaries
        if self.y < 0:
            self.y = 0
            self.velocity = 0
        if self.y > HEIGHT - self.height - 50:
            self.y = HEIGHT - self.height - 50
            self.velocity = 0
            
    def draw(self):
        # Trail
        for i, (trail_x, trail_y) in enumerate(self.trail):
            alpha = int(100 * (i / len(self.trail)))
            size = 3 * (i / len(self.trail))
            surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            gfxdraw.filled_circle(surf, int(size), int(size), int(size), (255, 255, 255, alpha))
            screen.blit(surf, (trail_x - size, trail_y - size))
        
        # Particles
        for particle in self.particles:
            particle.draw()
        
        # Create surface for bird
        bird_surface = pygame.Surface((self.width + 20, self.height + 20), pygame.SRCALPHA)
        
        # Bird body (smooth ellipse)
        gfxdraw.aaellipse(bird_surface, self.width//2 + 10, self.height//2 + 10, 
                         self.width//2, self.height//2, BIRD_MAIN)
        gfxdraw.filled_ellipse(bird_surface, self.width//2 + 10, self.height//2 + 10, 
                              self.width//2, self.height//2, BIRD_MAIN)
        
        # Wing
        wing_points = [
            (15, self.height//2),
            (25, self.height//2 - 5 + self.wing_angle),
            (35, self.height//2),
            (25, self.height//2 + 10 + self.wing_angle)
        ]
        pygame.draw.polygon(bird_surface, BIRD_WING, wing_points)
        
        # Eye with highlight
        gfxdraw.filled_circle(bird_surface, 32, 15, 6, (0, 0, 0))
        gfxdraw.filled_circle(bird_surface, 34, 13, 2, (255, 255, 255))
        
        # Beak
        beak_points = [(self.width, 17), (self.width + 12, 20), (self.width, 25)]
        pygame.draw.polygon(bird_surface, BIRD_BEAK, beak_points)
        
        # Rotation
        rotated_bird = pygame.transform.rotate(bird_surface, self.angle)
        rect = rotated_bird.get_rect(center=(self.x + self.width//2, self.y + self.height//2))
        screen.blit(rotated_bird, rect)
        
    def get_mask(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class PremiumPipe:
    def __init__(self):
        self.x = WIDTH
        self.height = random.randint(180, 450)
        self.width = 90
        self.top_pipe = pygame.Rect(self.x, 0, self.width, self.height)
        self.bottom_pipe = pygame.Rect(self.x, self.height + PIPE_GAP, self.width, 
                                     HEIGHT - self.height - PIPE_GAP)
        self.passed = False
        self.glow_timer = 0
        self.pulse = 0
        
    def update(self):
        self.x -= PIPE_SPEED
        self.top_pipe.x = self.x
        self.bottom_pipe.x = self.x
        self.pulse = math.sin(pygame.time.get_ticks() * 0.01) * 2
        
        if self.glow_timer > 0:
            self.glow_timer -= 1
        
    def draw(self):
        current_width = self.width + self.pulse
        
        # Pipe shadows
        shadow_offset = 3
        pygame.draw.rect(screen, (0, 0, 0, 50), 
                        (self.x + shadow_offset, 0, current_width, self.height))
        pygame.draw.rect(screen, (0, 0, 0, 50),
                        (self.x + shadow_offset, self.height + PIPE_GAP, current_width, 
                         HEIGHT - self.height - PIPE_GAP))
        
        # Main pipes
        pygame.draw.rect(screen, PIPE_MAIN, (self.x, 0, current_width, self.height), 
                        border_radius=10)
        pygame.draw.rect(screen, PIPE_MAIN, 
                        (self.x, self.height + PIPE_GAP, current_width, 
                         HEIGHT - self.height - PIPE_GAP), border_radius=10)
        
        # Pipe edges
        pygame.draw.rect(screen, PIPE_EDGE, 
                        (self.x - 5, self.height - 30, current_width + 10, 35), 
                        border_radius=8)
        pygame.draw.rect(screen, PIPE_EDGE,
                        (self.x - 5, self.height + PIPE_GAP, current_width + 10, 35), 
                        border_radius=8)
        
        # Glow effect when passing
        if self.glow_timer > 0:
            glow_intensity = self.glow_timer / 30
            glow_surf = pygame.Surface((current_width + 40, HEIGHT), pygame.SRCALPHA)
            glow_color = (255, 255, 200, int(80 * glow_intensity))
            pygame.draw.rect(glow_surf, glow_color, 
                           (0, 0, current_width + 40, self.height), border_radius=15)
            pygame.draw.rect(glow_surf, glow_color,
                           (0, self.height + PIPE_GAP, current_width + 40, 
                            HEIGHT - self.height - PIPE_GAP), border_radius=15)
            screen.blit(glow_surf, (self.x - 20, 0))
        
    def collide(self, bird):
        bird_mask = bird.get_mask()
        return bird_mask.colliderect(self.top_pipe) or bird_mask.colliderect(self.bottom_pipe)
    
    def trigger_glow(self):
        self.glow_timer = 30

class ParallaxBackground:
    def __init__(self):
        self.layers = []
        self.create_layers()
        
    def create_layers(self):
        # Background layers (mountains, trees, etc.)
        for i in range(3):
            layer = {
                'speed': 0.2 + i * 0.3,
                'elements': [],
                'color': (100 - i*20, 150 - i*20, 200 - i*20)
            }
            for j in range(5):
                element = {
                    'x': random.randint(0, WIDTH),
                    'y': HEIGHT - 150 - i * 50,
                    'width': random.randint(100, 300),
                    'height': random.randint(50, 150)
                }
                layer['elements'].append(element)
            self.layers.append(layer)
            
    def update(self):
        for layer in self.layers:
            for element in layer['elements']:
                element['x'] -= layer['speed']
                if element['x'] < -element['width']:
                    element['x'] = WIDTH
                    
    def draw(self):
        # Gradient sky
        for y in range(HEIGHT):
            t = y / HEIGHT
            r = int(BACKGROUND_TOP[0] * (1-t) + BACKGROUND_BOTTOM[0] * t)
            g = int(BACKGROUND_TOP[1] * (1-t) + BACKGROUND_BOTTOM[1] * t)
            b = int(BACKGROUND_TOP[2] * (1-t) + BACKGROUND_BOTTOM[2] * t)
            pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))
        
        # Background layers
        for layer in self.layers:
            for element in layer['elements']:
                points = [
                    (element['x'], element['y']),
                    (element['x'] + element['width'], element['y']),
                    (element['x'] + element['width'] * 0.8, element['y'] - element['height']),
                    (element['x'] + element['width'] * 0.2, element['y'] - element['height'])
                ]
                pygame.draw.polygon(screen, layer['color'], points)

class AnimatedCloud:
    def __init__(self):
        self.reset()
        self.pulse = random.uniform(0, math.pi * 2)
        
    def reset(self):
        self.x = WIDTH + random.randint(0, 300)
        self.y = random.randint(50, 250)
        self.speed = random.uniform(0.3, 1.2)
        self.scale = random.uniform(0.7, 1.8)
        self.detail = random.randint(3, 5)
        
    def update(self):
        self.x -= self.speed
        self.pulse += 0.02
        if self.x < -200:
            self.reset()
            
    def draw(self):
        # Animated pulsing cloud
        pulse_offset = math.sin(self.pulse) * 2
        
        cloud_surf = pygame.Surface((150, 80), pygame.SRCALPHA)
        
        # Draw multiple overlapping circles for cloud
        circles = [
            (30, 40, 25), (60, 30, 20), (90, 40, 22),
            (50, 50, 18), (80, 50, 16)
        ]
        
        for cx, cy, cr in circles[:self.detail]:
            gfxdraw.aaellipse(cloud_surf, int(cx), int(cy + pulse_offset), 
                             int(cr), int(cr * 0.6), (255, 255, 255, 200))
            gfxdraw.filled_ellipse(cloud_surf, int(cx), int(cy + pulse_offset), 
                                  int(cr), int(cr * 0.6), (255, 255, 255, 200))
        
        scaled_cloud = pygame.transform.smoothscale(
            cloud_surf, 
            (int(150 * self.scale), int(80 * self.scale))
        )
        screen.blit(scaled_cloud, (self.x, self.y))

class VisualEffects:
    def __init__(self):
        self.stars = []
        self.create_stars()
        
    def create_stars(self):
        for _ in range(30):
            self.stars.append({
                'x': random.randint(0, WIDTH),
                'y': random.randint(0, HEIGHT//2),
                'size': random.uniform(0.5, 2),
                'brightness': random.uniform(0.3, 1.0),
                'twinkle_speed': random.uniform(0.01, 0.05)
            })
            
    def draw_stars(self):
        current_time = pygame.time.get_ticks()
        for star in self.stars:
            twinkle = (math.sin(current_time * star['twinkle_speed']) + 1) / 2
            brightness = star['brightness'] * (0.7 + 0.3 * twinkle)
            color = (255, 255, 255, int(255 * brightness))
            
            surf = pygame.Surface((star['size'] * 4, star['size'] * 4), pygame.SRCALPHA)
            gfxdraw.filled_circle(surf, int(star['size'] * 2), int(star['size'] * 2), 
                                int(star['size'] * 2), color)
            screen.blit(surf, (star['x'] - star['size'] * 2, star['y'] - star['size'] * 2))

def draw_modern_floor():
    # Main floor
    pygame.draw.rect(screen, (210, 180, 140), (0, HEIGHT - 60, WIDTH, 60))
    
    # Grass texture
    grass_height = 15
    for x in range(0, WIDTH, 3):
        blade_height = random.randint(5, grass_height)
        blade_width = random.randint(1, 2)
        color_variation = random.randint(-10, 10)
        color = (80 + color_variation, 200 + color_variation, 100 + color_variation)
        pygame.draw.line(screen, color, (x, HEIGHT - 60), (x, HEIGHT - 60 - blade_height), blade_width)
    
    # Floor details
    for _ in range(20):
        x = random.randint(0, WIDTH)
        size = random.randint(1, 3)
        pygame.draw.circle(screen, (200, 170, 130), (x, HEIGHT - 30), size)

def draw_ui(score, high_score):
    # Score background
    score_bg = pygame.Surface((200, 80), pygame.SRCALPHA)
    pygame.draw.rect(score_bg, (0, 0, 0, 100), (0, 0, 200, 80), border_radius=15)
    screen.blit(score_bg, (WIDTH//2 - 100, 20))
    
    # Score
    font = pygame.font.Font(None, 48)
    score_text = font.render(f"{score}", True, (255, 255, 255))
    screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 35))
    
    # High score
    small_font = pygame.font.Font(None, 24)
    high_score_text = small_font.render(f"Best: {high_score}", True, (200, 200, 200))
    screen.blit(high_score_text, (WIDTH//2 - high_score_text.get_width()//2, 80))

def draw_game_over(score, high_score):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))
    
    font_large = pygame.font.Font(None, 72)
    font_medium = pygame.font.Font(None, 36)
    font_small = pygame.font.Font(None, 28)
    
    game_over = font_large.render("Game Over", True, (255, 255, 255))
    score_text = font_medium.render(f"Score: {score}", True, (255, 255, 255))
    high_score_text = font_medium.render(f"Best: {high_score}", True, (255, 215, 0))
    restart = font_small.render("Press SPACE to Play Again", True, (200, 200, 200))
    quit_text = font_small.render("Press ESC to Quit", True, (200, 200, 200))
    
    screen.blit(game_over, (WIDTH//2 - game_over.get_width()//2, HEIGHT//2 - 120))
    screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2 - 30))
    screen.blit(high_score_text, (WIDTH//2 - high_score_text.get_width()//2, HEIGHT//2 + 10))
    screen.blit(restart, (WIDTH//2 - restart.get_width()//2, HEIGHT//2 + 80))
    screen.blit(quit_text, (WIDTH//2 - quit_text.get_width()//2, HEIGHT//2 + 120))

def draw_start_screen():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 100))
    screen.blit(overlay, (0, 0))
    
    font_large = pygame.font.Font(None, 82)
    font_medium = pygame.font.Font(None, 36)
    font_small = pygame.font.Font(None, 28)
    
    title = font_large.render("FLAPPY BIRD", True, (255, 215, 0))
    subtitle = font_medium.render("Premium Edition", True, (255, 255, 255))
    start = font_small.render("Press SPACE to Start", True, (200, 200, 200))
    instructions = font_small.render("Press SPACE to Flap", True, (200, 200, 200))
    
    screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 100))
    screen.blit(subtitle, (WIDTH//2 - subtitle.get_width()//2, HEIGHT//2 - 20))
    screen.blit(start, (WIDTH//2 - start.get_width()//2, HEIGHT//2 + 60))
    screen.blit(instructions, (WIDTH//2 - instructions.get_width()//2, HEIGHT//2 + 100))

def main():
    bird = PremiumBird()
    pipes = []
    background = ParallaxBackground()
    clouds = [AnimatedCloud() for _ in range(8)]
    effects = VisualEffects()
    
    score = 0
    high_score = 0
    last_pipe = pygame.time.get_ticks()
    game_active = False
    game_started = False
    game_over = False
    
    running = True
    while running:
        current_time = pygame.time.get_ticks()
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if not game_started:
                        game_started = True
                        game_active = True
                        bird = PremiumBird()  # Reset bird
                        pipes = []
                        score = 0
                    elif game_over:
                        # Restart game
                        game_over = False
                        game_active = True
                        bird = PremiumBird()
                        pipes = []
                        score = 0
                    else:
                        bird.flap()
                elif event.key == pygame.K_ESCAPE and game_over:
                    running = False
        
        # Draw background elements (always visible)
        background.draw()
        effects.draw_stars()
        
        for cloud in clouds:
            cloud.update()
            cloud.draw()
        
        draw_modern_floor()
        
        if game_started:
            if game_active:
                # Update game elements
                bird.update()
                background.update()
                
                # Generate pipes
                if current_time - last_pipe > PIPE_FREQUENCY:
                    pipes.append(PremiumPipe())
                    last_pipe = current_time
                
                # Update pipes
                pipes_to_remove = []
                for pipe in pipes:
                    pipe.update()
                    
                    if pipe.collide(bird):
                        game_active = False
                        game_over = True
                        high_score = max(high_score, score)
                    
                    if not pipe.passed and pipe.x < bird.x:
                        pipe.passed = True
                        pipe.trigger_glow()
                        score += 1
                    
                    if pipe.x < -150:
                        pipes_to_remove.append(pipe)
                
                for pipe in pipes_to_remove:
                    pipes.remove(pipe)
                
                # Check if bird hit the ground
                if bird.y >= HEIGHT - bird.height - 60:
                    game_active = False
                    game_over = True
                    high_score = max(high_score, score)
                
                # Draw game elements
                for pipe in pipes:
                    pipe.draw()
                
                bird.draw()
                draw_ui(score, high_score)
                
            elif game_over:
                # Game over screen
                bird.draw()  # Show the dead bird
                for pipe in pipes:
                    pipe.draw()
                draw_game_over(score, high_score)
                
        else:
            # Start screen
            # Animate bird on start screen
            bird.y = HEIGHT // 2 + math.sin(pygame.time.get_ticks() * 0.005) * 20
            bird.angle = math.sin(pygame.time.get_ticks() * 0.01) * 10
            bird.draw()
            draw_start_screen()
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
