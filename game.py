import random
from pygame import Rect
import pgzrun
import math

# CONFIGURAÇÕES
TITLE = 'Flower Hunt'
WIDTH = 800
HEIGHT = 600

# ESTADOS DO JOGO
STATE_MENU = 'menu'
STATE_GAME = 'game'
STATE_OVER = 'over'
STATE_WIN = 'win'
game_state = STATE_MENU

# SONS
music_on = True
coin_sound = sounds.coin

if music_on:
    music.play('bg_music')

# ANIMAÇÕES SPRITE
class SpriteAnimation:
    def __init__(self, images, speed=0.15):
        self.images = images
        self.index = 0
        self.speed = speed
        self.timer = 0.0

    def update(self):
        self.timer += self.speed
        if self.timer >= 1.0:
            self.timer = 0.0
            self.index = (self.index + 1) % len(self.images)

    def get_image(self):
        return self.images[self.index]

# CLASSE PERSONAGEM 
class Character:
    def __init__(self, x, y, idle_imgs, walk_imgs):
        self.pos = [x, y]
        self.vel = [0, 0]
        self.on_ground = True
        self.score = 0
        self.idle_anim = SpriteAnimation(idle_imgs)
        self.walk_anim = SpriteAnimation(walk_imgs)
        self.direction = 1
        self.rect = Rect(x, y, 32, 48)
        self.init_frames = 20  

    def update(self, platforms):
        if self.init_frames > 0:
            self.init_frames -= 1
        self.pos[0] += self.vel[0]
        self.collide(platforms, 0)
        self.vel[1] += 0.2
        self.pos[1] += self.vel[1]
        self.collide(platforms, 1)

        if self.vel[0] != 0:
            self.walk_anim.update()
            self.direction = 1 if self.vel[0] > 0 else -1
        else:
            self.idle_anim.update()

        self.pos[0] = max(0, min(self.pos[0], WIDTH - self.rect.width))
        self.rect.topleft = self.pos

    def collide(self, platforms, axis):
        for platform in platforms:
            if axis == 0 and (platform == platforms[0] or self.vel[1] != 0):
                continue
            if self.rect.colliderect(platform):
                if axis == 0:  
                    if self.vel[0] > 0:
                        self.pos[0] = platform.left - self.rect.width
                    elif self.vel[0] < 0:
                        self.pos[0] = platform.right
                    self.vel[0] = 0
                elif axis == 1: 
                    if self.vel[1] > 0:
                        self.pos[1] = platform.top - self.rect.height
                        self.on_ground = True
                    elif self.vel[1] < 0:
                        self.pos[1] = platform.bottom
                    self.vel[1] = 0

    def draw(self):
        if self.vel[0] != 0:
            img = self.walk_anim.get_image()
        else:
            img = self.idle_anim.get_image()
        screen.blit(img, self.rect)

# CLASSE INIMIGO
class Enemy(Character):
    def __init__(self, x, y, idle_imgs, walk_imgs, patrol_range):
        super().__init__(x, y, idle_imgs, walk_imgs)
        self.start_x = x
        self.patrol_range = patrol_range
        self.vel[0] = 2

    def update(self, platforms):
        if self.pos[0] > self.start_x + self.patrol_range or self.pos[0] < self.start_x - self.patrol_range:
            self.vel[0] *= -1
        super().update(platforms)

# IMAGENS
try:
    hero_idle_imgs = [images.hero_idle1, images.hero_idle2]
    hero_walk_imgs = [images.hero_walk1, images.hero_walk2, images.hero_walk3]
    enemy_idle_imgs = [images.enemy_idle1, images.enemy_idle2]
    enemy_walk_imgs = [images.enemy_walk1, images.enemy_walk2]
except Exception:
    print("Image files missing!")
    quit()

# PLATAFORMA
platforms = [
    Rect(0, HEIGHT - 40, WIDTH, 40),  # Ground
    Rect(150, 450, 200, 20),         # Platform 1
    Rect(400, 350, 200, 20),         # Platform 2
    Rect(600, 250, 150, 20)          # Platform 3
]

# HEROI E INIMIGO INSTANCIADO
hero = Character(100, platforms[0].top - 48, hero_idle_imgs, hero_walk_imgs)
enemies = [
    Enemy(platforms[2].left + 50, platforms[2].top - 48, enemy_idle_imgs, enemy_walk_imgs, 100) 
]
# FLORES
flowers = []
for platform in platforms[1:]:  # Skip ground platform
    flower = Actor('flower')
    flower.center = (platform.centerx, platform.top - 16)
    flowers.append(flower)

# BOTÕES
buttons = [
    {'text': 'Começar', 'rect': Rect(300, 200, 200, 50), 'action': lambda: start_game()},
    {'text': 'Música ON/OFF', 'rect': Rect(300, 280, 200, 50), 'action': lambda: toggle_music()},
    {'text': 'Sair', 'rect': Rect(300, 360, 200, 50), 'action': quit}
]

# Funções
def start_game():
    global game_state, hero, enemies, flowers
    game_state = STATE_GAME
    hero.pos = [100, platforms[0].top - 48]  
    hero.vel = [0, 0]
    hero.score = 0
    hero.on_ground = True
    hero.rect.topleft = hero.pos
    hero.init_frames = 20 
    enemies = [
        Enemy(platforms[2].left + 50, platforms[2].top - 48, enemy_idle_imgs, enemy_walk_imgs, 100)  
    ]
    flowers = []
    for platform in platforms[1:]:  
        flower = Actor('flower')
        flower.center = (platform.centerx, platform.top - 16)
        flowers.append(flower)
    if music_on:
        music.play('bg_music')
    else:
        music.stop()

def toggle_music():
    global music_on
    music_on = not music_on
    if music_on:
        music.unpause()
    else:
        music.pause()

def game_over():
    global game_state
    game_state = STATE_OVER

def update():
    global game_state
    if game_state == STATE_GAME:
        hero.update(platforms)
        for enemy in enemies:
            enemy.update(platforms)
            if hero.init_frames == 0 and hero.rect.colliderect(enemy.rect):
                game_over()

        if hero.init_frames == 0:
            for flower in flowers[:]:
                if hero.rect.colliderect(flower._rect) and (hero.vel[0] != 0 or hero.vel[1] != 0):
                    flowers.remove(flower)
                    hero.score += 1
                    if coin_sound:
                        coin_sound.play()

        if not flowers and hero.score >= 3:  
            game_state = STATE_WIN
        if hero.pos[1] > HEIGHT:
            game_over()

        hero.vel[0] = 0  
        if keyboard.left:
            hero.vel[0] = -2  
        if keyboard.right:
            hero.vel[0] = 2   
        if keyboard.up and hero.on_ground:
            hero.vel[1] = -12
            hero.on_ground = False

def draw():
    screen.clear()
    if game_state == STATE_MENU:
        screen.fill((30, 30, 60))
        for button in buttons:
            screen.draw.filled_rect(button['rect'], (200, 100, 50))
            screen.draw.text(button['text'], center=button['rect'].center, color='white')
    elif game_state == STATE_GAME:
        screen.fill((100, 180, 255))
        for platform in platforms:
            screen.draw.filled_rect(platform, (50, 200, 50))
        for flower in flowers:
            flower.draw()
        hero.draw()
        for enemy in enemies:
            enemy.draw()
        screen.draw.text(f'Score: {hero.score}', topleft=(10, 10), fontsize=30, color='white')
    elif game_state in [STATE_OVER, STATE_WIN]:
        screen.fill((50, 20, 20) if game_state == STATE_OVER else (20, 50, 20))
        screen.draw.text('Game Over!' if game_state == STATE_OVER else 'You Win!',
                         center=(WIDTH // 2, HEIGHT // 2), fontsize=60, color='white')
        screen.draw.text('Pressione Espaço para Reiniciar', center=(WIDTH // 2, HEIGHT // 2 + 50),
                         fontsize=30, color='white')

def on_mouse_down(pos):
    if game_state == STATE_MENU:
        for button in buttons:
            if button['rect'].collidepoint(pos):
                button['action']()

def on_key_down(key):
    if game_state in [STATE_OVER, STATE_WIN] and key == keys.SPACE:
        start_game()

pgzrun.go()