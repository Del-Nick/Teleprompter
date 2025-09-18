import configparser
from dataclasses import dataclass

from PySide6.QtWidgets import QApplication, QFileDialog

from constants import *
from help_window import HelpWindow
from text_editor import TextEditor


@dataclass
class ButtonsColors:
    normal: tuple = (0, 0, 0)
    hover: tuple = (40, 40, 40)
    pressed: tuple = (100, 100, 255)


class Button:
    def __init__(self, x: int, y: int, width: int, height: int, text: str, on_click: callable):
        self.rect = pg.Rect(x, y, width, height)
        self.on_click = on_click
        self.colors = ButtonsColors()
        self.text_surf = button_text_font.render(text, True, WHITE)

    def process(self, screen):
        mouse_pos = pg.mouse.get_pos()
        surface = pg.Surface((self.rect.width, self.rect.height))

        is_colliding = self.rect.collidepoint(mouse_pos)
        is_pressed = pg.mouse.get_pressed(num_buttons=3)[0]

        if is_colliding:
            surface.fill(self.colors.hover)
            if is_pressed:
                surface.fill(self.colors.pressed)
                self.on_click()
        else:
            surface.fill(self.colors.normal)

        text_rect = self.text_surf.get_rect(center=(self.rect.width / 2, self.rect.height / 2))
        surface.blit(self.text_surf, text_rect)
        screen.blit(surface, self.rect)


class App:
    def __init__(self):
        self.q_app = QApplication.instance() or QApplication(sys.argv)
        primary_screen = self.q_app.primaryScreen()
        screen_geometry = primary_screen.geometry()
        self.width, self.height = screen_geometry.width(), screen_geometry.height()

        pg.init()
        self.screen = pg.display.set_mode((self.width, self.height), flags=pg.HWSURFACE | pg.NOFRAME)
        pg.display.set_caption("Prompter")
        self.clock = pg.time.Clock()
        self.running = True

        self.help_window = HelpWindow()

        self.pause = PAUSE_DEFAULT
        self.display_fps = DISPLAY_FPS
        self.text = "Это дефолтный текст. Чтобы его изменить, открой редактор текста"

        self.speed = SPEED_DEFAULT
        self.main_text_size = MAIN_TEXT_SIZE_DEFAULT
        self.line_spacing = LINE_SPACING_DEFAULT
        self.y_pos = self.height / 2  # Set initial Y position based on dynamic screen height

        self.key_flags = {
            'up_text_size': False, 'down_text_size': False,
            'up_line_spacing': False, 'down_line_spacing': False,
            'up_speed': False, 'down_speed': False,
            'up_y': False, 'down_y': False
        }

        self.hold_time = {k: 0.0 for k in self.key_flags}
        self._size_float = float(self.main_text_size)
        self._relayout_cooldown = 0.0
        self.dt = 0.0

        self._accel_cfg = {
            'speed': (2, 1.2, 3, 10.0),
            'line': (0.2, 3.0, 3, 8.0),
            'size': (30.0, 3.0, 3, 10.0),
            'y': (600.0, 3.0, 3, 8.0),
        }

        self.main_font = None
        self.lines = []
        self.line_height = 0
        self.count_words = 0
        self.count_lines = 0

        self.buttons = []
        self._create_ui()
        self._update_font_and_lines()

        self.key_map = {
            pg.K_RIGHT: 'up_speed',
            pg.K_LEFT: 'down_speed',
            pg.K_DOWN: 'down_y',
            pg.K_UP: 'up_y',
            pg.K_PLUS: 'up_text_size',
            pg.K_KP_PLUS: 'up_text_size',
            pg.K_EQUALS: 'up_text_size',
            pg.K_MINUS: 'down_text_size',
            pg.K_KP_MINUS: 'down_text_size',
            pg.K_PERIOD: 'up_line_spacing',
            ord('ю'): 'up_line_spacing',
            pg.K_COMMA: 'down_line_spacing',
            ord('б'): 'down_line_spacing',
        }

    def _create_ui(self):
        self.buttons = [
            Button(x=20, y=160, width=200, height=30, text='Загрузить пресет', on_click=self._open_preset),
            Button(x=20, y=190, width=200, height=30, text='Сохранить пресет', on_click=self._save_preset),
            Button(x=20, y=220, width=200, height=30, text='Сбросить настройки', on_click=self._reset_parameters),
            Button(x=20, y=280, width=200, height=30, text='Редактор текста', on_click=self._open_text_editor),
        ]

    def _update_font_and_lines(self):
        font_path = GEOMETRIA_BOLD_PATH or "Arial"
        self.main_font = pg.font.Font(font_path, self.main_text_size)
        self._split_text_to_lines()
        self.line_height = self.main_font.size('A')[1]

    def _split_text_to_lines(self):
        words_by_line = [line.split() for line in self.text.split('\n')]
        self.count_words = sum(len(line) for line in words_by_line)

        self.lines = []
        for line_words in words_by_line:
            if not line_words:
                self.lines.append('')
                continue
            current_line = line_words[0]
            for word in line_words[1:]:
                if self.main_font.size(f'{current_line} {word}')[0] < 0.9 * self.width:
                    current_line += ' ' + word
                else:
                    self.lines.append(current_line)
                    current_line = word
            self.lines.append(current_line)
        self.count_lines = len(self.lines)

    def _change_text_parameters(self, dt):
        dir_size = (1 if self.key_flags['up_text_size'] else
                    -1 if self.key_flags['down_text_size'] else 0)
        if dir_size:
            flag = 'up_text_size' if dir_size > 0 else 'down_text_size'
            self.hold_time[flag] += dt
            base, k, g, mx = self._accel_cfg['size']
            delta = dir_size * base * self._accel_mul(self.hold_time[flag], k, g, mx) * dt
            self._size_float = max(5.0, getattr(self, '_size_float', float(self.main_text_size)) + delta)
            new_int = int(self._size_float)
            if new_int != self.main_text_size and self._relayout_cooldown <= 0.0:
                self.main_text_size = new_int
                self._update_font_and_lines()
                self._relayout_cooldown = 0.05

        dir_sp = (1 if self.key_flags['up_line_spacing'] else
                  -1 if self.key_flags['down_line_spacing'] else 0)
        if dir_sp:
            flag = 'up_line_spacing' if dir_sp > 0 else 'down_line_spacing'
            self.hold_time[flag] += dt
            base, k, g, mx = self._accel_cfg['line']
            delta = dir_sp * base * self._accel_mul(self.hold_time[flag], k, g, mx) * dt
            self.line_spacing = max(0.5, min(2.99, self.line_spacing + delta))

        dir_v = (1 if self.key_flags['up_speed'] else
                 -1 if self.key_flags['down_speed'] else 0)
        if dir_v:
            flag = 'up_speed' if dir_v > 0 else 'down_speed'
            self.hold_time[flag] += dt
            base, k, g, mx = self._accel_cfg['speed']
            delta = dir_v * base * self._accel_mul(self.hold_time[flag], k, g, mx) * dt
            self.speed = min(mx, max(-10, self.speed + delta))

        dir_y = (1 if self.key_flags['up_y'] else
                 -1 if self.key_flags['down_y'] else 0)
        if dir_y:
            flag = 'up_y' if dir_y > 0 else 'down_y'
            self.hold_time[flag] += dt
            base, k, g, mx = self._accel_cfg['y']
            delta = dir_y * base * self._accel_mul(self.hold_time[flag], k, g, mx) * dt
            self.y_pos += delta

    def _accel_mul(self, t, k, gamma, max_mul):
        return 1.0 + min(max_mul - 1.0, k * (t ** gamma))

    def _render_info(self):
        if self.display_fps:
            total_height = self.count_lines * self.line_height * self.line_spacing
            lines = [
                f'FPS = {self.clock.get_fps():.0f}',
                f'Число строк: {self.count_lines}',
                f'Число слов: {self.count_words}',
                f'Прогресс: {min(100, max(0, -self.y_pos / (total_height - self.height) * 100)):.1f}%'
            ]
            y = 20
            for text in lines:
                surf = fps_font.render(text, True, WHITE)
                surf.set_alpha(40)
                self.screen.blit(surf, (self.width - surf.get_width() - 20, y))
                y += 50

        alpha = 255 if self.pause else 100

        speed_val = parameters_text_font.render(f'{self.speed:.2f}', True, WHITE)
        size_val = parameters_text_font.render(str(self.main_text_size), True, WHITE)
        spacing_val = parameters_text_font.render(f'{self.line_spacing:.2f}', True, WHITE)

        for surf, pos in [(speedometr_img, (20, 23)), (speed_val, (70, 20)),
                          (font_size_img, (20, 65)), (size_val, (70, 60)),
                          (line_spase_img, (20, 103)), (spacing_val, (70, 100))]:
            surf.set_alpha(alpha)
            self.screen.blit(surf, pos)

    def _handle_events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                self.running = False
            if event.type == pg.KEYDOWN: self._handle_keydown(event.key)
            if event.type == pg.KEYUP: self._handle_keyup(event.key)

    def _handle_keydown(self, key):
        if key in self.key_map:
            act = self.key_map[key]
            self.key_flags[act] = True
            self.hold_time[act] = 0.0

        if key == pg.K_BACKQUOTE or key == ord('ё'): self.display_fps = not self.display_fps
        if key == pg.K_SPACE:
            self.pause = not self.pause

        if key == pg.K_h: self._show_help()

    def _handle_keyup(self, key):
        for k, flag in [((pg.K_RIGHT, pg.K_LEFT), ('up_speed', 'down_speed')),
                        ((pg.K_UP, pg.K_DOWN), ('up_y', 'down_y')),
                        ((pg.K_PLUS, pg.K_KP_PLUS, pg.K_EQUALS, pg.K_MINUS, pg.K_KP_MINUS),
                         ('up_text_size', 'down_text_size')),
                        ((pg.K_GREATER, pg.K_PERIOD, pg.K_LESS, pg.K_COMMA, ord('б'), ord('ю')),
                         ('up_line_spacing', 'down_line_spacing'))]:
            if key in k:
                self.key_flags[flag[0]] = self.key_flags[flag[1]] = False
                self.hold_time[flag[0]] = self.hold_time[flag[1]] = 0.0

    def _update(self):
        self.dt = self.clock.get_time() / 1000
        self._relayout_cooldown = max(0.0, self._relayout_cooldown - self.dt)
        if not self.pause:
            self.y_pos -= self.speed * self.dt * 100

        self._change_text_parameters(self.dt)


    def _draw(self):
        self.screen.fill(BLACK)
        text_y = self.y_pos
        visible_lines = 0
        for line in self.lines:
            line_screen_pos = text_y
            if -self.line_height < line_screen_pos < self.height + self.line_height:
                rendered_line = self.main_font.render(line, True, WHITE)
                if self.pause: rendered_line.set_alpha(150)
                line_rect = rendered_line.get_rect(center=(self.screen.get_rect().centerx, line_screen_pos))
                self.screen.blit(rendered_line, line_rect)
                visible_lines += 1
            text_y += self.line_height * self.line_spacing

        if visible_lines == 0 and not self.pause:
            self.pause = True
            pg.display.toggle_fullscreen()

        self._render_info()
        if self.pause:
            for button in self.buttons:
                button.process(self.screen)

        pg.display.flip()

    def _show_help(self):
        if self.help_window.isVisible():
            self.help_window.activateWindow()  # Bring to front if already open
        else:
            self.help_window.show()

    def run(self):
        while self.running:
            self._handle_events()
            self._update()
            self._draw()
            self.clock.tick(FPS)
        pg.quit()
        sys.exit()

    def _get_qapp_instance(self):
        """Initializes or gets the QApplication instance."""
        if QApplication.instance():
            self.q_app = QApplication.instance()
        else:
            self.q_app = QApplication(sys.argv)
        return self.q_app

    def _open_preset(self):
        self._get_qapp_instance()
        file_path, _ = QFileDialog.getOpenFileName(None, "Загрузить пресет", "", "Teleprompter Files (*.prompt)")
        if file_path:
            config = configparser.ConfigParser()
            config.read(file_path)
            self.speed = float(config['CONFIG']['SPEED'])
            self.main_text_size = int(config['CONFIG']['MAIN_TEXT_SIZE'])
            self.line_spacing = float(config['CONFIG']['LINE_SPACING'])
            self._update_font_and_lines()

    def _save_preset(self):
        self._get_qapp_instance()
        file_path, _ = QFileDialog.getSaveFileName(None, "Сохранить пресет", "", "Teleprompter Files (*.prompt)")
        if file_path:
            if not file_path.endswith('.prompt'): file_path += '.prompt'
            with open(file_path, 'w') as f:
                config_str = (f'[CONFIG]\n'
                              f'SPEED = {self.speed:.2f}\n'
                              f'MAIN_TEXT_SIZE = {self.main_text_size}\n'
                              f'LINE_SPACING = {self.line_spacing:.2f}\n')
                f.write(config_str)

    def _reset_parameters(self):
        self.speed, self.main_text_size, self.line_spacing = SPEED_DEFAULT, MAIN_TEXT_SIZE_DEFAULT, LINE_SPACING_DEFAULT
        self._update_font_and_lines()

    def _open_text_editor(self):
        app = self._get_qapp_instance()
        editor = TextEditor(text=self.text)
        editor.show()
        app.exec()
        self.text = editor.textEdit.toPlainText()
        self._update_font_and_lines()


if __name__ == '__main__':
    App().run()