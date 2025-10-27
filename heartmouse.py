
import pygame
import random
import math
import threading
import sys

# --- İşletim Sistemi Bağımlılıkları (Windows için Gerekli) ---
try:
    import win32api
    import win32con
    import win32gui
    WINDOWS = True
except ImportError:
    WINDOWS = False

# Fare tıklamalarını tüm sistemde dinlemek için
try:
    from pynput import mouse
    PYNPUT_AVAILABLE = True
except ImportError:
    PYNPUT_AVAILABLE = False

# --- Genel Ayarlar ve DPI Hesaplama ---
if WINDOWS:
    # Tam ekran çözünürlüğünü al
    WIDTH = win32api.GetSystemMetrics(0)
    HEIGHT = win32api.GetSystemMetrics(1)
    
    # DPI Ölçekleme Faktörünü Hesapla
    try:
        raw_dpi = win32api.GetSystemDpiForProcess()
    except:
        raw_dpi = 96
    DPI_SCALE_FACTOR = raw_dpi / 96.0
    print(f"DPI Ölçekleme Faktörü: {DPI_SCALE_FACTOR:.2f}")
else:
    WIDTH = 800
    HEIGHT = 600
    DPI_SCALE_FACTOR = 1.0

FPS = 60
TRANSPARENCY_KEY = (1, 1, 1)  # Şeffaflık için renk anahtarı

# --- Pygame Başlatma ---
pygame.init()

# --- Pygame Penceresini Ayarla ---
if WINDOWS:
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.NOFRAME)
    pygame.display.set_caption("Global Kalp Efekti")
    
    hwnd = pygame.display.get_wm_info()["window"]
    
    # Pencere stilini ayarla (şeffaf, tıklama geçişli, üstte)
    ex_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
    new_style = ex_style | win32con.WS_EX_LAYERED | win32con.WS_EX_TRANSPARENT | win32con.WS_EX_TOPMOST
    win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, new_style)
    
    # Şeffaflık anahtarını ayarla
    color_key_int = win32api.RGB(*TRANSPARENCY_KEY)
    try:
        win32gui.SetLayeredWindowAttributes(hwnd, color_key_int, 0, win32con.LWA_COLORKEY)
    except Exception as e:
        print(f"SetLayeredWindowAttributes hatası: {e}")
    
    # Pencereyi tam ekran konumlandır
    win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, WIDTH, HEIGHT, 0)
else:
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Kalpler Saçılıyor")

clock = pygame.time.Clock()

# --- Kalp Çizimi (Matematiksel Formül) ---
def heart_points(scale=10, offset=(0, 0), detail=100):
    points = []
    ox, oy = offset
    for i in range(detail):
        t = i / detail * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        points.append((ox + x * scale, oy - y * scale))
    return points

# --- Kalp Parçacık Sınıfı ---
class HeartParticle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(100, 300)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.uniform(1.0, 2.5)
        self.age = 0
        self.size = random.randint(8, 20)
        self.color = random.choice([
            (255, 105, 180),  # hot pink
            (255, 182, 193),  # light pink
            (255, 20, 147),   # deep pink
            (255, 128, 170),  # rose
        ])

    def update(self, dt):
        self.vy += 200 * dt  # Yerçekimi etkisi
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.age += dt

    def draw(self, surface):
        alpha = max(0, int(255 * (1 - self.age / self.life)))
        if alpha <= 0:
            return
        
        s_size = self.size * 4
        s = pygame.Surface((s_size, s_size), pygame.SRCALPHA)
        pts = heart_points(scale=self.size / 10, offset=(s_size // 2, s_size // 2), detail=60)
        color_with_alpha = (*self.color, alpha)
        pygame.draw.polygon(s, color_with_alpha, pts)
        surface.blit(s, (self.x - s_size // 2, self.y - s_size // 2))

    def alive(self):
        return self.age < self.life

# --- Parçacık Yöneticisi ve Global Tıklama ---
particles = []
global_click_event = []

def create_hearts(x, y):
    """Tıklanan yerde kalp parçacıkları oluşturur."""
    for _ in range(random.randint(15, 30)):
        particles.append(HeartParticle(x, y))

def on_click(x, y, button, pressed):
    """Global fare tıklama dinleyicisi."""
    if pressed and button == mouse.Button.left:
        # DPI ölçeklemesini doğru şekilde uygula
        if WINDOWS and DPI_SCALE_FACTOR != 1.0:
            mx = int(x / DPI_SCALE_FACTOR)
            my = int(y / DPI_SCALE_FACTOR)
        else:
            mx = x
            my = y
        global_click_event.append((mx, my))

def run_mouse_listener():
    """Fare dinleyicisini ayrı bir thread'de başlatır."""
    if PYNPUT_AVAILABLE:
        print("Global Fare Dinleyicisi Başlatıldı. Kapatmak için ESC tuşuna basın.")
        try:
            with mouse.Listener(on_click=on_click) as listener:
                listener.join()
        except Exception as e:
            print(f"Fare dinleyicisi hatası: {e}")

if PYNPUT_AVAILABLE:
    mouse_thread = threading.Thread(target=run_mouse_listener, daemon=True)
    mouse_thread.start()

# --- Pygame Ana Döngüsü ---
running = True
while running:
    dt = clock.tick(FPS) / 1000.0

    # Olayları işle
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    # Global tıklama olaylarını işle
    while global_click_event:
        mx, my = global_click_event.pop(0)
        create_hearts(mx, my)

    # Parçacıkları güncelle
    i = 0
    while i < len(particles):
        p = particles[i]
        p.update(dt)
        if not p.alive():
            particles.pop(i)
        else:
            i += 1

    # Çizim
    screen.fill(TRANSPARENCY_KEY)
    for p in particles:
        p.draw(screen)
    pygame.display.flip()

# --- Kapatma ---
pygame.quit()
sys.exit() 