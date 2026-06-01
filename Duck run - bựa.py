# ========== TRUY CẬP VÀO THƯ VIỆN ========== 
import pygame   # thư viện làm game
import random   # thư viện tạo số ngẫu nhiên
# ========== KHỞI TẠO ========== 
pygame.init()       # pygame
pygame.mixer.init() # mixer_âm thanh

# ========== CẤU HÌNH GAME ========== 
WIDTH, HEIGHT = 500, 600                                # Kích thước cửa sổ game
screen = pygame.display.set_mode((WIDTH, HEIGHT))       # Thiết lập cửa sổ game
pygame.display.set_caption("Duck Run - 3 Lives System") # Tiêu đề cửa sổ game

clock = pygame.time.Clock()             # Đồng hồ để kiểm soát FPS
font = pygame.font.SysFont(None, 36)    # Tạo font chữ cho điểm số và thông tin game
big_font = pygame.font.SysFont(None, 48)# Tạo font chữ lớn hơn cho thông báo

# ========== TẢI ẢNH ========== 
def load_img(path, size):                                           # Hàm tải ảnh
    try:                                                            # Chạy thử
        return pygame.transform.scale(pygame.image.load(path), size)# Tải ảnh và đổi kích thước
    except:                                                         # Nếu lỗi
        surf = pygame.Surface(size)                                 # Tạo ảnh màu xám thay thế  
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

# ========== TẢI ÂM THANH ==========
bg_music = "D:\\Python 2\\Buổi 8_Game project\\Âm thanh game\\1.Nhạc nền.mp3"
next_level_sound = pygame.mixer.Sound("D:\\Python 2\\Buổi 8_Game project\\Âm thanh game\\Bạn thì kinh rồi.mp3")
lose_life_sound = pygame.mixer.Sound("D:\\Python 2\\Buổi 8_Game project\\Âm thanh game\\sao mà đỡ được.mp3")
win_sound = pygame.mixer.Sound("D:\\Python 2\\Buổi 8_Game project\\Âm thanh game\\5.Chiến thắng.mp3")
game_over_sound = pygame.mixer.Sound("D:\\Python 2\\Buổi 8_Game project\\Âm thanh game\\cút ra ngoài.mp3")

pygame.mixer.music.load(bg_music)   #Tải nhạc nền
pygame.mixer.music.set_volume(0.5)  # Điều chỉnh âm lượng (0.0 đến 1.0)
pygame.mixer.music.play(-1)         # Phát nhạc nền liên tục (-1 là lặp lại vô hạn)

# ========== NGƯỜI CHƠI ========== 
player_x = WIDTH // 2   # Vị trí ban đầu
player_y = HEIGHT - 100
player_speed = 7        # Tốc độ di chuyển

# ========== BOSS & ĐẠN ========== 
boss_x = WIDTH // 2     # Vị trí ban đầu
boss_y = 50
boss_speed = 4          # Tốc độ di chuyển
boss_direction = 1
bullets = []            # Danh sách chứa đạn
last_shot = 0           # Thời điểm bắn viên đạn cuối cùng
shot_delay = 400        # Thời gian giữa các lần bắn (ms)

# ========== BIẾN & TRẠNG THÁI ========== 
level = 1           
level_score = 0
lives = 3
running = True      # Biến kiểm soát vòng lặp chính của game
game_over = False   # Trạng thái game over
win = False         # Trạng thái chiến thắng
waiting = True      # Trạng thái chờ bắt đầu game
obstacle = None     # Trạng thái chướng ngại vật

# ========== THÔNG BÁO ==========
show_message = ""           # Biến chứa thông báo 
message_time = 0            # Thời điểm hiển thị thông báo
message_duration = 1500     # Thời gian hiển thị thông báo (ms)

# ========== HÀM ==========
# Hàm tạo chướng ngại vật
def create_obstacle(size):
    x = random.randint(0, WIDTH - size)     # Tạo vị trí x_ngẫu nhiên, không vượt ra ngoài
    return pygame.Rect(x, -size, size, size)# Trả về HCN để kiểm tra va chạm

# Hàm vẽ text ở giữa màn hình
def draw_center_text(text, color=(255, 0, 0),y_offset=0):               # Với màu đỏ, y_offset điều chỉnh vị trí y
    render = big_font.render(text, True, color)                         # Tạo surface chứa text với màu sắc và font đã định nghĩa
    rect = render.get_rect(center=(WIDTH//2, (HEIGHT//2) + y_offset))   # Lấy rect của surface và đặt tâm ở giữa màn hình
    screen.blit(render, rect)                                           # Vẽ text lên màn hình

# Hàm reset dữ liệu màn chơi
def reset_level_stats():                                # Khi qua màn hoặc mất mạng
    global obstacle, level_score, bullets, player_x     # Reset chướng ngại vật, điểm số, đạn và vị trí người chơi
    obstacle = None                                     # Xóa chướng ngại vật cũ
    level_score = 0                                     # Reset điểm số về 0
    bullets = []                                        # Xóa đạn cũ
    player_x = WIDTH // 2                               # Đặt lại vị trí người chơi

# Hàm vẽ màn hình chờ bắt đầu game
def draw_start_screen():                                        # Vẽ nền và thông báo bắt đầu game
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)  # Tạo surface trong suốt để làm lớp phủ tối
    overlay.fill((50, 70, 90, 180))                             # Màu xanh đậm với độ trong suốt (180/255)
    screen.blit(bg1, (0, 0))                                    # Vẽ nền level 1 phía dưới lớp phủ
    screen.blit(overlay, (0, 0))                                # Vẽ lớp phủ lên trên nền để làm mờ
    
    draw_center_text("DUCK RUN", (255, 255, 255), -50)          # Vẽ tiêu đề game ở giữa màn hình
    draw_center_text(" Play", (255, 255, 0), 50)                # Vẽ thông báo "Play" dưới tiêu đề để hướng dẫn người chơi bắt đầu
    pygame.display.update()                                     # Cập nhật màn hình

# ========== VÒNG LẶP ==========
# Vòng lặp chờ bắt đầu game
while waiting:                                  # Vòng lặp waiting
    draw_start_screen()                         # Vẽ màn hình chờ bắt đầu game
    for event in pygame.event.get():            # Xử lý sự kiện
        if event.type == pygame.QUIT:           # Nếu người chơi đóng cửa sổ
            pygame.quit()                       # Dừng pygame
            exit()                              #Thoát chương trình
        if event.type == pygame.MOUSEBUTTONDOWN:# Click chuột để bắt đầu
            waiting = False

# Vòng lặp chính của game
while running:                              # Vòng lặp chính của game
    clock.tick(60)                          # Giới hạn FPS ở 60
    current_ticks = pygame.time.get_ticks() # Lấy thời gian hiện tại (ms) để quản lý thời gian thông báo và bắn đạn

    # Xử lý sự kiện
    for event in pygame.event.get():    # Duyệt qua tất cả sự kiện
        if event.type == pygame.QUIT:   # Nếu người chơi đóng cửa sổ
            running = False             # Kết thúc vòng lặp chính để thoát game

    # Kiểm tra phím được nhấn
    keys = pygame.key.get_pressed()     # Kiểm tra trạng thái tất cả phím

    # Điều khiển nhân vật
    if not game_over and not win and show_message == "":    # Nếu bắt đầu chơi, không hiển thị thông báo
        if keys[pygame.K_LEFT] and player_x > 0:            # Nếu phím trái được nhấn và người chơi chưa chạm mép trái
            player_x -= player_speed                        # Di chuyển người chơi sang trái
        if keys[pygame.K_RIGHT] and player_x < WIDTH - 90:  # Nếu phím phải được nhấn và người chơi chưa chạm mép phải (WIDTH - kích thước người chơi)
            player_x += player_speed                        # Di chuyển người chơi sang phải    

    # Cấu hình từng màn chơi
    if level == 1:
        bg, obs_img, speed, size, target = bg1, obs1_img, 6, 70, 100 # Màn 1: nền bg1, chướng ngại vật obs1_img, tốc độ 6, kích thước 70, điểm mục tiêu 100
    elif level == 2:
        bg, obs_img, speed, size, target = bg2, obs2_img, 9, 90, 200
    else:
        bg, obs_img, speed, size, target = bg3, obs3_img, 11, 40, 300

    # Vẽ nền
    screen.blit(bg, (0, 0))

    # Xử lý logic va chạm và di chuyển người chơi
    if not game_over and not win and show_message == "":                # Nếu đang chơi và không có thông báo nào hiển thị
        player_rect = pygame.Rect(player_x + 15, player_y + 15, 50, 50) # Tạo rect cho người chơi để kiểm tra va chạm (điều chỉnh vị trí và kích thước để phù hợp với hình ảnh)

        collision = False                      # Biến kiểm tra va chạm, mặc định là False

        # Xử lý va chạm lever 1,2,3
        if level < 3:                                       # Kiểm tra level
            if obstacle is None:                            # Kiểm tra chướng ngại vật
                obstacle = create_obstacle(size)            # Tạo chướng ngại vật
            obstacle.y += speed                             # Vật cản rơi(tăng y)
            screen.blit(obs_img, (obstacle.x, obstacle.y))  # Vẽ chướng ngại vật
            if player_rect.colliderect(obstacle):           # Kiểm tra va chạm
                collision = True                            # Nếu va chạm, collision là True
            if obstacle.y > HEIGHT:                         # Kiểm tra chướng ngại vật ra khỏi màn hình
                level_score += 10                           # Tăng 10 điểm
                obstacle = None                             # Xóa chướng ngại vật cũ 
        # Logic Boss Màn 3
        else:
            boss_x += boss_speed * boss_direction       # Boss di chuyển trên trục x (speed: tốc độ, direction: hướng di chuyển)
            if boss_x <= 0 or boss_x >= WIDTH - 120:    # Kiểm tra boss trạm mép màn hình chưa
                boss_direction *= -1                    # Đổi hướng cho boss
            screen.blit(boss_img, (boss_x, boss_y))     # Vẽ boss nên màn hình

            if current_ticks - last_shot > shot_delay:                          # Boss bắn đạn (tg hiện tại-tg bắn viên trước>tg giữa 2 lần bắn)
                bullets.append(pygame.Rect(boss_x + 45, boss_y + 80, 30, 30))   # Thêm đạn vào danh sách & để đạn xuất hiện giữa boss
                last_shot = current_ticks                                       # Cập nhận lại thời gian bắn đạn

            for b in bullets[:]:                    # Duyệt đạn
                b.y += speed                        # Làm đạn rơi xuống
                screen.blit(obs3_img, (b.x, b.y))   # Vẽ đạn
                if player_rect.colliderect(b):      # Kiểm tra va chạm 
                    collision = True                # Nếu va chạm -> collision : True & dừng vòng lặp
                    break
                if b.y > HEIGHT:                    # Kiểm tra đạn ra khỏi màn hình
                    bullets.remove(b)               # Xóa đạn cũ
                    level_score += 10               # Cộng 10 điểm

        # Xử lý khi mất mạng
        if collision:                           # Kiểm tra va chạm
            lose_life_sound.play()              # Phát âm thanh mất mạng
            lives -= 1                          # Giảm 1 mạng
            if lives > 0:                       # Kiểm tra mạng >0
                show_message = f"OH NO!"        # Thông báo mất mạng
                message_time = current_ticks    # Cập nhật thời gian thông báo
                level = max(1, level - 1)       # Quay lại màn trước (giảm level nhưng không thấp hơn 1) 
                reset_level_stats()             # Reset dữ liệu màn chơi
            else:                               # Nếu hết mạng
                game_over = True                # Game over
                game_over_sound.play()          # Phát âm thanh game over
                pygame.mixer.music.stop()       # Dừng nhạc nền

        # Kiểm tra qua màn
        if level_score >= target:               # Kiểm tra đủ điểm qua màn chưa
            if level < 3:                       # Kiểm tra level<3
                show_message = "NEXT LEVEL!"    #Thông báo qua màn 
                next_level_sound.play()         # Phát âm thanh qua màn
                message_time = current_ticks    # Cập nhật thời gian thông báo
                level += 1                      # Tăng level
                reset_level_stats()             # reset dữ liệu màn chơi
            else:                               # Màn 3
                win = True                      # Chiến thắng
                win_sound.play()                # Phát âm thanh chiến thắng
                pygame.mixer.music.stop()       # Dừng nhạc nền

    # ====== HIỂN THỊ ======
    screen.blit(player_img, (player_x, player_y))                           # Vẽ người chơi theo tọa độ x,y
    score_txt = font.render(f"Score: {level_score}", True, (255,255,255))   # Tạo surface chứa điểm số với màu trắng
    level_txt = font.render(f"Level: {level}", True, (255,255,0))           # Tạo surface chứa level với màu vàng
    screen.blit(score_txt, (10, 10))                                        # Vẽ điểm số ở góc trên bên trái
    screen.blit(level_txt, (10, 40))                                        # Vẽ level dưới điểm số

    # VẼ MẠNG SỐNG BẰNG HÌNH ẢNH SAO
    for i in range(lives):                                  # Vòng lặp từ 0 đến số mạng còn lại (lives)
        screen.blit(star_img, (WIDTH - 40 - (i * 35), 15))  # Mỗi ngôi sao cách nhau 35 pixel, vẽ ở góc trên bên phải

    if show_message:                                        # Nếu có thông báo nào cần hiển thị
        draw_center_text(show_message, (255, 255, 0))       # Vẽ thông báo ở giữa màn hình
        if current_ticks - message_time > message_duration: # Kiểm tra nếu đã hiển thị đủ thời gian
            show_message = ""                               # Xóa thông báo để tiếp tục chơi

    if game_over:                                   
        draw_center_text("GAME OVER", (255, 0, 0))  # Vẽ thông báo "GAME OVER" ở giữa màn hình

    if win:
        draw_center_text("VICTORY!", (0, 255, 0))   # Vẽ thông báo "VICTORY!" ở giữa màn hình

    pygame.display.update()    
pygame.quit()