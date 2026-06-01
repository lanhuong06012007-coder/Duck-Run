# ========== THƯ VIỆN ==========
import pygame
import random
pygame.init()

# ====== CẤU HÌNH ======
WIDTH, HEIGHT = 500, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Duck Run - 3 Lives System")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 48)

# ====== LOAD ẢNH ======
def load_img(path, size):
    try:
        return pygame.transform.scale(pygame.image.load(path), size)
    except:
        surf = pygame.Surface(size)
        surf.fill((200, 200, 200))
        return surf

bg1 = load_img("D:\\Python 2\\Buổi 8_Game project\\Đồ họa game\\Màn 1.png", (WIDTH, HEIGHT))
bg2 = load_img("D:\\Python 2\\Buổi 8_Game project\\Đồ họa game\\Màn 2.png", (WIDTH, HEIGHT))
bg3 = load_img("D:\\Python 2\\Buổi 8_Game project\\Đồ họa game\\Màn 3.png", (WIDTH, HEIGHT))

player_img = load_img("D:\\Python 2\\Buổi 8_Game project\\Đồ họa game\\Vịt.png", (90, 90))

obs1_img = load_img("D:\\Python 2\\Buổi 8_Game project\\Đồ họa game\\Gỗ.png", (80, 60))
obs2_img = load_img("D:\\Python 2\\Buổi 8_Game project\\Đồ họa game\\Cá sấu.png", (100, 90))
obs3_img = load_img("D:\\Python 2\\Buổi 8_Game project\\Đồ họa game\\Phi tiêu.png", (40, 40))

boss_img = load_img("D:\\Python 2\\Buổi 8_Game project\\Đồ họa game\\Thua.png", (120, 100))
star_img = load_img("D:\\Python 2\\Buổi 8_Game project\\Đồ họa game\\Sao.png", (30, 30))

# ====== LOAD ÂM THANH ======
bg_music = "D:\\Python 2\\Buổi 8_Game project\\Âm thanh game\\1.Nhạc nền.mp3"
pass_sound = pygame.mixer.Sound("D:\\Python 2\\Buổi 8_Game project\\Âm thanh game\\2.Vượt qua chướng ngại vật.mp3")
next_level_sound = pygame.mixer.Sound("D:\\Python 2\\Buổi 8_Game project\\Âm thanh game\\3.Qua màn.mp3")
lose_life_sound = pygame.mixer.Sound("D:\\Python 2\\Buổi 8_Game project\\Âm thanh game\\4.Mất mạng.mp3")
win_sound = pygame.mixer.Sound("D:\\Python 2\\Buổi 8_Game project\\Âm thanh game\\5.Chiến thắng.mp3")
game_over_sound = pygame.mixer.Sound("D:\\Python 2\\Buổi 8_Game project\\Âm thanh game\\6.Over game.mp3")

pygame.mixer.music.load(bg_music)
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

# ====== PLAYER ======
player_x = WIDTH // 2
player_y = HEIGHT - 100
player_speed = 7

# ====== BOSS & BULLETS ======
boss_x = WIDTH // 2
boss_y = 50
boss_speed = 4
boss_direction = 1
bullets = [] 
last_shot = 0
shot_delay = 800 

# ====== STATE ======
level = 1
level_score = 0
lives = 3           # THÊM: 3 mạng cho vịt
running = True
game_over = False
win = False
waiting = True  # TRẠNG THÁI CHỜ BẮT ĐẦU
obstacle = None

# ====== MESSAGE ======
show_message = ""
message_time = 0
message_duration = 1500 

# ====== HÀM ======
def create_obstacle(size):

    obstacle.extend(create_obstacles(40, 3))
    return pygame.Rect(x, -size, size, size)


def draw_center_text(text, color=(255, 0, 0),y_offset=0):
    render = big_font.render(text, True, color)
    rect = render.get_rect(center=(WIDTH//2, (HEIGHT//2) + y_offset))
    screen.blit(render, rect)

def reset_level_stats():
    global obstacle, level_score, bullets, player_x
    obstacle = None
    level_score = 0
    bullets = []
    player_x = WIDTH // 2

# HÀM VẼ MÀN HÌNH BẮT ĐẦU
def draw_start_screen():
    # Vẽ nền game mờ (overlay màu xanh xám)
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((50, 70, 90, 180))  # R, G, B, Alpha (độ trong suốt)
    screen.blit(bg1, (0, 0)) # Vẽ nền level 1 phía dưới
    screen.blit(overlay, (0, 0))
    
    draw_center_text("DUCK RUN", (255, 255, 255), -50)
    draw_center_text(" Play", (255, 255, 0), 50)
    pygame.display.update()

# ====== MÀN HÌNH CHỜ (START MENU) ======
while waiting:
    draw_start_screen()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
        if event.type == pygame.MOUSEBUTTONDOWN: # Click chuột để bắt đầu
            waiting = False

# ====== LOOP ======
while running:
    clock.tick(60)
    current_ticks = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    # Điều khiển nhân vật
    if not game_over and not win and show_message == "":
        if keys[pygame.K_LEFT] and player_x > 0:
            player_x -= player_speed
        if keys[pygame.K_RIGHT] and player_x < WIDTH - 90:
            player_x += player_speed

    # LEVEL CONFIG
    if level == 1:
        bg, obs_img, speed, size, target = bg1, obs1_img, 6, 70, 100
    elif level == 2:
        bg, obs_img, speed, size, target = bg2, obs2_img, 9, 90, 150
    else:
        bg, obs_img, speed, size, target = bg3, obs3_img, 11, 40, 400

    screen.blit(bg, (0, 0))

    if not game_over and not win and show_message == "":
        player_rect = pygame.Rect(player_x + 15, player_y + 15, 50, 50)

        # Xử lý va chạm chung (Level 1, 2 và Level 3)
        collision = False

        if level < 3:
            if obstacle is None:
                obstacle = create_obstacle(size)
            obstacle.y += speed
            screen.blit(obs_img, (obstacle.x, obstacle.y))
            if player_rect.colliderect(obstacle):
                collision = True
            if obstacle.y > HEIGHT:
                level_score += 10
                pass_sound.play()
                obstacle = None
        else:
            # Logic Boss Màn 3
            boss_x += boss_speed * boss_direction
            if boss_x <= 0 or boss_x >= WIDTH - 120:
                boss_direction *= -1
            screen.blit(boss_img, (boss_x, boss_y))

            if current_ticks - last_shot > shot_delay:
                bullets.append(pygame.Rect(boss_x + 45, boss_y + 80, 30, 30))
                last_shot = current_ticks

            for b in bullets[:]:
                b.y += speed
                screen.blit(obs3_img, (b.x, b.y))
                if player_rect.colliderect(b):
                    collision = True
                    break
                if b.y > HEIGHT:
                    bullets.remove(b)
                    level_score += 10
                    pass_sound.play()

        # XỬ LÝ KHI MẤT MẠNG
        if collision:
            lose_life_sound.play()
            lives -= 1
            if lives > 0:
                show_message = f"OH NO!"
                message_time = current_ticks
                level = max(1, level - 1)  # Quay lại màn trước
                reset_level_stats()
            else:
                game_over = True
                game_over_sound.play()
                pygame.mixer.music.stop()

        # Kiểm tra qua màn
        if level_score >= target:
            if level < 3:
                show_message = "NEXT LEVEL!"
                next_level_sound.play()
                message_time = current_ticks
                level += 1
                reset_level_stats()
            else:
                win = True
                win_sound.play()
                pygame.mixer.music.stop()

    # ====== UI HIỂN THỊ ======
    screen.blit(player_img, (player_x, player_y))
    
    score_txt = font.render(f"Score: {level_score}", True, (255,255,255))
    level_txt = font.render(f"Level: {level}", True, (255,255,0))
    screen.blit(score_txt, (10, 10))
    screen.blit(level_txt, (10, 40))

    # VẼ MẠNG SỐNG BẰNG HÌNH ẢNH SAO
    for i in range(lives):
        # Mỗi ngôi sao cách nhau 35 pixel, vẽ ở góc trên bên phải
        screen.blit(star_img, (WIDTH - 40 - (i * 35), 15))

    if show_message:
        draw_center_text(show_message, (255, 255, 0))
        if current_ticks - message_time > message_duration:
            show_message = ""

    if game_over:
        draw_center_text("GAME OVER", (255, 0, 0))

    if win:
        draw_center_text("VICTORY!", (0, 255, 0))

    pygame.display.update()

pygame.quit()