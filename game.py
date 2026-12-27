import base64, datetime, io, json, os, random, sys, time
from array import array
import pygame

pygame.mixer.pre_init(22050, -16, 1, 512, allowedchanges=0)
pygame.init()
W, H, GROUND = 800, 600, 500
VERSION = "v2.0"
ICON = "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAA4klEQVR42u3bwQ3CMAxA0YI6QtkBdijbMBbbwA6wA90BLnBBoolQW4jzfM6h+f6JHaVpGlF3rFIDtl1/L3mC1+E8Osc1A4JmPtcEBkTPfMoEBuRm/nIYiprY7thlmVC9AW1qQGmZf//ulAnVGwAAAACoAovUXQYAAEDsPWD2zu52+m5v2uwZAAAAAAAAAAAAAFB0J5jq6BgAAAAAAPDLKvCvN0huhiwBAAAAAAAAAABg6k5wqdvguTtMSwAAAABQBSKd/xkwtQGveh/tb3EGPMOLEQZ8CK/GajcgiglejgoxGg8f8TT9JXeSwAAAAABJRU5ErkJggg=="
try:
    pygame.display.set_icon(pygame.image.load(io.BytesIO(base64.b64decode(ICON)), "icon.png"))
except Exception:
    pass
screen = pygame.display.set_mode((W, H), pygame.SCALED)
pygame.display.set_caption("Velocity Dash")
clock = pygame.time.Clock()
big = pygame.font.SysFont("Arial", 48, True)
font = pygame.font.SysFont("Arial", 28, True)
small = pygame.font.SysFont("Arial", 20)
BLUE, GREY, GREEN = (70, 130, 180), (90, 100, 120), (60, 160, 90)
WHITE, BLACK, INK = (255, 255, 255), (0, 0, 0), (40, 20, 60)
LEVELS, GOAL = 15, 10  # 15 уровней, по 10 очков на каждом

SAVE = os.path.join(os.getenv("APPDATA") or os.path.expanduser("~"), "velocity_dash.json")
DEFAULT = {"sound": True, "full": False, "hard": False, "best": 0, "coins": 0,
           "owned": [0], "skin": 0, "stats": {}, "ach": [], "day": {}}
try:
    with open(SAVE) as f:
        saved = json.load(f)
except (OSError, ValueError):
    saved = {}
cfg = {**json.loads(json.dumps(DEFAULT)), **saved}

def save():
    try:
        with open(SAVE, "w") as f:
            json.dump(cfg, f)
    except OSError:
        pass

def beep(freq, ms):
    n = 22050 * ms // 1000
    data = array("h", (int(5000 * (1 - i / n)) * (1 if (i * freq * 2 // 22050) % 2 else -1) for i in range(n)))
    return pygame.mixer.Sound(buffer=data.tobytes())

sounds = {}
if pygame.mixer.get_init():
    sounds = {"score": beep(660, 80), "bonus": beep(990, 150), "die": beep(150, 350)}

def make_music():  # 4 секунды: бочка дважды в секунду и бас
    data = array("h")
    for n in range(8):
        freq = (55, 55, 65, 65, 73, 73, 49, 49)[n]
        for i in range(11025):
            t = i / 22050
            kick = 5000 * max(0, 1 - t / 0.12) * (1 if int((120 - 500 * t) * t * 2) % 2 == 0 else -1)
            bass = 1500 * (1 - t / 0.5) * (1 if int(t * freq * 4) % 2 else -1)
            data.append(int(kick + bass))
    return pygame.mixer.Sound(buffer=data.tobytes())

music = make_music() if pygame.mixer.get_init() else None
music_on = False

def set_music(on):
    global music_on
    on = bool(on and cfg["sound"] and music)
    if on != music_on:
        music_on = on
        music.play(-1) if on else music.stop()

def play(name):
    if cfg["sound"] and name in sounds:
        sounds[name].play()

def text(s, f, color, y, x=W // 2):
    img = f.render(s, True, color)
    screen.blit(img, img.get_rect(center=(x, y)))

def button(rect, label, color=BLUE, f=font):
    pygame.draw.rect(screen, color, rect, border_radius=10)
    text(label, f, WHITE, rect.centery, rect.centerx)

clouds = [[100, 80, 40], [350, 120, 30], [600, 60, 50]]
# Локации: небо, горы, земля, трава
THEMES = [((135, 206, 235), (70, 130, 180), (139, 69, 19), (34, 139, 34)),   # день
          ((20, 24, 60), (50, 50, 100), (45, 35, 55), (90, 70, 160)),        # ночь
          ((5, 5, 15), (70, 40, 90), (80, 80, 90), (150, 150, 165))]         # космос
STARS = [(random.randrange(W), random.randrange(GROUND - 120)) for _ in range(70)]

def background(theme=0):
    sky, hills, ground, grass = THEMES[theme]
    pulse = max(0, 1 - (time.time() % 0.5) * 4)  # вспышка в такт
    screen.fill(sky)
    if theme == 0:
        for c in clouds:
            c[0] -= 0.5
            if c[0] < -80:
                c[0] = W + 50
            for dx, k in ((0, 0.8), (c[2] * 0.6, 1), (c[2] * 1.3, 0.7)):
                pygame.draw.circle(screen, (240, 248, 255), (int(c[0] + dx), c[1]), int(c[2] * k))
    else:
        for k, star in enumerate(STARS):
            pygame.draw.circle(screen, WHITE, star, 1 + int(pulse * 2) if k % 3 == 0 else 1)
        color = (240, 240, 200) if theme == 1 else (230, 120, 80)
        pygame.draw.circle(screen, color, (660, 90), int(35 + pulse * 5))
    for pts in (((0, 500), (150, 350), (300, 500)), ((250, 500), (450, 320), (650, 500)), ((550, 500), (700, 380), (850, 500))):
        pygame.draw.polygon(screen, hills, pts)
    pygame.draw.rect(screen, ground, (0, GROUND, W, H - GROUND))
    pygame.draw.rect(screen, grass, (0, GROUND, W, 15 + int(pulse * 4)))

# Скины: название, цвет, цена, лицо, эффект следа
SKINS = [("Рыжий", (255, 120, 40), 0, 0, False), ("Мятный", (60, 220, 170), 15, 1, False),
         ("Фиолетовый", (150, 90, 230), 30, 2, False), ("Золотой", (255, 205, 40), 60, 3, False),
         ("Синий", (60, 120, 255), 40, 7, False), ("Розовый", (255, 110, 180), 45, 5, False),
         ("Белый", (235, 235, 240), 50, 6, False), ("Чёрный", (70, 70, 85), 55, 2, False),
         ("Лаймовый", (150, 230, 60), 80, 1, False), ("Красный", (220, 40, 50), 90, 5, False),
         ("Кибер", (0, 220, 255), 100, 7, False), ("Призрак", (200, 230, 255), 150, 4, True)]
PAGE_SIZE = 4

def draw_cube(p, skin):
    _, color, _, face, _ = SKINS[skin]
    x, y = p.x, p.y
    pygame.draw.rect(screen, color, p, border_radius=5)
    pygame.draw.rect(screen, INK, p, 3, border_radius=5)
    if face == 0:  # визор
        pygame.draw.rect(screen, INK, (x + 8, y + 7, 22, 10))
        pygame.draw.rect(screen, WHITE, (x + 20, y + 9, 7, 5))
        pygame.draw.line(screen, INK, (x + 6, y + 23), (x + 18, y + 23), 3)
    elif face == 1:  # очки
        for dx in (9, 21):
            pygame.draw.circle(screen, INK, (x + dx, y + 12), 6, 2)
        pygame.draw.arc(screen, INK, (x + 8, y + 14, 16, 11), 3.4, 6.0, 2)
    elif face == 2:  # циклоп
        pygame.draw.circle(screen, WHITE, (x + 17, y + 12), 8)
        pygame.draw.circle(screen, INK, (x + 20, y + 12), 4)
        pygame.draw.line(screen, INK, (x + 9, y + 23), (x + 22, y + 23), 3)
    elif face == 3:  # корона
        pts = [(5, 13), (5, 3), (10, 8), (15, 2), (20, 8), (25, 3), (25, 13)]
        pygame.draw.polygon(screen, INK, [(x + px, y + py) for px, py in pts])
        pygame.draw.line(screen, INK, (x + 8, y + 21), (x + 22, y + 21), 4)
    elif face == 4:  # смайлик
        pygame.draw.circle(screen, INK, (x + 10, y + 11), 2)
        pygame.draw.circle(screen, INK, (x + 20, y + 11), 2)
        pygame.draw.arc(screen, INK, (x + 7, y + 12, 16, 10), 3.3, 6.1, 2)
    elif face == 5:  # рожки
        pygame.draw.polygon(screen, INK, [(x + 4, y + 6), (x + 9, y - 2), (x + 11, y + 6)])
        pygame.draw.polygon(screen, INK, [(x + 19, y + 6), (x + 21, y - 2), (x + 26, y + 6)])
        pygame.draw.rect(screen, INK, (x + 8, y + 10, 4, 5))
        pygame.draw.rect(screen, INK, (x + 18, y + 10, 4, 5))
    elif face == 6:  # кошачьи ушки
        pygame.draw.polygon(screen, INK, [(x + 4, y + 8), (x + 7, y - 1), (x + 13, y + 4)])
        pygame.draw.polygon(screen, INK, [(x + 26, y + 8), (x + 23, y - 1), (x + 17, y + 4)])
        pygame.draw.circle(screen, INK, (x + 10, y + 13), 2)
        pygame.draw.circle(screen, INK, (x + 20, y + 13), 2)
        pygame.draw.line(screen, INK, (x + 8, y + 22), (x + 22, y + 22), 2)
    else:  # антенна и квадратные глаза
        pygame.draw.line(screen, INK, (x + 15, y), (x + 15, y - 6), 2)
        pygame.draw.circle(screen, INK, (x + 15, y - 7), 2)
        pygame.draw.rect(screen, INK, (x + 7, y + 9, 5, 5))
        pygame.draw.rect(screen, INK, (x + 18, y + 9, 5, 5))

# Статистика, задания и достижения
def today():
    return datetime.date.today().isoformat()

def day():
    d = cfg.get("day") or {}
    if d.get("date") != today():
        d = {"date": today(), "runs": 0, "coins": 0, "risk": 0, "clean": 0,
             "best": 0, "dbest": 0, "claimed": []}
        cfg["day"] = d
    return d

def bump(key, n=1):
    cfg["stats"][key] = cfg["stats"].get(key, 0) + n
    if key in ("runs", "coins", "risk", "clean"):
        d = day()
        d[key] = d.get(key, 0) + n

# (ключ, название, цель, награда) — каждый день выбираются 3 штуки
TASK_POOL = [("coins", "Собери 15 монет", 15, 10), ("risk", "Набери 8 очков за риск", 8, 10),
             ("runs", "Сыграй 3 забега", 3, 10), ("clean", "Пройди уровень без щита", 1, 15),
             ("best", "Набери 25 очков в одном забеге", 25, 15)]

def day_tasks():
    return random.Random(int(today().replace("-", ""))).sample(TASK_POOL, 3)

# (ключ, название, статистика, цель, награда)
ACHIEVEMENTS = [("first", "Пройти первый уровень", "levels", 1, 5),
                ("all", "Пройти все 15 уровней", "levels", 15, 50),
                ("coins", "Собрать 100 монет всего", "coins", 100, 20),
                ("risk", "Набрать 50 очков за риск всего", "risk", 50, 25),
                ("clean", "Пройти 5 уровней без щита", "clean", 5, 20),
                ("endless", "30 очков в бесконечном режиме", "endless", 30, 20),
                ("daily", "Сыграть ежедневный режим", "daily", 1, 10)]

def check_ach():
    got = []
    for key, title, stat_key, goal, reward in ACHIEVEMENTS:
        if key not in cfg["ach"] and cfg["stats"].get(stat_key, 0) >= goal:
            cfg["ach"].append(key)
            cfg["coins"] += reward
            got.append(f"{title} (+{reward})")
    return got

class Run:
    def __init__(self, level=1, endless=False, daily=False):
        self.level, self.daily = level, daily
        self.endless = endless or daily
        self.rng = random.Random(int(today().replace("-", ""))) if daily else random.Random()
        self.player = pygame.Rect(100, 250, 30, 30)
        self.walls, self.items, self.trail = [], [], []
        self.score = self.spawned = 0
        self.combo = self.coins = self.risks = 0
        self.used_shield = False
        self.message = ""
        self.boost = self.slow = self.flash = 0
        self.shield = False
        self.state = "play"
        self.paused, self.p0 = False, 0

    def theme(self):
        return (self.score // 10) % 3 if self.endless else (self.level - 1) // 5  # 1-5 день, 6-10 ночь, 11-15 космос

    def toggle_pause(self):
        if self.paused:  # таймеры эффектов не должны утекать во время паузы
            dt = time.time() - self.p0
            for name in ("boost", "slow", "flash"):
                if getattr(self, name) > self.p0:
                    setattr(self, name, getattr(self, name) + dt)
            self.paused = False
        else:
            self.paused, self.p0 = True, time.time()

    def record(self):
        d = day()
        d["best"] = max(d.get("best", 0), self.score)
        if self.daily:
            d["dbest"] = max(d.get("dbest", 0), self.score)
        if self.endless and not self.daily:
            cfg["best"] = max(cfg["best"], self.score)
        if self.endless:
            cfg["stats"]["endless"] = max(cfg["stats"].get("endless", 0), self.score)

    def speed(self):
        s = 3.5 + 0.25 * (self.level - 1)
        if self.endless:
            s += min(self.score * 0.08, 4)
        if time.time() < self.boost:
            s += 3  # ускорение действует и вперёд
        s += 1 if cfg["hard"] else 0
        return s * 0.65 if time.time() < self.slow else s

    def spawn(self):
        r = self.rng
        gap = max(125, 165 - 3 * self.level) - (30 if cfg["hard"] else 0)
        top = r.randint(50, GROUND - gap - 50)
        self.spawned += 1
        self.walls.append({"x": float(W), "top": top, "gap": gap, "passed": False, "broken": False, "near": False})
        if self.spawned % 5 == 0:  # бонус в дырке каждой 5-й стены
            kind = r.choices(("boost", "shield", "slow"), (4, 4, 2))[0]
            self.items.append({"x": W + 8.0, "y": top + gap // 2 - 12, "kind": kind})
        else:  # монетка в остальных стенах
            self.items.append({"x": W + 8.0, "y": top + r.randint(10, gap - 34), "kind": "coin"})

    def update(self, keys):
        now = time.time()
        step = round(5 + 0.15 * self.level)
        if now < self.boost:
            step = round(9 + 0.15 * self.level)
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.player.y -= step
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.player.y += step
        self.player.clamp_ip((0, 0, W, GROUND))
        v = self.speed()
        if not self.walls or self.walls[-1]["x"] < W - 280:
            self.spawn()
        for i in self.items[:]:
            i["x"] -= v
            if self.player.colliderect((i["x"], i["y"], 24, 24)):
                if i["kind"] == "coin":
                    cfg["coins"] += 1
                    self.coins += 1
                    bump("coins")
                elif i["kind"] == "boost":
                    self.boost, self.slow = now + 3.5, 0
                elif i["kind"] == "slow":
                    self.slow, self.boost = now + 4, 0
                else:
                    self.shield = True
                play("score" if i["kind"] == "coin" else "bonus")
                self.items.remove(i)
            elif i["x"] < -30:
                self.items.remove(i)
        for w in self.walls[:]:
            w["x"] -= v
            x, top, bottom = w["x"], w["top"], w["top"] + w["gap"]
            hit = self.player.colliderect((x, 0, 40, top)) or self.player.colliderect((x, bottom, 40, GROUND - bottom))
            if hit and not w["broken"]:
                if self.shield:  # щит ломает одну стену и пропадает
                    self.shield = False
                    w["broken"] = True
                    self.used_shield = True
                    self.combo = 0
                    play("bonus")
                else:
                    self.state = "over"
                    play("die")
            p = self.player
            if x < p.right and x + 40 > p.left and min(p.top - top, bottom - p.bottom) <= 10:
                w["near"] = True
            if self.state == "play" and not w["passed"] and x + 40 < p.x:
                w["passed"] = True
                if w["near"] and not w["broken"]:  # комбо: +1, +2, +3
                    self.combo = min(self.combo + 1, 3)
                    self.score += self.combo
                    self.risks += 1
                    bump("risk")
                    self.message, self.flash = f"РИСК x{self.combo}! +{self.combo}", now + 0.8
                else:
                    self.combo = 0
                self.score += 1
                play("score")
                self.record()
                if not self.endless and self.score >= GOAL:
                    self.state = "win"
                    bump("levels")
                    if not self.used_shield:
                        bump("clean")
            if x < -40:
                self.walls.remove(w)
        got = check_ach()
        if got:
            self.message, self.flash = "Достижение: " + got[0], now + 2.5
            save()
        if self.state != "play":
            save()

    def draw(self):
        now = time.time()
        for w in self.walls:
            bottom = w["top"] + w["gap"]
            for r in ((w["x"], 0, 40, w["top"]), (w["x"], bottom, 40, GROUND - bottom)):
                if not w["broken"]:
                    pygame.draw.rect(screen, (100, 110, 120), r)
                pygame.draw.rect(screen, (50, 60, 70), r, 3)
        for i in self.items:
            x, y = int(i["x"]) + 12, i["y"] + 12
            if i["kind"] == "coin":
                pygame.draw.circle(screen, (255, 215, 0), (x, y), 11)
                pygame.draw.circle(screen, (170, 120, 0), (x, y), 11, 3)
            elif i["kind"] == "slow":  # часы
                pygame.draw.circle(screen, WHITE, (x, y), 14)
                pygame.draw.circle(screen, (90, 60, 200), (x, y), 14, 3)
                pygame.draw.lines(screen, (90, 60, 200), False, [(x, y - 9), (x, y), (x + 7, y)], 3)
            elif i["kind"] == "boost":  # двойные стрелки с пульсацией
                k = 1 + 0.12 * ((now * 4) % 1)
                for dx in (-9, 7):
                    pts = [(x + int((dx + px) * k), y + int(py * k))
                           for px, py in ((-7, -18), (9, 0), (-7, 18), (-2, 0))]
                    pygame.draw.polygon(screen, (255, 60, 160), pts)
                    pygame.draw.polygon(screen, WHITE, pts, 2)
            else:
                pygame.draw.circle(screen, (0, 191, 255), (x, y), 12)
                text("+", small, BLACK, y - 1, x)
        p = self.player
        if now < self.boost:  # след при ускорении
            for i in range(1, 4):
                pygame.draw.rect(screen, (255, 200, 120), (p.x - i * 18, p.y + i * 3, 14, 30 - i * 6))
        if SKINS[cfg["skin"]][4] and not self.paused:  # эффект следа у скина «Призрак»
            self.trail = (self.trail + [p.center])[-12:]
        for n, (tx, ty) in enumerate(self.trail):
            pygame.draw.circle(screen, (190, 225, 255), (tx, ty), 3 + n // 3)
        draw_cube(p, cfg["skin"])
        if now < self.flash:
            text(self.message, font, (255, 80, 60), 60)
        if self.shield:
            pygame.draw.rect(screen, (0, 191, 255), self.player.inflate(12, 12), 3, border_radius=8)
        dark = WHITE if self.theme() else BLACK
        if self.daily:
            goal = f"Рекорд дня: {day()['dbest']}"
        elif self.endless:
            goal = f"Рекорд: {cfg['best']}"
        else:
            goal = f"Уровень: {self.level} из {LEVELS}"
        text(f"Счёт: {self.score}{'' if self.endless else '/' + str(GOAL)}   {goal}", small, dark, 20, 160)
        text(f"Монеты: {cfg['coins']}", small, dark, 20, 700)
        effects = [(name, end - now, color) for name, end, color in
                   (("Ускорение", self.boost, (255, 60, 160)), ("Замедление", self.slow, (90, 60, 200)))
                   if end > now]
        if self.shield:
            effects.append(("Щит: 1 удар", None, (0, 120, 200)))
        for k, (name, left, color) in enumerate(effects):
            box = pygame.Rect(W // 2 - 105, 85 + k * 36, 210, 30)
            pygame.draw.rect(screen, color, box, border_radius=8)
            label = name if left is None else f"{name}: {left:.1f} с"
            text(label, small, WHITE, box.y + 15)
        if self.state != "play":
            title = "GAME OVER" if self.state == "over" else (f"УРОВЕНЬ {self.level} ПРОЙДЕН!" if self.level < LEVELS else "ИГРА ПРОЙДЕНА!")
            text(title, big, dark, 240)
            text("ПРОБЕЛ: дальше    Esc: меню", font, dark, 300)

def start(S, endless, daily, level=1):
    S["run"] = Run(level, endless, daily)
    S["mode"] = "game"

# Кнопки: (прямоугольник, подпись, действие, цвет, шрифт)
def B(x, y, w, h, label, act, color=BLUE, f=font):
    return (pygame.Rect(x, y, w, h), label, act, color, f)

def layout(S):
    mode = S["mode"]
    if mode == "menu":
        return [B(330, 230, 140, 140, "", ("go", "play"), None),
                B(60, 220, 240, 55, "Настройки", ("go", "settings")),
                B(60, 290, 240, 55, "Скины", ("go", "skins")),
                B(500, 220, 240, 55, "Задания", ("go", "tasks")),
                B(500, 290, 240, 55, "Достижения", ("go", "ach")),
                B(300, 470, 200, 55, "Выход", ("exit",))]
    if mode == "play":
        return [B(250, 220, 300, 55, "Обычный режим", ("run", False, False)),
                B(250, 290, 300, 55, "Бесконечный режим", ("run", True, False)),
                B(250, 360, 300, 55, "Ежедневный режим", ("run", True, True)),
                B(250, 430, 300, 55, "Назад", ("go", "menu"))]
    if mode == "settings":
        return [B(250, 200, 300, 55, "Звук: " + ("вкл" if cfg["sound"] else "выкл"), ("toggle", "sound")),
                B(250, 270, 300, 55, "Полный экран: " + ("да" if cfg["full"] else "нет"), ("toggle", "full")),
                B(250, 340, 300, 55, "Сложность: " + ("Сложная" if cfg["hard"] else "Обычная"), ("toggle", "hard")),
                B(250, 430, 300, 55, "Назад", ("go", "menu"))]
    if mode == "skins":
        out = []
        for i in range(PAGE_SIZE):
            k = S["page"] * PAGE_SIZE + i
            if k >= len(SKINS):
                break
            name, _, cost, _, _ = SKINS[k]
            status = " (выбран)" if k == cfg["skin"] else "" if k in cfg["owned"] else f": {cost}"
            out.append(B(260, 170 + i * 70, 300, 55, name + status, ("buy", k)))
        out += [B(230, 450, 80, 45, "<", ("page", -1)), B(490, 450, 80, 45, ">", ("page", 1)),
                B(300, 545, 200, 45, "Назад", ("go", "menu"))]
        return out
    if mode == "tasks":
        d = day()
        out = []
        for i, (key, title, goal, reward) in enumerate(day_tasks()):
            prog = min(d.get(key, 0), goal)
            y = 170 + i * 80
            if key in d["claimed"]:
                out.append(B(120, y, 560, 65, f"{title}: получено", None, GREY, small))
            elif prog >= goal:
                out.append(B(120, y, 560, 65, f"{title}: {prog}/{goal}  — забрать +{reward}", ("claim", key), GREEN, small))
            else:
                out.append(B(120, y, 560, 65, f"{title}: {prog}/{goal}  (+{reward})", None, BLUE, small))
        out.append(B(300, 470, 200, 50, "Назад", ("go", "menu")))
        return out
    if mode == "ach":
        out = []
        for i, (key, title, stat_key, goal, reward) in enumerate(ACHIEVEMENTS):
            if key in cfg["ach"]:
                out.append(B(120, 160 + i * 52, 560, 46, f"{title}: получено (+{reward})", None, GREEN, small))
            else:
                v = min(cfg["stats"].get(stat_key, 0), goal)
                out.append(B(120, 160 + i * 52, 560, 46, f"{title}: {v}/{goal}  (+{reward})", None, GREY, small))
        out.append(B(300, 540, 200, 45, "Назад", ("go", "menu")))
        return out
    return []

TITLES = {"menu": "VELOCITY DASH", "play": "РЕЖИМ", "skins": "СКИНЫ", "settings": "НАСТРОЙКИ",
          "tasks": "ЗАДАНИЯ", "ach": "ДОСТИЖЕНИЯ"}

def do(a, S):
    if a is None:
        return True
    k = a[0]
    if k == "go":
        S["mode"], S["page"] = a[1], 0
    elif k == "exit":
        save()
        return False
    elif k == "run":
        bump("runs")
        if a[2]:
            bump("daily")
        start(S, a[1], a[2])
    elif k == "toggle":
        cfg[a[1]] = not cfg[a[1]]
        if a[1] == "full":
            pygame.display.toggle_fullscreen()
        save()
    elif k == "page":
        S["page"] = (S["page"] + a[1]) % 3
    elif k == "buy":
        idx = a[1]
        cost = SKINS[idx][2]
        if idx not in cfg["owned"] and cfg["coins"] >= cost:
            cfg["coins"] -= cost
            cfg["owned"].append(idx)
            play("bonus")
        if idx in cfg["owned"]:
            cfg["skin"] = idx
        save()
    elif k == "claim":
        d = day()
        for key, title, goal, reward in day_tasks():
            if key == a[1] and d.get(key, 0) >= goal and key not in d["claimed"]:
                d["claimed"].append(key)
                cfg["coins"] += reward
                play("bonus")
                save()
    return True

def draw_pause():
    ov = pygame.Surface((W, H), pygame.SRCALPHA)
    ov.fill((0, 0, 0, 140))
    screen.blit(ov, (0, 0))
    text("ПАУЗА", big, WHITE, 260)
    text("P: продолжить    Esc: меню", font, WHITE, 320)

def main():
    S = {"mode": "menu", "run": None, "page": 0}
    if cfg["full"]:
        pygame.display.toggle_fullscreen()
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                save()
                return
            run = S["run"]
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                save()
                S["mode"] = "menu"
            elif e.type == pygame.KEYDOWN and S["mode"] == "game" and e.key == pygame.K_p and run.state == "play":
                run.toggle_pause()
            elif e.type == pygame.KEYDOWN and S["mode"] == "game" and e.key == pygame.K_SPACE \
                    and run.state != "play" and not run.paused:
                if run.daily:
                    start(S, True, True)
                else:
                    level = (run.level % LEVELS + 1 if run.level < LEVELS else 1) if run.state == "win" else run.level
                    start(S, run.endless, False, level)
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and S["mode"] != "game":
                for rect, label, act, color, f in layout(S):
                    if rect.collidepoint(e.pos):
                        if not do(act, S):
                            save()
                            return
                        break
        keys = pygame.key.get_pressed()
        mode, run = S["mode"], S["run"]
        set_music(mode == "game" and run.state == "play" and not run.paused)
        if mode == "game":
            if run.state == "play" and not run.paused:
                run.update(keys)
            background(run.theme())
            run.draw()
            if run.paused:
                draw_pause()
        else:
            background(0)
            text(TITLES[mode], big, BLACK, 110)
            if mode == "menu":
                pygame.draw.circle(screen, (76, 175, 80), (400, 300), 70)  # зелёная кнопка «Начать»
                pygame.draw.polygon(screen, WHITE, [(370, 262), (370, 338), (436, 300)])
                text("НАЧАТЬ", small, BLACK, 385)
                text(VERSION, small, (95, 155, 190), 18, 32)
                text("Управление: W/S или стрелки, P: пауза, Esc: меню", small, WHITE, 550)
                text("Задания обновляются каждый день", small, WHITE, 575)
            elif mode in ("skins", "tasks", "ach"):
                text(f"Монеты: {cfg['coins']}", font, BLACK, 140)
            if mode == "skins":
                text(f"Страница {S['page'] + 1} из 3", small, BLACK, 520)
            if mode == "tasks":
                text("Новые задания появятся в полночь", small, BLACK, 440)
            for rect, label, act, color, f in layout(S):
                if color is None:
                    continue
                button(rect, label, color, f)
                if mode == "skins" and act and act[0] == "buy":
                    draw_cube(pygame.Rect(rect.x - 45, rect.y + 12, 30, 30), act[1])
        pygame.display.flip()
        clock.tick(60)

main()
pygame.quit()
sys.exit()
