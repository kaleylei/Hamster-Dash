import os
import sys
import math
import random
import pygame

# Screen size & name
WIDTH  = 1100
HEIGHT = 600
FPS       = 60
GROUND_Y  = HEIGHT - 90 # Where hamster stands

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Hamster Dash')

# Colors
WHITE      = (255, 255, 255)
PINK       = (255, 182, 193)
DARK_PINK  = (200,  80, 110)
SKY_BLUE   = (200, 230, 255)
GOLD       = (255, 215,   0)
GREY       = (180, 180, 180)
DARK_GREY  = ( 60,  60,  60)
LIGHT_BLUE = (120, 180, 255)
DIRT       = (160, 110,  60)
BOOST_GOLD = (255, 140,   0)

# Fonts and sizes
font_large  = pygame.font.SysFont('Arial', 60, bold=True)
font_medium = pygame.font.SysFont('Arial', 34, bold=True)
font_small  = pygame.font.SysFont('Arial', 22)
font_tiny   = pygame.font.SysFont('Arial', 18)

# Find images from folder
_BASE = os.path.dirname(os.path.abspath(__file__))

# Text file that holds the high score
SCORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'highscore.txt')

# Load images 
def load_image(relative_path, size=None, alpha=True):
    full_path = os.path.join(_BASE, relative_path) # Checks if file is in folder
    if os.path.exists(full_path):
        if alpha:
            loaded_image = pygame.image.load(full_path).convert_alpha() # Transparency
        else:
            loaded_image = pygame.image.load(full_path).convert()
    else:
        # Fallback placeholder if image doesn't exist
        loaded_image = pygame.Surface((60, 60), pygame.SRCALPHA)
        loaded_image.fill((PINK[0], PINK[1], PINK[2], 180))

    # Resizes the image 
    if size != None:
        loaded_image = pygame.transform.scale(loaded_image, size)
    return loaded_image

# Read high score from text file
def load_high_score():
    try:
        with open(SCORE_FILE, 'r') as file_reader:
            return int(file_reader.read())
    except:
        return 0  # Return 0 if the file doesn't exist yet

# Write new high score to text file
def save_high_score(score):
    try:
        with open(SCORE_FILE, 'w') as file_writer:
            file_writer.write(str(score))
    except:
        pass

# Characters and Obstacles Textures
IMAGE_RUN   = [load_image('HamsterRun1.png', (80, 80)), load_image('HamsterRun2.png', (80, 80))]
IMAGE_JUMP  = load_image('HamsterJump.png',  (80, 80))
IMAGE_CAT   = load_image('cat.png',          (70, 80))
IMAGE_CARROT  = load_image('Carrot.png',       (30, 50))   
IMAGE_BIRD  = [load_image('Bird/Bird1.png',  (97, 68)), load_image('Bird/Bird2.png',  (97, 68))]
IMAGE_CLOUD = load_image('Other/cloud.png',  (90, 60))
IMAGE_ROAD  = load_image('Other/road.png',   (2404, 30), alpha=False)
IMAGE_GAMEOVER = load_image('Other/GameOver.png', (386, 40))


# Background clouds 
class Cloud:
    def __init__(self, offscreen=True):
        if offscreen:
            self.x = random.randint(WIDTH, WIDTH + 600)
        else:
            self.x = random.randint(0, WIDTH)
        self.y = random.randint(30, 180)
        self.speed = random.uniform(1.5, 3.0)

    def update(self):
        # Move cloud left
        self.x -= self.speed
        # Reset cloud to the right side if it goes offscreen
        if self.x + IMAGE_CLOUD.get_width() < 0:
            self.x = WIDTH + random.randint(0, 300)
            self.y = random.randint(30, 180)
            self.speed = random.uniform(1.5, 3.0)

    def show(self):
        screen.blit(IMAGE_CLOUD, (int(self.x), self.y))


# Character movement
class Hamster:
    def __init__(self):
        self.x = 120
        self.y = float(GROUND_Y)    
        self.velocity_y = 0.0
        self.jumping = False
        self.run_index = 0
        self.animation_tick = 0
        self.boost_active = False   
        self.boost_timer = 0       
        self.texture = IMAGE_RUN[0]

    # Get outer borders of the image
    def get_rectangle(self):
        rectangle = self.texture.get_rect()
        rectangle.x = self.x
        rectangle.bottom = int(self.y)
        return rectangle

    # Makes invisible box around character for collision detection
    def get_hitbox(self):
        rectangle = self.get_rectangle()
        return rectangle.inflate(-16, -12) # Size of box

    def update(self, keys):
        # Check for jump keys
        if keys[pygame.K_SPACE] or keys[pygame.K_UP]:
            if not self.jumping:
                self.velocity_y = -17.0
                self.jumping = True

        # Gravity
        self.velocity_y += 0.85
        self.y += self.velocity_y

        # Keep hamster on the floor ground
        if self.y >= GROUND_Y:
            self.y = float(GROUND_Y)
            self.velocity_y = 0.0
            self.jumping = False

        # Animations based on current status
        if self.jumping:
            self.texture = IMAGE_JUMP
        else:
            # Switch between running frames
            self.animation_tick += 2 if self.boost_active else 1 # Counts the frames
            if self.animation_tick >= 8: # Stops at 8
                self.animation_tick = 0 # Resets to 0
                if self.run_index == 0: 
                    self.run_index = 1
                else:
                    self.run_index = 0
            self.texture = IMAGE_RUN[self.run_index]

        # Carrot speed boost countdown timer
        if self.boost_active:
            self.boost_timer -= 1
            if self.boost_timer <= 0:
                self.boost_active = False   

    # Turn on speed boost protection
    def activate_boost(self):
        self.boost_active = True
        self.boost_timer = 180   

    def show(self):
        screen.blit(self.texture, self.get_rectangle())


# Cat enemy 
class CatObstacle:
    def __init__(self, speed):
        self.texture = IMAGE_CAT
        self.x = float(WIDTH + 20)   
        self.y = float(GROUND_Y - self.texture.get_height())
        self.speed = speed

    def get_rectangle(self):
        rectangle = self.texture.get_rect()
        rectangle.x = int(self.x)
        rectangle.y = int(self.y)
        return rectangle

    def get_hitbox(self):
        rectangle = self.get_rectangle()
        return rectangle.inflate(-10, -10)

    def update(self, speed):
        self.speed = speed
        self.x -= self.speed   # Move enemy left

    def show(self):
        screen.blit(self.texture, self.get_rectangle())

    def offscreen(self):
        if self.x + self.texture.get_width() < -10:
            return True
        return False


# Bird obstacle 
class BirdObstacle:
    def __init__(self, speed):
        self.texture = IMAGE_BIRD[0]
        selected_height = random.choice([GROUND_Y - 120, GROUND_Y - 190, GROUND_Y - 270])
        self.x = float(WIDTH + 20)
        self.y = float(selected_height)
        self.speed = speed
        self.bird_index = 0
        self.animation_tick = 0

    def get_rectangle(self):
        rectangle = self.texture.get_rect()
        rectangle.x = int(self.x)
        rectangle.y = int(self.y)
        return rectangle

    def get_hitbox(self):
        rectangle = self.get_rectangle()
        return rectangle.inflate(-10, -10)

    def update(self, speed):
        self.speed = speed
        self.x -= self.speed   # Move obstacle left
        
        # Animate bird wings flapping
        self.animation_tick += 1
        if self.animation_tick >= 8:
            self.animation_tick = 0
            if self.bird_index == 0:
                self.bird_index = 1
            else:
                self.bird_index = 0
            self.texture = IMAGE_BIRD[self.bird_index]

    def show(self):
        screen.blit(self.texture, self.get_rectangle())

    def offscreen(self):
        if self.x + self.texture.get_width() < -10:
            return True
        return False


# Carrot shield collectible
class Carrot:
    def __init__(self, speed):
        self.x = float(WIDTH + 30)   
        self.base_y = GROUND_Y - 130
        self.y = float(self.base_y)
        self.speed = speed
        self.time_counter = 0.0                  
        self.phase = random.uniform(0, math.pi * 2)

    def get_rectangle(self):
        rectangle = IMAGE_CARROT.get_rect()
        rectangle.centerx = int(self.x)
        rectangle.bottom = int(self.y)
        return rectangle

    def get_hitbox(self):
        rectangle = self.get_rectangle()
        return rectangle.inflate(-4, -4)

    def update(self, speed):
        self.speed = speed
        self.x -= self.speed           
        self.time_counter += 0.06
        # Make carrot move up and down smoothly
        self.y = self.base_y + 10 * math.sin(self.time_counter + self.phase)

    def show(self):
        screen.blit(IMAGE_CARROT, self.get_rectangle())

    def offscreen(self):
        if self.x + IMAGE_CARROT.get_width() < -10:
            return True
        return False


# Text labels for current score and high score
class ScoreDisplay:
    def __init__(self, high_score):
        self.actual_score = 0
        self.high_score = high_score

    def update(self, score):
        self.actual_score = score
        if self.actual_score > self.high_score:
            self.high_score = self.actual_score

    def show(self):
        score_surface = font_medium.render(f'Score: {self.actual_score}', True, DARK_GREY) # f prints the number
        highscore_surface = font_small.render(f'Best: {self.high_score}', True, DARK_GREY)
        screen.blit(score_surface, (20, 16))
        screen.blit(highscore_surface, (20, 56))


# Background 
class Background:
    def __init__(self):
        self.x = 0

    def update(self, speed):
        # Move floor left to match game speed
        self.x -= int(speed)
        if self.x + IMAGE_ROAD.get_width() <= 0:
            self.x = 0

    def show(self):
        screen.fill(SKY_BLUE) # Fill background sky color
        texture_width = IMAGE_ROAD.get_width()
        # Loop the floor image 
        for number in range(3):
            screen.blit(IMAGE_ROAD, (self.x + texture_width * number, HEIGHT - 90))
        pygame.draw.rect(screen, DIRT, (0, HEIGHT - 60, WIDTH, 60))


#Main menu
class Game:
    def __init__(self, high_score=0):
        self.high_score = high_score   #Remembers score from last games
        self.state = 'menu' # starting menu:  playing, dead

        self.background = Background()
        
        self.clouds = []
        for i in range(4): #spawn 4 clouds immediately
            self.clouds.append(Cloud(offscreen=False))
            
        self.score_display = ScoreDisplay(self.high_score)

        self.hamster = Hamster()
        self.obstacles = []
        self.carrots = []           
        self.score = 0
        self.speed = 7.0

        #set timers when obsticles appear
        self.spawn_timer = random.randint(60, 100)
        self.carrot_timer = random.randint(350, 500)

        # Title 
        self.label_title  = font_large.render('HAMSTER DASH', True, DARK_PINK) #"true" smooths out texts
        self.label_shadow = font_large.render('HAMSTER DASH', True, (120, 40, 60))

    #Reviews saved and Start new game
    def start(self):
        self.hamster = Hamster()
        self.obstacles = []
        self.carrots = []
        self.score = 0
        self.speed = 7.0
        self.spawn_timer = random.randint(60, 100)
        self.carrot_timer = random.randint(350, 500)
        self.state = 'playing'

    #  game over 
    def over(self):
        #  updates and save text score if beaten
        if self.score > self.high_score:
            self.high_score = self.score
            save_high_score(self.high_score)
            
        self.score_display.high_score = self.high_score
        self.state = 'dead'

    # Clear lists to reboot 
    def restart(self):
        self.state = 'playing'
        self.hamster = Hamster()
        self.obstacles = []
        self.carrots = []
        self.score = 0
        self.speed = 7.0
        self.spawn_timer = random.randint(60, 100)
        self.carrot_timer = random.randint(350, 500)

    def update(self, keys):
        for cloud in self.clouds: #keeps clouds moving
            cloud.update()

        # Exit if player is currently in menu or dead
        if self.state != 'playing':
            return

        # score +1 per fps (gives double points if speed boost is active!)
        self.score += 2 if self.hamster.boost_active else 1
        self.score_display.update(self.score)
        
        #if pass last high score save
        if self.score > self.high_score:
            self.high_score = self.score
            save_high_score(self.high_score)

        # increase speed every 200 points
        base_speed = 7.0 + (self.score // 200) * 0.8
        if base_speed > 18.0:
            base_speed = 18.0

        if self.hamster.boost_active:
            self.speed = base_speed + 6.0  
        else:
            self.speed = base_speed

        self.background.update(self.speed)
        self.hamster.update(keys)

        # count down timer by 1 every frame
        self.spawn_timer -= 1
        if self.spawn_timer <= 0: # dpswn enemy when countdown hints 0
            gap = int(90 - base_speed * 2.8) #more speed means more enemies
            if gap < 35: #making sure they don't spawn on each other
                gap = 35
            self.spawn_timer = random.randint(gap, gap + 45)
            
            # random cat or bird flying out
            choice = random.randint(1, 2)
            if choice == 1:
                self.obstacles.append(CatObstacle(self.speed))
            else:
                self.obstacles.append(BirdObstacle(self.speed))

        #Carrot spawn rate 
        self.carrot_timer -= 1
        if self.carrot_timer <= 0:
            self.carrot_timer = random.randint(350, 550) #resets timer
            self.carrots.append(Carrot(self.speed)) #spawn carrot

        # move them left based on current speed
        for obstacle in self.obstacles:
            obstacle.update(self.speed)
        for carrot in self.carrots:
            carrot.update(self.speed)

        # Remove obstacles that exited from the left boundary
        clean_obstacles = []
        for obstacle in self.obstacles:
            if not obstacle.offscreen():
                clean_obstacles.append(obstacle)
        self.obstacles = clean_obstacles

        # Remove carrots that exited from the left boundary
        clean_carrots = []
        for carrot in self.carrots:
            if not carrot.offscreen():
                clean_carrots.append(carrot)
        self.carrots = clean_carrots

        hamster_hitbox = self.hamster.get_hitbox()
        
        # picking up carrots
        remaining_carrots = []
        for carrot in self.carrots:
            if hamster_hitbox.colliderect(carrot.get_hitbox()): #checks if hamster collected the carrot
                self.hamster.activate_boost()
            else:
                remaining_carrots.append(carrot) 
        self.carrots = remaining_carrots #removes collected carrots

        # loop through the enemy
        for obstacle in self.obstacles: #checks if hamster hits the enemy
            if hamster_hitbox.colliderect(obstacle.get_hitbox()):
                self.over() 
                return

    # Screens display loops
    def show(self):
        self.background.show() #show the sky

        for cloud in self.clouds: #show oving clouds
            cloud.show()

        if self.state == 'menu': #checks if player is in menu
            self._show_menu()
        elif self.state == 'playing':
            self._show_playing()
        elif self.state == 'dead':
            self._show_dead()

        pygame.display.update()

    #Main menu screen
    def _show_menu(self):
        #Center the text with 3d shadow effect
        title_x = WIDTH // 2 - self.label_title.get_width() // 2
        screen.blit(self.label_shadow, (title_x + 3, 83))
        screen.blit(self.label_title,  (title_x,     80))

        #Make the hamster on the menu look like its running
        menu_frame = (pygame.time.get_ticks() // 180) % 2
        hamster_image = IMAGE_RUN[menu_frame]
        screen.blit(hamster_image, (WIDTH // 2 - hamster_image.get_width() // 2, 190))

        #White box behind the text
        background_card = pygame.Surface((560, 140), pygame.SRCALPHA)
        background_card.fill((255, 255, 255, 150))
        pygame.draw.rect(background_card, DARK_PINK, background_card.get_rect(), 3, border_radius=12)
        screen.blit(background_card, (WIDTH // 2 - 280, 310))

        #Simple game instructions
        string_line1 = font_medium.render('Press SPACE to Start', True, DARK_PINK)
        screen.blit(string_line1, (WIDTH // 2 - string_line1.get_width() // 2, 320)) 
        string_line2 = font_small.render('UP / SPACE = Jump', True, DARK_GREY)
        screen.blit(string_line2, (WIDTH // 2 - string_line2.get_width() // 2, 370))
        string_line3 = font_small.render('Collect carrots for a 3-sec SPEED BOOST!', True, BOOST_GOLD)
        screen.blit(string_line3, (WIDTH // 2 - string_line3.get_width() // 2, 400))

    #adds everything while playing game 
    def _show_playing(self):
        #draw all enemies, carrots, hamster, score
        for obstacle in self.obstacles:
            obstacle.show()
        for carrot in self.carrots:
            carrot.show()
        self.hamster.show()
        self.score_display.show()

        # If speed boost is activated draw a countdown orange timer bar
        if self.hamster.boost_active:
            percentage = self.hamster.boost_timer / 180   
            bar_width = 180
            bar_x = WIDTH - bar_width - 24
            bar_y = 20
            pygame.draw.rect(screen, GREY,       (bar_x, bar_y, bar_width, 18), border_radius=5)
            pygame.draw.rect(screen, BOOST_GOLD, (bar_x, bar_y, int(bar_width * percentage), 18), border_radius=5)
            screen.blit(font_tiny.render('SPEED BOOST!', True, BOOST_GOLD), (bar_x, bar_y + 22))

    # Gameover
    def _show_dead(self):
        for obstacle in self.obstacles: #freeze the enemies in place
            obstacle.show()

        screen.blit(IMAGE_GAMEOVER, (WIDTH // 2 - IMAGE_GAMEOVER.get_width() // 2, 150))
        string_line1 = font_medium.render(f'Score: {self.score}', True, WHITE)
        screen.blit(string_line1, (WIDTH // 2 - string_line1.get_width() // 2, 220))
        
        string_line2 = font_medium.render(f'Best:  {self.high_score}', True, GOLD)
        screen.blit(string_line2, (WIDTH // 2 - string_line2.get_width() // 2, 268))
        
        string_line3 = font_small.render('SPACE to Play Again', True, GREY)
        screen.blit(string_line3, (WIDTH // 2 - string_line3.get_width() // 2, 380))

        if self.score >= self.high_score and self.score > 0:
            new_record_text = font_medium.render('NEW RECORD!', True, GOLD)
            screen.blit(new_record_text, (WIDTH // 2 - new_record_text.get_width() // 2, 316))

# Main function
def main():
    game_clock = pygame.time.Clock()
    game_controller = Game(high_score=load_high_score())

    while True:
        keyboard_keys = pygame.key.get_pressed() #keys that are pressed

        # look for keys pressed
        for system_event in pygame.event.get():
            if system_event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if system_event.type == pygame.KEYDOWN:
                if game_controller.state == 'menu':
                    if system_event.key == pygame.K_SPACE:
                        game_controller.start()
        #if dead restart
                elif game_controller.state == 'dead':
                    if system_event.key == pygame.K_SPACE:
                        game_controller.restart()

        # updates game math
        game_controller.update(keyboard_keys)
        game_controller.show()

        #run game at 60 fps
        game_clock.tick(FPS)

main()