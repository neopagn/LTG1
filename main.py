import pygame
import random
import time
import os

# Initialize pygame
pygame.init()
pygame.mixer.init()

# Screen setup
WIDTH = 800
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Zombie Whack Game")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
YELLOW = (255, 255, 0)
DARK_GREEN = (0, 150, 0)

# Fonts
font_large = pygame.font.Font(None, 72)
font_medium = pygame.font.Font(None, 48)
font_small = pygame.font.Font(None, 36)

# Clock
clock = pygame.time.Clock()

# Sound effects (placeholders - replace with actual sound files)
sounds = {}
try:
    # These are placeholder sound files - replace with actual .wav or .mp3 files
    sounds['hit'] = pygame.mixer.Sound('hit.mp3')  # Sound when hitting zombie
    sounds['miss'] = pygame.mixer.Sound('miss.mp3')  # Sound when missing
    sounds['appear'] = pygame.mixer.Sound('apear.mp3')  # Sound when zombie appears
    sounds['game_over'] = pygame.mixer.Sound('game_over.mp3')  # Game over sound

    # Background music (optional)
    # pygame.mixer.music.load('background.mp3')
    # pygame.mixer.music.set_volume(0.3)
    # pygame.mixer.music.play(-1)  # Loop indefinitely
    
except pygame.error:
    # If sound files don't exist, create dummy sounds or skip
    print("Sound files not found. Game will run without audio.")
    for key in ['hit', 'miss', 'appear', 'game_over']:
        sounds[key] = None

def play_sound(sound_name):
    """Play sound effect if available"""
    if sounds.get(sound_name):
        sounds[sound_name].play()

class Zombie:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 80
        self.height = 80
        self.visible = False
        self.appear_time = 0
        self.duration = 2000  # 2 seconds
        self.hit = False
        self.hit_time = 0  # Time when zombie was hit
        self.hit_effect_duration = 300  # Show hit effect for 300ms
        self.animation_frame = 0
        self.animation_speed = 0.2
        self.has_played_appear_sound = False
        
        # Image placeholder - replace with actual zombie image
        self.image = None
        try:
            # Placeholder for zombie image - replace 'zombie.png' with actual file
            self.image = pygame.image.load('Zomb.png')
            self.image = pygame.transform.scale(self.image, (self.width, self.height))
        except pygame.error:
            # If image doesn't exist, we'll draw a simple zombie
            self.image = None
        
    def update(self, current_time):
        if self.visible and not self.hit:
            # Check if zombie should disappear
            if current_time - self.appear_time > self.duration:
                self.visible = False
            
            # Update animation
            self.animation_frame += self.animation_speed
            if self.animation_frame > 4:
                self.animation_frame = 0
        elif self.hit:
            # Handle hit effect - zombie disappears after hit effect duration
            if current_time - self.hit_time > self.hit_effect_duration:
                self.visible = False
    
    def show(self, current_time):
        if not self.visible:
            self.visible = True
            self.appear_time = current_time
            self.hit = False
            self.hit_time = 0
            self.animation_frame = 0
            self.has_played_appear_sound = False
            
            # Play appear sound
            play_sound('appear')
    
    def is_clicked(self, mouse_pos):
        mouse_x, mouse_y = mouse_pos
        return (self.x < mouse_x < self.x + self.width and 
                self.y < mouse_y < self.y + self.height and 
                self.visible and not self.hit)
    
    def get_hit(self):
        if self.visible and not self.hit:
            self.hit = True
            self.hit_time = pygame.time.get_ticks()
            play_sound('hit')
            return True
        return False
    
    def draw(self, screen):
        if self.visible:
            # Draw hole
            pygame.draw.ellipse(screen, BLACK, (self.x, self.y + 60, self.width, 40))
            pygame.draw.ellipse(screen, BROWN, (self.x + 5, self.y + 65, self.width - 10, 30))
            
            if not self.hit:
                # Animation offset for living zombie
                head_y = self.y + int(self.animation_frame * 2)
                
                if self.image:
                    # Draw zombie image if available
                    screen.blit(self.image, (self.x, head_y))
                else:
                    # Draw simple zombie placeholder
                    # Zombie head
                    pygame.draw.circle(screen, DARK_GREEN, (self.x + 40, head_y + 40), 35)
                    
                    # Eyes
                    pygame.draw.circle(screen, RED, (self.x + 30, head_y + 30), 5)
                    pygame.draw.circle(screen, RED, (self.x + 50, head_y + 30), 5)
                    pygame.draw.circle(screen, BLACK, (self.x + 30, head_y + 30), 2)
                    pygame.draw.circle(screen, BLACK, (self.x + 50, head_y + 30), 2)
                    
                    # Mouth
                    pygame.draw.arc(screen, BLACK, (self.x + 25, head_y + 40, 30, 20), 0, 3.14, 3)
                    
                    # Teeth
                    for i in range(3):
                        pygame.draw.polygon(screen, WHITE, [
                            (self.x + 30 + i*8, head_y + 45),
                            (self.x + 32 + i*8, head_y + 52),
                            (self.x + 34 + i*8, head_y + 45)
                        ])
            else:
                # Show hit effect - draw explosion or "X" mark
                current_time = pygame.time.get_ticks()
                effect_progress = (current_time - self.hit_time) / self.hit_effect_duration
                
                if effect_progress < 1.0:
                    # Draw "HIT!" text
                    hit_font = pygame.font.Font(None, 24)
                    hit_text = hit_font.render("HIT!", True, YELLOW)
                    text_rect = hit_text.get_rect(center=(self.x + self.width//2, self.y + self.height//2))
                    screen.blit(hit_text, text_rect)
                    
                    # Draw score popup
                    score_text = hit_font.render("+10", True, GREEN)
                    score_y = self.y + self.height//2 - int(effect_progress * 30)  # Move up over time
                    score_rect = score_text.get_rect(center=(self.x + self.width//2, score_y))
                    screen.blit(score_text, score_rect)

class Game:
    def __init__(self):
        self.score = 0
        self.misses = 0
        self.max_misses = 5
        self.game_over = False
        self.start_time = pygame.time.get_ticks()
        self.last_spawn = 0
        self.spawn_delay = 1000  # 1 second
        self.game_started = False
        
        # Background image placeholder
        self.background = None
        try:
            # Placeholder for background image - replace 'background.png' with actual file
            self.background = pygame.image.load('Background.png')
            self.background = pygame.transform.scale(self.background, (WIDTH, HEIGHT))
        except pygame.error:
            # If background doesn't exist, we'll use a solid color
            self.background = None
        
        # Create zombie positions (3x3 grid)
        self.zombies = []
        positions = [
            (100, 150), (250, 150), (400, 150),
            (550, 150), (100, 300), (250, 300),
            (400, 300), (550, 300), (650, 300)
        ]
        
        for pos in positions:
            self.zombies.append(Zombie(pos[0], pos[1]))
    
    def spawn_zombie(self, current_time):
        if current_time - self.last_spawn > self.spawn_delay:
            # Choose random zombie that's not visible
            available_zombies = [z for z in self.zombies if not z.visible]
            if available_zombies:
                zombie = random.choice(available_zombies)
                zombie.show(current_time)
                self.last_spawn = current_time
                
                # Increase difficulty over time
                if self.spawn_delay > 300:
                    self.spawn_delay = max(300, self.spawn_delay - 10)
    
    def handle_click(self, mouse_pos):
        hit_any = False
        for zombie in self.zombies:
            if zombie.is_clicked(mouse_pos):
                if zombie.get_hit():
                    self.score += 10
                    hit_any = True
                    break
        
        if not hit_any:
            # If no zombie was hit, count as miss
            self.misses += 1
            play_sound('miss')
    
    def count_missed_zombies(self, current_time):
        missed_count = 0
        for zombie in self.zombies:
            if zombie.visible and not zombie.hit:
                if current_time - zombie.appear_time > zombie.duration:
                    missed_count += 1
                    zombie.visible = False
        
        self.misses += missed_count
        if missed_count > 0:
            play_sound('miss')
        
        if self.misses >= self.max_misses:
            self.game_over = True
            play_sound('game_over')
    
    def update(self, current_time):
        if not self.game_over and self.game_started:
            self.spawn_zombie(current_time)
            self.count_missed_zombies(current_time)
            
            for zombie in self.zombies:
                zombie.update(current_time)
    
    def draw_start_screen(self, screen):
        if self.background:
            screen.blit(self.background, (0, 0))
        else:
            screen.fill(DARK_GREEN)
        
        # Title
        title = font_large.render("ZOMBIE WHACK", True, RED)
        title_rect = title.get_rect(center=(WIDTH//2, HEIGHT//2 - 100))
        screen.blit(title, title_rect)
        
        # Instructions
        instructions = [
            "Click on zombie heads when they appear!",
            "Score: +10 points per zombie",
            "Don't miss more than 5 zombies!",
            "",
            "Click anywhere to start!"
        ]
        
        y_offset = HEIGHT//2 - 20
        for instruction in instructions:
            text = font_small.render(instruction, True, WHITE)
            text_rect = text.get_rect(center=(WIDTH//2, y_offset))
            screen.blit(text, text_rect)
            y_offset += 40
    
    def draw_game_screen(self, screen):
        # Background
        if self.background:
            screen.blit(self.background, (0, 0))
        else:
            screen.fill(WHITE)
        
        # Title
        title = font_large.render("ZOMBIE WHACK", True, RED)
        title_rect = title.get_rect(center=(WIDTH//2, 50))
        screen.blit(title, title_rect)
        
        # Score
        score_text = font_medium.render(f"Score: {self.score}", True, BLACK)
        screen.blit(score_text, (50, 100))
        
        # Misses
        miss_text = font_medium.render(f"Misses: {self.misses}/{self.max_misses}", True, RED)
        screen.blit(miss_text, (WIDTH - 250, 100))
        
        # Draw zombies
        for zombie in self.zombies:
            zombie.draw(screen)
        
        # Instructions - improved visibility
        if not any(z.visible for z in self.zombies) and not self.game_over:
            guide_text = font_small.render("Get ready! Zombies are coming...", True, GRAY)
            guide_rect = guide_text.get_rect(center=(WIDTH//2, HEIGHT - 50))
            screen.blit(guide_text, guide_rect)
        elif any(z.visible for z in self.zombies):
            # Show active instruction when zombies are visible
            active_text = font_small.render("Click the zombies quickly!", True, RED)
            active_rect = active_text.get_rect(center=(WIDTH//2, HEIGHT - 50))
            screen.blit(active_text, active_rect)
    
    def draw_game_over_screen(self, screen):
        # Semi-transparent overlay
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        # Game over text
        game_over_text = font_large.render("GAME OVER!", True, RED)
        game_over_rect = game_over_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 80))
        screen.blit(game_over_text, game_over_rect)
        
        # Final score
        final_score = font_medium.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = final_score.get_rect(center=(WIDTH//2, HEIGHT//2 - 20))
        screen.blit(final_score, score_rect)
        
        # Performance message
        if self.score >= 100:
            message = "Excellent! Zombie Hunter!"
        elif self.score >= 50:
            message = "Good job! Keep practicing!"
        else:
            message = "Better luck next time!"
        
        perf_text = font_small.render(message, True, YELLOW)
        perf_rect = perf_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 20))
        screen.blit(perf_text, perf_rect)
        
        # Restart instructions
        restart_text = font_small.render("Press R to restart or ESC to quit", True, WHITE)
        restart_rect = restart_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 80))
        screen.blit(restart_text, restart_rect)
    
    def draw(self, screen):
        if not self.game_started:
            self.draw_start_screen(screen)
        elif self.game_over:
            self.draw_game_screen(screen)  # Draw game screen first
            self.draw_game_over_screen(screen)  # Then overlay game over screen
        else:
            self.draw_game_screen(screen)

def main():
    game = Game()
    running = True
    
    print("=== ZOMBIE WHACK GAME ===")
    print("Sound files needed (place in same folder as script):")
    print("- hit.wav (zombie hit sound)")
    print("- miss.wav (miss sound)")
    print("- appear.wav (zombie appear sound)")
    print("- game_over.wav (game over sound)")
    print("\nImage files needed (optional):")
    print("- zombie.png (zombie sprite)")
    print("- background.png (background image)")
    print("\nGame will work without these files using placeholders!")
    print("=============================\n")
    
    while running:
        current_time = pygame.time.get_ticks()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    if not game.game_started:
                        game.game_started = True
                        game.start_time = current_time
                    elif not game.game_over:
                        game.handle_click(event.pos)
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and game.game_over:
                    # Restart game
                    game = Game()
                    game.game_started = True
                    game.start_time = current_time
                elif event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE and not game.game_started:
                    # Alternative start key
                    game.game_started = True
                    game.start_time = current_time
        
        game.update(current_time)
        game.draw(screen)
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()

if __name__ == "__main__":
    main()