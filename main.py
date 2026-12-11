# -*- coding: utf-8 -*-
"""Моя рыбка — Android/Kivy edition."""
import json
import math
import random
import time
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Rectangle, Triangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget


class Aquarium(Widget):
    def __init__(self, game, **kwargs):
        super().__init__(**kwargs)
        self.game = game
        self.fish_x = 0.5
        self.direction = 1
        self.tail_phase = 0.0
        self.bubbles = []
        self.food_bits = []
        self.elapsed = 0
        self.bind(pos=self.redraw, size=self.redraw)
        Clock.schedule_interval(self.animate, 1 / 30)

    def feed_effect(self):
        for _ in range(7):
            self.food_bits.append([random.uniform(.15, .85), random.uniform(.75, .95), random.uniform(.15, .28), random.randint(3, 5)])

    def bubble_effect(self):
        for _ in range(14):
            self.bubbles.append([random.uniform(.04, .96), random.uniform(.05, .5), random.uniform(.12, .3), random.randint(3, 7)])

    def animate(self, dt):
        self.elapsed += dt
        self.fish_x += self.direction * dt * (.15 + self.game.level * .008)
        if self.fish_x > .83:
            self.fish_x, self.direction = .83, -1
        elif self.fish_x < .17:
            self.fish_x, self.direction = .17, 1
        self.tail_phase += dt * 9
        for item in self.food_bits:
            item[1] -= item[2] * dt
        self.food_bits = [p for p in self.food_bits if p[1] > .13]
        for item in self.bubbles:
            item[1] += item[2] * dt
        self.bubbles = [b for b in self.bubbles if b[1] < 1.05]
        self.redraw()

    def redraw(self, *_):
        self.canvas.clear()
        x0, y0 = self.pos
        w, h = self.size
        if w <= 0 or h <= 0:
            return
        with self.canvas:
            # Water background and sandy bottom
            Color(.015, .20, .31, 1)
            Rectangle(pos=self.pos, size=self.size)
            Color(.03, .29, .42, .35)
            for i in range(5):
                Line(points=[x0, y0 + h*(.25+i*.14), x0+w, y0+h*(.25+i*.14)], width=1)
            Color(.08, .27, .23, 1)
            Rectangle(pos=(x0, y0), size=(w, h*.09))
            # Seaweed
            for base in (.08, .14, .86, .92):
                for j in range(3):
                    sway = math.sin(self.elapsed*1.6+j) * w*.012
                    Color(.10, .72, .48, 1)
                    Line(points=[x0+w*base+j*dp(4), y0+h*.08,
                                 x0+w*base+j*dp(4)+sway, y0+h*(.20+j*.035)], width=dp(2), cap='round')
            # Pebbles
            for i in range(22):
                Color(.42, .56, .53, 1)
                Ellipse(pos=(x0+w*(i+.3)/22, y0+h*.025), size=(dp(7), dp(4)))
            # Falling food
            for px, py, speed, radius in self.food_bits:
                Color(1, .84, .30, 1)
                Ellipse(pos=(x0+w*px, y0+h*py), size=(dp(radius*2), dp(radius*2)))
            # Bubbles
            for bx, by, speed, radius in self.bubbles:
                Color(.62, .91, 1, .85)
                Line(circle=(x0+w*bx, y0+h*by, dp(radius)), width=dp(1.2))
            # Fish, facing left/right
            scale = 1 + (self.game.level-1)*.11
            fx = x0+w*self.fish_x
            fy = y0+h*(.52 + math.sin(self.elapsed*1.7)*.035)
            bw, bh = dp(54)*scale, dp(31)*scale
            sign = self.direction
            tail = dp(16)*scale + math.sin(self.tail_phase)*dp(4)*scale
            Color(1, .68, .15, 1)
            Triangle(points=[fx-sign*bw*.42, fy,
                             fx-sign*(bw*.42+tail), fy+dp(16)*scale,
                             fx-sign*(bw*.42+tail), fy-dp(16)*scale])
            # Fins
            Color(.94, .42, .12, 1)
            Triangle(points=[fx-dp(7)*scale, fy+bh*.25, fx+dp(7)*scale, fy+dp(28)*scale, fx+dp(18)*scale, fy+bh*.2])
            Triangle(points=[fx-dp(6)*scale, fy-bh*.25, fx+dp(9)*scale, fy-dp(24)*scale, fx+dp(19)*scale, fy-bh*.2])
            # Body
            Color(1, .48, .13, 1)
            Ellipse(pos=(fx-bw/2, fy-bh/2), size=(bw, bh))
            # Stripes
            Color(1, .91, .70, 1)
            for offset in (-dp(10)*scale, dp(5)*scale):
                Line(points=[fx+offset, fy-bh*.42, fx+offset+dp(4)*scale, fy, fx+offset, fy+bh*.42], width=dp(2.2)*scale)
            # Eye
            eye_x = fx + sign*bw*.27
            Color(1, 1, 1, 1)
            Ellipse(pos=(eye_x-dp(4)*scale, fy+dp(1)*scale), size=(dp(8)*scale, dp(8)*scale))
            Color(.03, .12, .18, 1)
            Ellipse(pos=(eye_x+sign*dp(1)*scale, fy+dp(3)*scale), size=(dp(3)*scale, dp(3)*scale))


class VirtualFishApp(App):
    def build(self):
        self.title = 'Моя рыбка'
        Window.clearcolor = (.04, .13, .21, 1)
        self.name = 'Немо'
        self.level = 1
        self.food = 65.0
        self.total_fed = 0
        self.birth_time = time.time()
        self.last_update = time.time()
        self.load_game()

        root = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        title = Label(text='🐠 МОЙ АКВАРИУМ', size_hint_y=None, height=dp(42),
                      font_size='22sp', bold=True, color=(.84, .96, 1, 1))
        root.add_widget(title)
        self.aquarium = Aquarium(self, size_hint_y=1)
        root.add_widget(self.aquarium)

        stats = BoxLayout(size_hint_y=None, height=dp(62), spacing=dp(5))
        self.name_label = Label(font_size='13sp', color=(1, 1, 1, 1))
        self.level_label = Label(font_size='13sp', color=(.72, .91, 1, 1))
        self.food_label = Label(font_size='13sp', color=(.72, .91, 1, 1))
        self.age_label = Label(font_size='12sp', color=(.72, .91, 1, 1))
        for label in (self.name_label, self.level_label, self.food_label, self.age_label):
            stats.add_widget(label)
        root.add_widget(stats)

        buttons = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(6))
        for caption, callback in [('🍤 Кормить', self.feed), ('🫧 Пузырьки', self.make_bubbles), ('✏️ Имя', self.rename), ('🔄 Сброс', self.reset)]:
            btn = Button(text=caption, font_size='12sp', bold=True, background_normal='',
                         background_color=(.08, .43, .56, 1), color=(1, 1, 1, 1))
            btn.bind(on_release=lambda _btn, cb=callback: cb())
            buttons.add_widget(btn)
        root.add_widget(buttons)
        self.status_label = Label(text='Заходи в аквариум и не забывай кормить рыбку!',
                                  size_hint_y=None, height=dp(28), font_size='11sp', color=(.61, .79, .86, 1))
        root.add_widget(self.status_label)
        self.update_stats()
        Clock.schedule_interval(self.tick, 1)
        return root

    @property
    def save_path(self):
        return Path(self.user_data_dir) / 'virtual_fish_save.json'

    def load_game(self):
        try:
            if self.save_path.exists():
                data = json.loads(self.save_path.read_text(encoding='utf-8'))
                self.name = str(data.get('name', self.name))[:18]
                self.level = max(1, min(8, int(data.get('level', 1))))
                self.food = max(0, min(100, float(data.get('food', 65))))
                self.total_fed = max(0, int(data.get('total_fed', 0)))
                self.birth_time = float(data.get('birth_time', time.time()))
                elapsed = max(0, time.time()-float(data.get('saved_at', time.time())))
                self.food = max(0, self.food-elapsed/1800)
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            pass

    def save_game(self):
        data = {'name': self.name, 'level': self.level, 'food': self.food,
                'total_fed': self.total_fed, 'birth_time': self.birth_time, 'saved_at': time.time()}
        try:
            self.save_path.parent.mkdir(parents=True, exist_ok=True)
            self.save_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        except OSError:
            self.status_label.text = 'Не удалось сохранить игру.'

    def feed(self, *_):
        if self.food >= 100:
            self.status_label.text = 'Рыбка уже сыта! Покорми её немного позже.'
            return
        self.food = min(100, self.food+18)
        self.total_fed += 1
        if self.total_fed % 3 == 0 and self.level < 8:
            self.level += 1
            self.status_label.text = f'{self.name} подросла! Уровень {self.level}!'
        else:
            self.status_label.text = f'{self.name} с удовольствием поела!'
        self.aquarium.feed_effect()
        self.update_stats()
        self.save_game()

    def make_bubbles(self, *_):
        self.aquarium.bubble_effect()
        self.status_label.text = 'В аквариуме появились пузырьки!'

    def rename(self, *_):
        box = BoxLayout(orientation='vertical', spacing=dp(8), padding=dp(10))
        field = TextInput(text=self.name, multiline=False, hint_text='Имя рыбки', size_hint_y=None, height=dp(44))
        box.add_widget(field)
        row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        popup = Popup(title='Имя рыбки', content=box, size_hint=(.85, None), height=dp(170))
        ok = Button(text='Сохранить')
        cancel = Button(text='Отмена')
        row.add_widget(ok); row.add_widget(cancel); box.add_widget(row)
        def save_name(*_):
            if field.text.strip():
                self.name = field.text.strip()[:18]
                self.update_stats(); self.save_game()
            popup.dismiss()
        ok.bind(on_release=save_name)
        cancel.bind(on_release=popup.dismiss)
        popup.open()

    def reset(self, *_):
        box = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(12))
        box.add_widget(Label(text='Начать заново? Весь текущий прогресс будет сброшен.'))
        row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        popup = Popup(title='Новая игра', content=box, size_hint=(.88, None), height=dp(190))
        yes = Button(text='Начать заново'); no = Button(text='Отмена')
        row.add_widget(yes); row.add_widget(no); box.add_widget(row)
        def do_reset(*_):
            self.name, self.level, self.food, self.total_fed = 'Немо', 1, 65.0, 0
            self.birth_time = time.time()
            self.aquarium.food_bits.clear(); self.aquarium.bubbles.clear()
            self.update_stats(); self.save_game(); self.status_label.text = 'Новая игра началась!'
            popup.dismiss()
        yes.bind(on_release=do_reset); no.bind(on_release=popup.dismiss)
        popup.open()

    def update_stats(self):
        self.name_label.text = f'🐟 {self.name}'
        self.level_label.text = f'⭐ {self.level}/8'
        self.food_label.text = f'🍤 {int(self.food)}%'
        minutes = int((time.time()-self.birth_time)//60)
        self.age_label.text = f'⏳ {minutes}м' if minutes < 60 else f'⏳ {minutes//60}ч {minutes%60}м'

    def tick(self, dt):
        self.food = max(0, self.food-dt*.025)
        self.update_stats()
        if self.food < 20:
            self.status_label.text = 'Рыбка голодная — покорми её!'
        elif self.food > 80:
            self.status_label.text = f'{self.name} сыта и довольна!'

    def on_pause(self):
        self.save_game()
        return True

    def on_stop(self):
        self.save_game()


if __name__ == '__main__':
    VirtualFishApp().run()
