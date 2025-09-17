import pygame
import math
import random
import os
from pygame import mixer

# Initialize the pygame
pygame.init()

# Create the screen
screen = pygame.display.set_mode((800, 600))

# Background
background = pygame.image.load('background.jpg')
background = pygame.transform.scale(background, (800, 600))

# Background Sound
mixer.music.load('background.mp3')
mixer.music.play(-1)

# Title and icon
pygame.display.set_caption("Space Invaders Versus")
icon = pygame.image.load('ufo.png')
pygame.display.set_icon(icon)

# Fonts
score_font = pygame.font.Font('freesansbold.ttf', 28)
game_over_font = pygame.font.Font('freesansbold.ttf', 64)
menu_font = pygame.font.Font('freesansbold.ttf', 48)
instruction_font = pygame.font.Font('freesansbold.ttf', 24)
timer_font = pygame.font.Font('freesansbold.ttf', 32)
results_font = pygame.font.Font('freesansbold.ttf', 40)


# --- Sistema de Puntuación Alta (High Score) ---
def load_high_score():
    if os.path.exists('highscore.txt'):
        with open('highscore.txt', 'r') as f:
            return int(f.read())
    return 0

def save_high_score(new_high_score):
    with open('highscore.txt', 'w') as f:
        f.write(str(new_high_score))

high_score = load_high_score()

# --- Variables de estado y modo de juego ---
game_state = "menu"  # "menu", "playing", "results"
game_mode = "single" # "single", "two"
menu_selection = 0 # 0 para 1 Jugador, 1 para 2 Jugadores

# --- Variables del Temporizador ---
game_duration = 60 # 60 segundos
start_time = 0
time_left = game_duration

# --- Variables del Jugador 1 ---
player1Img = pygame.image.load('player.png')
player1Img = pygame.transform.scale(player1Img, (64, 64))
player1X = 200
player1Y = 480
player1X_change = 0
player1Y_change = 0
player1_lives = 3
player1_alive = True
score1_value = 0

# --- Variables del Jugador 2 ---
player2Img = pygame.image.load('player2.png')
player2Img = pygame.transform.scale(player2Img, (64, 64))
player2X = 570
player2Y = 480
player2X_change = 0
player2Y_change = 0
player2_lives = 3
player2_alive = True
score2_value = 0

# --- Vidas y Balas ---
player_life_icon = pygame.image.load('player_life.png')
player_life_icon = pygame.transform.scale(player_life_icon, (32, 32))

bulletImg = pygame.image.load('bullet.png')
bulletImg = pygame.transform.scale(bulletImg, (32, 32))
# Bala Jugador 1
bullet1X = 0
bullet1Y = 480
bullet1Y_change = 10
bullet1_state = "ready"
# Bala Jugador 2
bullet2X = 0
bullet2Y = 480
bullet2Y_change = 10
bullet2_state = "ready"

# --- Variables de los Enemigos ---
enemyImg = []
enemyX = []
enemyY = []
enemyX_change = []
num_of_enemies = 8
enemy_horizontal_speed = 1.2
enemy_initial_descent_speed = 0.2

for i in range(num_of_enemies):
    enemy_loaded = pygame.image.load('enemy.png')
    enemyImg.append(pygame.transform.scale(enemy_loaded, (64, 64)))
    enemyX.append(random.randint(0, 735))
    enemyY.append(random.randint(50, 150))
    enemyX_change.append(enemy_horizontal_speed)

# --- Variables de Balas Enemigas y Explosiones ---
enemy_bulletImg = pygame.image.load('enemy_bullet.png')
enemy_bulletImg = pygame.transform.scale(enemy_bulletImg, (24, 24))
enemy_bullets = []
explosionImg = pygame.image.load('explosion.png')
explosionImg = pygame.transform.scale(explosionImg, (64, 64))
explosions = []

# --- Funciones de dibujado y lógica ---
def draw_player_hud():
    # HUD Jugador 1 (Izquierda)
    p1_score_render = score_font.render(f"J1: {score1_value}", True, (255, 255, 255))
    screen.blit(p1_score_render, (10, 10))
    for i in range(player1_lives):
        screen.blit(player_life_icon, (10 + (i * 35), 45))

    # HUD Jugador 2 (Derecha) si está en modo 2 jugadores
    if game_mode == "two":
        p2_score_render = score_font.render(f"J2: {score2_value}", True, (255, 255, 255))
        p2_score_width = p2_score_render.get_width()
        screen.blit(p2_score_render, (790 - p2_score_width, 10))
        for i in range(player2_lives):
            screen.blit(player_life_icon, (790 - 32 - (i * 35), 45))

def draw_timer():
    timer_render = timer_font.render(f"Tiempo: {int(time_left)}", True, (255, 255, 0))
    timer_width = timer_render.get_width()
    screen.blit(timer_render, (800 / 2 - timer_width / 2, 10))

def player(p_img, x, y):
    screen.blit(p_img, (x, y))
def enemy(e_img, x, y):
    screen.blit(e_img, (x, y))

def fire_bullet(p_num, x, y):
    if p_num == 1:
        global bullet1_state
        bullet1_state = "fire"
        screen.blit(bulletImg, (x + 16, y + 10))
    elif p_num == 2:
        global bullet2_state
        bullet2_state = "fire"
        screen.blit(bulletImg, (x + 16, y + 10))

def isCollision(obj1X, obj1Y, obj2X, obj2Y, size=35):
    distance = math.sqrt(math.pow(obj1X - obj2X, 2) + math.pow(obj1Y - obj2Y, 2))
    return distance < size

def reset_game():
    global player1X, player1Y, player1_lives, score1_value, player1_alive
    global player2X, player2Y, player2_lives, score2_value, player2_alive
    global bullet1_state, bullet2_state, start_time
    
    player1X, player1Y, player1_lives, score1_value = 200, 480, 3, 0
    player1_alive = True
    player2X, player2Y, player2_lives, score2_value = 570, 480, 3, 0
    player2_alive = True
    
    bullet1_state, bullet2_state = "ready", "ready"
    enemy_bullets.clear()
    explosions.clear()
    start_time = pygame.time.get_ticks()
    
    for i in range(num_of_enemies):
        enemyX[i] = random.randint(0, 735)
        enemyY[i] = random.randint(50, 150)

# --- Game Loop ---
clock = pygame.time.Clock()
running = True
while running:

    screen.blit(background, (0, 0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if game_state == "menu":
                if event.key == pygame.K_UP or event.key == pygame.K_DOWN:
                    menu_selection = 1 - menu_selection
                if event.key == pygame.K_RETURN:
                    game_mode = "single" if menu_selection == 0 else "two"
                    reset_game()
                    game_state = "playing"
            
            elif game_state == "playing":
                if player1_alive:
                    if event.key == pygame.K_LEFT: player1X_change = -3
                    if event.key == pygame.K_RIGHT: player1X_change = 3
                    if event.key == pygame.K_UP: player1Y_change = -3
                    if event.key == pygame.K_DOWN: player1Y_change = 3
                    if event.key == pygame.K_SPACE:
                        if bullet1_state == "ready":
                            mixer.Sound('laser.mp3').play()
                            bullet1X, bullet1Y = player1X, player1Y
                            fire_bullet(1, bullet1X, bullet1Y)
                if game_mode == "two" and player2_alive:
                    if event.key == pygame.K_KP4: player2X_change = -3
                    if event.key == pygame.K_KP6: player2X_change = 3
                    if event.key == pygame.K_KP8: player2Y_change = -3
                    if event.key == pygame.K_KP5: player2Y_change = 3
                    if event.key == pygame.K_KP0:
                        if bullet2_state == "ready":
                            mixer.Sound('laser.mp3').play()
                            bullet2X, bullet2Y = player2X, player2Y
                            fire_bullet(2, bullet2X, bullet2Y)

            elif game_state == "results":
                if event.key == pygame.K_r:
                    game_state = "menu"

        if event.type == pygame.KEYUP and game_state == "playing":
            if event.key == pygame.K_LEFT or event.key == pygame.K_RIGHT: player1X_change = 0
            if event.key == pygame.K_UP or event.key == pygame.K_DOWN: player1Y_change = 0
            if game_mode == "two":
                if event.key == pygame.K_KP4 or event.key == pygame.K_KP6: player2X_change = 0
                if event.key == pygame.K_KP8 or event.key == pygame.K_KP5: player2Y_change = 0
    
    if game_state == "menu":
        title_text = menu_font.render("SPACE INVADERS", True, (255, 255, 255))
        option1_text = results_font.render("1 Jugador", True, (255, 255, 255) if menu_selection == 0 else (100, 100, 100))
        option2_text = results_font.render("2 Jugadores", True, (255, 255, 255) if menu_selection == 1 else (100, 100, 100))
        
        screen.blit(title_text, (800/2 - title_text.get_width()/2, 150))
        screen.blit(option1_text, (800/2 - option1_text.get_width()/2, 280))
        screen.blit(option2_text, (800/2 - option2_text.get_width()/2, 350))

    elif game_state == "results":
        over_text = game_over_font.render("FIN DE LA PARTIDA", True, (255, 255, 255))
        restart_text = instruction_font.render("Presiona 'R' para volver al menú", True, (255, 255, 255))
        screen.blit(over_text, (800/2 - over_text.get_width()/2, 100))
        screen.blit(restart_text, (800/2 - restart_text.get_width()/2, 500))

        if game_mode == "single":
            final_score_text = results_font.render(f"Puntaje Final: {score1_value}", True, (255, 255, 0))
            screen.blit(final_score_text, (800/2 - final_score_text.get_width()/2, 250))
            if score1_value > high_score: save_high_score(score1_value)
        else:
            p1_score_text = results_font.render(f"Jugador 1: {score1_value}", True, (0, 255, 255))
            p2_score_text = results_font.render(f"Jugador 2: {score2_value}", True, (255, 165, 0))
            screen.blit(p1_score_text, (800/2 - p1_score_text.get_width()/2, 250))
            screen.blit(p2_score_text, (800/2 - p2_score_text.get_width()/2, 320))
            
            winner_text_str = ""
            if score1_value > score2_value: winner_text_str = "¡GANA JUGADOR 1!"
            elif score2_value > score1_value: winner_text_str = "¡GANA JUGADOR 2!"
            else: winner_text_str = "¡EMPATE!"
            winner_text = results_font.render(winner_text_str, True, (0, 255, 0))
            screen.blit(winner_text, (800/2 - winner_text.get_width()/2, 400))

    elif game_state == "playing":
        elapsed_time = (pygame.time.get_ticks() - start_time) / 1000
        time_left = game_duration - elapsed_time
        if time_left <= 0:
            time_left = 0
            game_state = "results"
        
        if player1_alive:
            player1X += player1X_change
            if player1X <= 0: player1X = 0
            elif player1X >= 736: player1X = 736
            player1Y += player1Y_change
            if player1Y <= 0: player1Y = 0
            elif player1Y >= 536: player1Y = 536
        
        if game_mode == "two" and player2_alive:
            player2X += player2X_change
            if player2X <= 0: player2X = 0
            elif player2X >= 736: player2X = 736
            player2Y += player2Y_change
            if player2Y <= 0: player2Y = 0
            elif player2Y >= 536: player2Y = 536

        for i in range(num_of_enemies):
            targetX = player1X if (game_mode == "single" or not player2_alive) else (player1X if abs(enemyX[i] - player1X) < abs(enemyX[i] - player2X) else player2X)
            if targetX > enemyX[i]: enemyX_change[i] = enemy_horizontal_speed
            elif targetX < enemyX[i]: enemyX_change[i] = -enemy_horizontal_speed
            enemyX[i] += enemyX_change[i]
            descent_speed = enemy_initial_descent_speed + (enemyY[i] / 1000.0)
            enemyY[i] += descent_speed

            if player1_alive and isCollision(enemyX[i], enemyY[i], bullet1X, bullet1Y):
                mixer.Sound('explosion.mp3').play()
                bullet1_state = "ready"
                score1_value += 1
                explosions.append([enemyX[i], enemyY[i], 20])
                enemyX[i], enemyY[i] = random.randint(0, 735), random.randint(50, 100)
            
            if game_mode == "two" and player2_alive and isCollision(enemyX[i], enemyY[i], bullet2X, bullet2Y):
                mixer.Sound('explosion.mp3').play()
                bullet2_state = "ready"
                score2_value += 1
                explosions.append([enemyX[i], enemyY[i], 20])
                enemyX[i], enemyY[i] = random.randint(0, 735), random.randint(50, 100)

            if player1_alive and (isCollision(enemyX[i], enemyY[i], player1X, player1Y, 60) or enemyY[i] > 540):
                player1_lives -= 1
                explosions.append([player1X, player1Y, 20])
                enemyX[i], enemyY[i] = random.randint(0, 735), random.randint(50, 100)
                if player1_lives <= 0: player1_alive = False

            if game_mode == "two" and player2_alive and (isCollision(enemyX[i], enemyY[i], player2X, player2Y, 60) or enemyY[i] > 540):
                player2_lives -= 1
                explosions.append([player2X, player2Y, 20])
                enemyX[i], enemyY[i] = random.randint(0, 735), random.randint(50, 100)
                if player2_lives <= 0: player2_alive = False
            
            # --- REACTIVADO: Disparo enemigo ---
            if random.randint(0, 400) == 1:
                enemy_bullets.append([enemyX[i] + 24, enemyY[i] + 32])

            enemy(enemyImg[i], enemyX[i], enemyY[i])
        
        if bullet1_state == "ready": bullet1Y = player1Y
        if bullet1Y <= 0: bullet1_state = "ready"
        if bullet1_state == "fire":
            fire_bullet(1, bullet1X, bullet1Y)
            bullet1Y -= bullet1Y_change

        if game_mode == "two":
            if bullet2_state == "ready": bullet2Y = player2Y
            if bullet2Y <= 0: bullet2_state = "ready"
            if bullet2_state == "fire":
                fire_bullet(2, bullet2X, bullet2Y)
                bullet2Y -= bullet2Y_change
        
        # --- NUEVO BLOQUE: Lógica para las balas enemigas ---
        for eb in enemy_bullets[:]:
            eb[1] += 5 # Velocidad de la bala
            screen.blit(enemy_bulletImg, (eb[0], eb[1]))
            # Colisión con Jugador 1
            if player1_alive and isCollision(eb[0], eb[1], player1X, player1Y, 30):
                player1_lives -= 1
                explosions.append([player1X, player1Y, 20])
                enemy_bullets.remove(eb)
                if player1_lives <= 0: player1_alive = False
            # Colisión con Jugador 2
            elif game_mode == "two" and player2_alive and isCollision(eb[0], eb[1], player2X, player2Y, 30):
                player2_lives -= 1
                explosions.append([player2X, player2Y, 20])
                enemy_bullets.remove(eb)
                if player2_lives <= 0: player2_alive = False
            # Eliminar si sale de pantalla
            elif eb[1] > 600:
                enemy_bullets.remove(eb)

        for ex in explosions[:]:
            screen.blit(explosionImg, (ex[0], ex[1]))
            ex[2] -= 1
            if ex[2] <= 0: explosions.remove(ex)
        
        if game_mode == "single" and not player1_alive:
            game_state = "results"
        elif game_mode == "two" and not player1_alive and not player2_alive:
            game_state = "results"

        if player1_alive: player(player1Img, player1X, player1Y)
        if game_mode == "two" and player2_alive: player(player2Img, player2X, player2Y)
        draw_player_hud()
        draw_timer()

    clock.tick(60)
    pygame.display.update()