import tkinter as tk
import random

W, H = 500, 500
CELL = 20
ROWS = H // CELL
COLS = W // CELL
SPEED = 120  # ms between frames

BG       = "#0f0f14"
GRID_COL = "#1a1a22"
HEAD_COL = "#4ade80"
BODY_COL = "#22c55e"
TAIL_COL = "#16a34a"
FOOD_COL = "#f87171"
TEXT_COL = "#ffffff"
DIM_COL  = "#6b7280"

class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Snake")
        self.root.resizable(False, False)
        self.root.configure(bg="#0f0f14")

        # Score bar
        self.top = tk.Frame(root, bg="#1a1a22", height=36)
        self.top.pack(fill="x")
        self.score_var = tk.StringVar(value="Score: 0")
        self.best_var  = tk.StringVar(value="Best: 0")
        tk.Label(self.top, textvariable=self.score_var, bg="#1a1a22",
                 fg=TEXT_COL, font=("Arial", 13, "bold")).pack(side="left", padx=12, pady=6)
        tk.Label(self.top, text="🐍 SNAKE", bg="#1a1a22",
                 fg=HEAD_COL, font=("Arial", 13, "bold")).pack(side="left", expand=True)
        tk.Label(self.top, textvariable=self.best_var, bg="#1a1a22",
                 fg=DIM_COL, font=("Arial", 13)).pack(side="right", padx=12, pady=6)

        self.canvas = tk.Canvas(root, width=W, height=H, bg=BG, highlightthickness=0)
        self.canvas.pack()

        self.best = 0
        self.after_id = None
        self.bind_keys()
        self.new_game()

    def bind_keys(self):
        self.root.bind("<Up>",    lambda e: self.turn(0, -1))
        self.root.bind("<Down>",  lambda e: self.turn(0,  1))
        self.root.bind("<Left>",  lambda e: self.turn(-1, 0))
        self.root.bind("<Right>", lambda e: self.turn( 1, 0))
        self.root.bind("<w>",     lambda e: self.turn(0, -1))
        self.root.bind("<s>",     lambda e: self.turn(0,  1))
        self.root.bind("<a>",     lambda e: self.turn(-1, 0))
        self.root.bind("<d>",     lambda e: self.turn( 1, 0))
        self.root.bind("<Return>",lambda e: self.new_game())
        self.root.bind("<space>", lambda e: self.new_game())

    def new_game(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        cx, cy = COLS // 2, ROWS // 2
        self.snake  = [(cx, cy), (cx-1, cy), (cx-2, cy)]
        self.dx, self.dy = 1, 0
        self.next_dx, self.next_dy = 1, 0
        self.score  = 0
        self.alive  = True
        self.food   = self.place_food()
        self.score_var.set("Score: 0")
        self.tick()

    def turn(self, dx, dy):
        # prevent reversing
        if (dx, dy) != (-self.dx, -self.dy):
            self.next_dx, self.next_dy = dx, dy

    def place_food(self):
        occupied = set(self.snake)
        while True:
            pos = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
            if pos not in occupied:
                return pos

    def tick(self):
        if not self.alive:
            return
        self.dx, self.dy = self.next_dx, self.next_dy
        hx, hy = self.snake[0]
        nx, ny = hx + self.dx, hy + self.dy

        # Wall collision
        if nx < 0 or nx >= COLS or ny < 0 or ny >= ROWS:
            self.game_over(); return

        # Self collision
        if (nx, ny) in self.snake:
            self.game_over(); return

        self.snake.insert(0, (nx, ny))

        if (nx, ny) == self.food:
            self.score += 10
            if self.score > self.best:
                self.best = self.score
                self.best_var.set(f"Best: {self.best}")
            self.score_var.set(f"Score: {self.score}")
            self.food = self.place_food()
        else:
            self.snake.pop()

        self.draw()
        # speed up slightly as score grows
        delay = max(60, SPEED - (self.score // 50) * 5)
        self.after_id = self.root.after(delay, self.tick)

    def draw(self):
        self.canvas.delete("all")

        # Grid
        for x in range(0, W, CELL):
            self.canvas.create_line(x, 0, x, H, fill=GRID_COL)
        for y in range(0, H, CELL):
            self.canvas.create_line(0, y, W, y, fill=GRID_COL)

        # Food — pulsing circle with glow ring
        fx, fy = self.food
        x1, y1 = fx*CELL+2, fy*CELL+2
        x2, y2 = (fx+1)*CELL-2, (fy+1)*CELL-2
        self.canvas.create_oval(x1-2, y1-2, x2+2, y2+2, fill="", outline="#fca5a5", width=1)
        self.canvas.create_oval(x1, y1, x2, y2, fill=FOOD_COL, outline="")

        # Snake body
        for i, (sx, sy) in enumerate(self.snake):
            x1, y1 = sx*CELL+1, sy*CELL+1
            x2, y2 = (sx+1)*CELL-1, (sy+1)*CELL-1
            if i == 0:
                col = HEAD_COL
            elif i == len(self.snake)-1:
                col = TAIL_COL
            else:
                t = i / max(len(self.snake)-1, 1)
                # interpolate green shades
                g = int(220 - t * 80)
                col = f"#00{g:02x}50"
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=col, outline=BG, width=1)

        # Eyes on head
        hx, hy = self.snake[0]
        ex, ey = hx*CELL, hy*CELL
        if self.dx == 1:   e1=(ex+14,ey+4);  e2=(ex+14,ey+13)
        elif self.dx==-1:  e1=(ex+4, ey+4);  e2=(ex+4, ey+13)
        elif self.dy==-1:  e1=(ex+4, ey+4);  e2=(ex+13,ey+4)
        else:              e1=(ex+4, ey+14);  e2=(ex+13,ey+14)
        for ex2,ey2 in [e1,e2]:
            self.canvas.create_oval(ex2,ey2,ex2+4,ey2+4, fill="#0f0f14", outline="")

    def game_over(self):
        self.alive = False
        self.draw()
        # dim overlay
        self.canvas.create_rectangle(0, 0, W, H, fill="black", stipple="gray50")
        self.canvas.create_text(W//2, H//2-40, text="GAME OVER",
                                fill=TEXT_COL, font=("Arial", 36, "bold"))
        self.canvas.create_text(W//2, H//2+10, text=f"Score: {self.score}",
                                fill=HEAD_COL, font=("Arial", 20, "bold"))
        self.canvas.create_text(W//2, H//2+50, text="Press Enter or Space to restart",
                                fill=DIM_COL, font=("Arial", 13))

root = tk.Tk()
app = SnakeGame(root)
root.mainloop()
