from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.graphics import Color, Rectangle, Ellipse, Line
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.storage.jsonstore import JsonStore
import random, os

Window.fullscreen = 'auto'
CELL = 40

# High Score save karne ke liye file
store = JsonStore('snake_data.json')

def load_high_score():
    if store.exists('score'):
        return store.get('score')['high']
    return 0

def save_high_score(high):
    store.put('score', high=high)

class SnakeGame(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.score = 0
        self.high_score = load_high_score()  # Save wala load karo
        self.direction = (0, 0)
        self.next_direction = (0, 0)
        self.touch_start = None
        self.game_over = False
        self.snake = []
        self.food = (0, 0)
        self.speed = 0.15  # Shuru me slow
        self.event = None
        Clock.schedule_once(self.reset_game, 0.1)

    def start_loop(self):
        if self.event:
            self.event.cancel()
        self.event = Clock.schedule_interval(self.update, self.speed)

    def reset_game(self, dt=None):
        cx = (Window.width // 2 // CELL) * CELL
        cy = (Window.height // 2 // CELL) * CELL
        self.snake = [(cx, cy), (cx - CELL, cy), (cx - CELL*2, cy)]
        self.direction = (0, 0)
        self.next_direction = (0, 0)
        self.score = 0
        self.speed = 0.15  # Speed phir se slow se shuru
        self.game_over = False
        self.spawn_food()
        self.draw()
        self.start_loop()
        if hasattr(self, 'parent') and self.parent:
            self.parent.update_score(self.score, self.high_score)
            self.parent.hide_game_over()

    def spawn_food(self):
        max_x = int(Window.width // CELL) - 1
        max_y = int((Window.height - 100) // CELL) - 1
        self.food = (random.randint(0, max_x) * CELL,
                     random.randint(0, max_y) * CELL)

    def on_touch_down(self, touch):
        if self.game_over:
            return False
        self.touch_start = (touch.x, touch.y)
        return True

    def on_touch_up(self, touch):
        if self.game_over or not self.touch_start:
            return False
        dx = touch.x - self.touch_start[0]
        dy = touch.y - self.touch_start[1]
        if abs(dx) < 40 and abs(dy) < 40:
            return True
        if abs(dx) > abs(dy):
            new_dir = (1, 0) if dx > 0 else (-1, 0)
        else:
            new_dir = (0, 1) if dy > 0 else (0, -1)
        if self.direction != (-new_dir[0], -new_dir[1]) or len(self.snake) == 1:
            self.next_direction = new_dir
        self.touch_start = None
        return True

    def do_game_over(self):
        self.game_over = True
        if self.score > self.high_score:
            self.high_score = self.score
            save_high_score(self.high_score)  # File me save
        if self.parent:
            self.parent.update_score(self.score, self.high_score)
            self.parent.show_game_over(self.score, self.high_score)

    def update(self, dt):
        if self.game_over:
            return
        self.direction = self.next_direction
        if self.direction == (0, 0):
            return
        head_x, head_y = self.snake[0]
        new_head = (head_x + self.direction[0] * CELL,
                    head_y + self.direction[1] * CELL)
        if not (0 <= new_head[0] < Window.width and 0 <= new_head[1] < Window.height - 100):
            self.do_game_over()
            return
        if new_head in self.snake:
            self.do_game_over()
            return
        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 1
            if self.score > self.high_score:
                self.high_score = self.score
                save_high_score(self.high_score)  # Turant save, cut karo tab bhi rahega

            # SPEED BADHAO - har apple par tez, lekin 0.05 se kam nahi
            self.speed = max(0.05, self.speed - 0.005)
            self.start_loop()

            self.spawn_food()
            if self.parent:
                self.parent.update_score(self.score, self.high_score)
        else:
            self.snake.pop()
        self.draw()

    def draw_apple(self, x, y):
        Color(0.9, 0, 0, 1)
        Ellipse(pos=(x + 2, y + 2), size=(24, 30))
        Ellipse(pos=(x + 14, y + 2), size=(24, 30))
        Color(1, 0.6, 0.6, 1)
        Ellipse(pos=(x + 8, y + 18), size=(8, 12))
        Color(0.4, 0.2, 0, 1)
        Line(points=[x + 20, y + 30, x + 23, y + 40], width=3)
        Color(0, 0.8, 0, 1)
        Ellipse(pos=(x + 22, y + 32), size=(16, 9))

    def draw(self):
        self.canvas.clear()
        with self.canvas:
            Color(0.05, 0.05, 0.15, 1)
            Rectangle(pos=(0, 0), size=Window.size)
            Color(0, 0, 0, 0.8)
            Rectangle(pos=(0, Window.height - 100), size=(Window.width, 100))
            self.draw_apple(self.food[0], self.food[1])
            if len(self.snake) > 1:
                points = []
                for x, y in self.snake:
                    points.extend([x + CELL/2, y + CELL/2])
                Color(0, 0.85, 0, 1)
                Line(points=points, width=CELL/2 - 2, cap='round', joint='round')
            hx, hy = self.snake[0]
            Color(0, 1, 0, 1)
            Ellipse(pos=(hx + 2, hy + 2), size=(CELL - 4, CELL - 4))
            Color(0, 0, 0, 1)
            Ellipse(pos=(hx + 10, hy + 22), size=(8, 8))
            Ellipse(pos=(hx + 22, hy + 22), size=(8, 8))

class GameLayout(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.game = SnakeGame()
        self.add_widget(self.game)
        self.score_label = Label(
            text=f"Score: 0    High Score: {self.game.high_score}",
            font_size='26sp', bold=True, color=(1,1,1,1),
            size_hint=(1, None), height=100,
            pos_hint={'center_x': 0.5, 'top': 1}
        )
        self.add_widget(self.score_label)
        self.game_over_label = Label(
            text="", font_size='40sp', bold=True, color=(1,1,1,1),
            halign='center', size_hint=(1, None), height=200,
            pos_hint={'center_x': 0.5, 'center_y': 0.6}, opacity=0
        )
        self.add_widget(self.game_over_label)
        self.restart_btn = Button(
            text="RESTART", font_size='28sp', bold=True,
            size_hint=(None, None), size=(300, 100),
            pos_hint={'center_x': 0.5, 'center_y': 0.4},
            background_color=(0, 0.8, 0, 1),
            opacity=0, disabled=True
        )
        self.restart_btn.bind(on_press=lambda x: self.game.reset_game())
        self.add_widget(self.restart_btn)

    def update_score(self, score, high):
        self.score_label.text = f"Score: {score}    High Score: {high}"

    def show_game_over(self, score, high):
        self.game_over_label.text = f"GAME OVER!\nScore: {score}\nHigh Score: {high}"
        self.game_over_label.opacity = 1
        self.restart_btn.opacity = 1
        self.restart_btn.disabled = False

    def hide_game_over(self):
        self.game_over_label.opacity = 0
        self.restart_btn.opacity = 0
        self.restart_btn.disabled = True

class SnakeApp(App):
    def build(self):
        return GameLayout()

if __name__ == '__main__':
    SnakeApp().run()
    
    
    
    
    
    
    
    
    