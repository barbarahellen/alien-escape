import pgzrun 
import random
from pygame import Rect

WIDTH, HEIGHT = 800, 600
GRAVITY = 0.5
JUMP_FORCE = -10
MENU, PLAYING, WIN = 0, 1, 2

background = Actor("background")
background.pos = (WIDTH // 2, HEIGHT // 2)
state = MENU
sound_on = True

btn_start = Rect(300, 260, 200, 50)
btn_music = Rect(300, 330, 200, 50)
btn_exit  = Rect(300, 400, 200, 50)

def play_music():
    if sound_on:
        sounds.music.play(-1)

play_music()

class Player:
    def __init__(self):
        self.actor = Actor("astro_idle_r_0", (100, 400))
        self.rect = Rect(self.actor.x - 16, self.actor.y - 24, 32, 48)
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        self.frame = 0
        self.timer = 0
        self.facing_right = True

    def animate(self, moving):
        self.timer += 1
        if self.timer % 10 == 0:
            self.frame = (self.frame + 1) % 2

            side = "r" if self.facing_right else "l"

            if moving:
                self.actor.image = f"astro_walk_{side}_{self.frame}"
            else:
                self.actor.image = f"astro_idle_{side}_{self.frame}"

    def update(self, platforms):
        # gravity
        self.vy += GRAVITY

        # movement
        self.actor.x += self.vx
        self.actor.y += self.vy

        # update hitbox
        self.rect.topleft = (self.actor.x - 16, self.actor.y - 24)
        self.on_ground = False

        # plataform collision
        for plat in platforms:
            if self.rect.colliderect(plat) and self.vy > 0:
                self.actor.y = plat.top - 24
                self.vy = 0
                self.on_ground = True

        # astronaut direction
        if self.vx < 0:
            self.facing_right = False
        elif self.vx > 0:
            self.facing_right = True

        self.animate(self.vx != 0)

    def draw(self):
        self.actor.draw()


class Enemy:
    def __init__(self, pos):
        self.actor = Actor("alien_walk_0", pos)
        self.rect = Rect(self.actor.x - 16, self.actor.y - 16, 32, 32)
        self.speed = random.uniform(1, 2)
        self.direction = random.choice([-1, 1])

    def update(self):
        self.actor.x += self.speed * self.direction

        if self.actor.x < 16 or self.actor.x > WIDTH - 16:
            self.direction *= -1

        self.rect.topleft = (self.actor.x - 16, self.actor.y - 16)

    def draw(self):
        self.actor.draw()


# game objects
player = Player()
enemies = [
    Enemy((300, 500)),
    Enemy((500, 350)),
    Enemy((200, 250)),
]

OXYGEN_POSITIONS = [
    (220, 420),  (260, 420), (470, 320),  (510, 320), (670, 220), (710, 220),
    (170, 420),  (170, 320), (120, 520), (360, 520), (300, 420), (460, 320),
    (540, 320), (660, 220), (720, 220), (150, 320),  (580, 420),
]

random.shuffle(OXYGEN_POSITIONS)
OXYGEN_POSITIONS = OXYGEN_POSITIONS[:10]

oxygens = []
for pos in OXYGEN_POSITIONS:
    oxy = Actor("oxygen", pos)
    oxy.collected = False
    oxy.rect = Rect(oxy.x - 12, oxy.y - 12, 24, 24)
    oxygens.append(oxy)

portal = Actor("portal_open", (720, 150))
portal.rect = Rect(portal.x - 25, portal.y - 40, 50, 80)

platforms = [
    Rect(0, 550, 800, 20),
    Rect(200, 450, 140, 15),
    Rect(450, 350, 140, 15),
    Rect(650, 250, 120, 15),
]

score = 0
lives = 3


# ----- reset game -----
def reset_game():
    global score, lives, portal

    score = 0
    lives = 3

    player.actor.pos = (100, 400)
    player.vx = 0
    player.vy = 0

    portal.image = "portal_open"
    portal.active = False

    enemies = [
        Enemy((300, 500)),
        Enemy((500, 350)),
        Enemy((200, 250)),
    ]

    for oxy in oxygens:
        oxy.collected = False


# ----- update -----
def update():
    global state, lives, score

    if state != PLAYING:
        return

    if keyboard.left:
        player.vx = -4
    elif keyboard.right:
        player.vx = 4
    else:
        player.vx = 0

    if keyboard.up and player.on_ground:
        player.vy = JUMP_FORCE

    player.update(platforms)

    for enemy in enemies[:]:
        enemy.update()
        if player.rect.colliderect(enemy.rect):
            if player.vy > 0:
                enemies.remove(enemy)
                score += 20
            else:
                lives -= 1
                player.actor.pos = (100, 400)
                if lives <= 0:
                    state = MENU

    collected = 0
    for oxy in oxygens:
        if not oxy.collected and player.rect.colliderect(oxy.rect):
            oxy.collected = True
            score += 10
            if sound_on:
                sounds.collect.play()
        if oxy.collected:
            collected += 1

    if collected == len(oxygens):
        portal.active = True
        portal.image = "portal_open"

    if player.rect.colliderect(portal.rect) and portal.active:
        state = WIN


# ----- menu -----
def draw():
    if state == MENU:
        background.draw()
        
        screen.draw.text(
            "Alien Escape",
            center=(400, 180),
            fontsize=60,
            color="white"
        )

        screen.draw.filled_rect(btn_start, (40, 40, 80))
        screen.draw.filled_rect(btn_music, (40, 40, 80))
        screen.draw.filled_rect(btn_exit,  (40, 40, 80))

        screen.draw.text("START", center=btn_start.center, fontsize=30)
        screen.draw.text(
            f"MUSIC: {'ON' if sound_on else 'OFF'}",
            center=btn_music.center,
            fontsize=26
        )
        screen.draw.text("EXIT", center=btn_exit.center, fontsize=30)

        screen.draw.text(
            "HOW TO PLAY:\n" \
            "- Use LEFT and RIGHT arrows to move\n" \
            "- Use UP arrow to jump\n" \
            "- Collect all oxygen tanks\n" \
            "- Avoid enemies or jump on them\n" \
            "- Complete all tanks to activate portal\n" \
            "- Enter portal to win",
            center=(400, 520),
            fontsize=20,
            color="white"
        )

    elif state == PLAYING:
        background.draw()

        for plat in platforms:
            screen.draw.filled_rect(plat, (120, 120, 140))

        for oxy in oxygens:
            if not oxy.collected:
                oxy.draw()

        for enemy in enemies:
            enemy.draw()

        portal.draw()
        player.draw()

        screen.draw.text(f"Score: {score}", (20, 20))
        screen.draw.text(f"Lives: {lives}", (20, 50))

    elif state == WIN:
        background.draw()
        screen.draw.text("Mission Complete!", center=(400, 250), fontsize=60)
        screen.draw.text("Press space", center=(400, 350), fontsize=40)


# ----- input -----
def on_mouse_down(pos):  
    global state, sound_on
    if state == MENU:
        if btn_start.collidepoint(pos):
            state = PLAYING
            reset_game()

        elif btn_music.collidepoint(pos):
            sound_on = not sound_on
            if sound_on:
                sounds.music.play(-1)
            else:
                sounds.music.stop()

        elif btn_exit.collidepoint(pos):
            quit()

def on_key_down(key):
    global state
    if state == WIN and key == keys.SPACE:
        state = PLAYING
        reset_game()

pgzrun.go()