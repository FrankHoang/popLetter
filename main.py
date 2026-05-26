import tkinter as tk
import random
import time
import threading
import sys
import os
from pynput import keyboard
from PIL import Image, ImageDraw, ImageFont
import pystray


class FallingChar:
    GRAVITY = 1780.0
    FONTS = ['Segoe UI', 'Arial', 'Helvetica', 'Verdana']
    RAINBOW = ['#FF0000', '#FF8800', '#FFFF00', '#00CC00', '#00CCFF', '#0044FF', '#8800FF']

    def __init__(self, char, x, screen_height):
        self.char = char
        self.x = x
        self.y = float(screen_height)
        self.velocity_y = -950
        self.font_size = random.randint(40, 80)
        self.font_family = random.choice(self.FONTS)
        self.color = random.choice(self.RAINBOW)
        self.angle = random.uniform(-25, 25)
        self.angle_speed = random.uniform(-80, 80)
        self.dead = False
        self.screen_height = screen_height

    def update(self, dt):
        self.velocity_y += self.GRAVITY * dt
        self.y += self.velocity_y * dt
        self.angle += self.angle_speed * dt
        if self.y > self.screen_height + 200:
            self.dead = True


class PopLetterApp:
    VK_NUMPAD_MAP = {i: str(i - 96) for i in range(96, 106)}
    NUMPAD_NAMES = {
        'num_lock': None,
        'numpad_0': '0', 'numpad_1': '1', 'numpad_2': '2', 'numpad_3': '3',
        'numpad_4': '4', 'numpad_5': '5', 'numpad_6': '6', 'numpad_7': '7',
        'numpad_8': '8', 'numpad_9': '9',
    }

    def __init__(self):
        self.root = None
        self.canvas = None
        self.chars = []
        self.last_update = time.time()
        self.running = False
        self.listener = None
        self.tray_icon = None
        self.screen_width = 0
        self.screen_height = 0
        self._quitting = False
        self._ctrl_down = False
        self._alt_down = False

    def _create_window(self):
        self.root = tk.Tk()
        self.root.title("popLetter")
        self.screen_width = self.root.winfo_screenwidth()
        self.screen_height = self.root.winfo_screenheight()
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.attributes('-transparentcolor', 'magenta')
        self.root.geometry(f"{self.screen_width}x{self.screen_height}+0+0")
        self.canvas = tk.Canvas(
            self.root,
            width=self.screen_width,
            height=self.screen_height,
            bg='magenta',
            highlightthickness=0
        )
        self.canvas.pack()
        self.root.update_idletasks()

    def _on_key_press(self, key):
        if self._quitting:
            return
        try:
            if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r, keyboard.Key.ctrl):
                self._ctrl_down = True
            elif key in (keyboard.Key.alt_l, keyboard.Key.alt_r, keyboard.Key.alt, keyboard.Key.alt_gr):
                self._alt_down = True

            if self._ctrl_down and self._alt_down:
                ch = getattr(key, 'char', None)
                if ch and ch.lower() == 'q':
                    self._request_quit()
                    return
                vk = getattr(key, 'vk', None)
                if vk == 0x51:
                    self._request_quit()
                    return
        except Exception:
            pass

        if not self.running:
            return
        try:
            char = None
            if hasattr(key, 'char') and key.char:
                char = key.char
            elif key == keyboard.Key.space:
                char = ' '
            elif isinstance(key, keyboard.Key):
                key_name = key.name
                if key_name in self.NUMPAD_NAMES:
                    char = self.NUMPAD_NAMES[key_name]
            if char is None:
                vk = getattr(key, 'vk', None)
                if vk and vk in self.VK_NUMPAD_MAP:
                    char = self.VK_NUMPAD_MAP[vk]
            if char and char.isprintable() and not (self._ctrl_down or self._alt_down):
                if self.root and not self._quitting:
                    try:
                        self.root.after(0, lambda c=char: self._add_char(c))
                    except RuntimeError:
                        pass
        except Exception:
            pass

    def _on_key_release(self, key):
        try:
            if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r, keyboard.Key.ctrl):
                self._ctrl_down = False
            elif key in (keyboard.Key.alt_l, keyboard.Key.alt_r, keyboard.Key.alt, keyboard.Key.alt_gr):
                self._alt_down = False
        except Exception:
            pass

    def _add_char(self, char):
        if self._quitting:
            return
        x = random.uniform(50, self.screen_width - 50)
        self.chars.append(FallingChar(char, x, self.screen_height))

    def _update(self):
        if not self.running or self._quitting:
            return
        try:
            now = time.time()
            dt = min(now - self.last_update, 0.05)
            self.last_update = now
            for c in self.chars:
                c.update(dt)
            self.chars = [c for c in self.chars if not c.dead]
            self.canvas.delete('all')
            for c in self.chars:
                self.canvas.create_text(
                    c.x, c.y,
                    text=c.char,
                    font=(c.font_family, c.font_size, 'bold'),
                    fill=c.color,
                    angle=c.angle
                )
            self.root.after(16, self._update)
        except tk.TclError:
            pass

    def _start_animation(self):
        self.running = True
        self.chars = []
        self.last_update = time.time()
        self._create_window()
        self.listener = keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release
        )
        self.listener.daemon = True
        self.listener.start()
        self._update()

    def _stop_listener(self):
        if self.listener:
            try:
                self.listener.stop()
            except Exception:
                pass
            self.listener = None

    def _do_quit_in_main(self):
        self._quitting = True
        self.running = False
        self._stop_listener()
        if self.tray_icon:
            try:
                self.tray_icon.visible = False
            except Exception:
                pass
            try:
                self.tray_icon.stop()
            except Exception:
                pass
        if self.root:
            try:
                self.root.quit()
            except Exception:
                pass
            try:
                self.root.destroy()
            except Exception:
                pass
            self.root = None

    def _request_quit(self):
        if self._quitting:
            return
        if self.root:
            try:
                self.root.after(0, self._do_quit_in_main)
                return
            except Exception:
                pass
        self._do_quit_in_main()

    def _create_tray_icon(self):
        icon_image = self._generate_icon()
        menu = pystray.Menu(
            pystray.MenuItem("popLetter (running)", None, enabled=False, default=True),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Exit", self._on_tray_quit)
        )
        self.tray_icon = pystray.Icon(
            "popLetter",
            icon_image,
            "popLetter",
            menu
        )

    def _generate_icon(self):
        size = 64
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.ellipse((0, 0, size - 1, size - 1), fill=(20, 20, 30, 255), outline=(255, 235, 59, 255), width=2)
        font = None
        for fname in ("arialbd.ttf", "arial.ttf", "segoeuib.ttf", "segoeui.ttf"):
            try:
                font = ImageFont.truetype(fname, 40)
                break
            except Exception:
                continue
        if font is None:
            font = ImageFont.load_default()
        text = "P"
        try:
            bbox = draw.textbbox((0, 0), text, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            tx = (size - tw) // 2 - bbox[0]
            ty = (size - th) // 2 - bbox[1]
        except Exception:
            tx, ty = 18, 8
        draw.text((tx, ty), text, fill=(255, 235, 59, 255), font=font)
        return img

    def _on_tray_quit(self, icon, item):
        self._request_quit()

    def _tray_setup(self, icon):
        try:
            icon.visible = True
        except Exception:
            pass

    def run(self):
        self._create_tray_icon()
        tray_thread = threading.Thread(
            target=self.tray_icon.run,
            args=(self._tray_setup,),
            daemon=True,
            name="popLetter-Tray"
        )
        tray_thread.start()
        time.sleep(0.5)
        self._start_animation()
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self._do_quit_in_main()
        finally:
            self._quitting = True
            self._stop_listener()
            if self.tray_icon:
                try:
                    self.tray_icon.visible = False
                except Exception:
                    pass
                try:
                    self.tray_icon.stop()
                except Exception:
                    pass


def main():
    app = PopLetterApp()
    app.run()


if __name__ == '__main__':
    main()
