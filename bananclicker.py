#!/usr/bin/env python3
"""BananClicker - auto clicker z globalnym bindem (Windows).

Bind działa także po zminimalizowaniu aplikacji i w innym oknie,
bo klawisz jest sprawdzany przez GetAsyncKeyState w osobnym wątku.
Kliknięcia myszy przez ctypes mouse_event (lewy przycisk).
"""
import ctypes
import os
import sys
import threading
import time

VERSION = "1.1"

# Mapa nazw klawiszy tkinter -> kod wirtualny Windows (VK)
KEY_VK = {}
for _c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    KEY_VK[_c] = ord(_c)
for _d in "0123456789":
    KEY_VK[_d] = ord(_d)
for _i in range(1, 25):
    KEY_VK[f"F{_i}"] = 0x6F + _i
for _d in range(10):
    KEY_VK[f"KP_{_d}"] = 0x60 + _d
KEY_VK.update({
    "SPACE": 0x20, "ENTER": 0x0D, "KP_ENTER": 0x0D, "TAB": 0x09,
    "ESCAPE": 0x1B, "SHIFT": 0x10, "SHIFT_L": 0xA0, "SHIFT_R": 0xA1,
    "CONTROL": 0x11, "CONTROL_L": 0xA2, "CONTROL_R": 0xA3,
    "ALT": 0x12, "ALT_L": 0xA4, "ALT_R": 0xA5,
    "LEFT": 0x25, "UP": 0x26, "RIGHT": 0x27, "DOWN": 0x28,
    "HOME": 0x24, "END": 0x23, "PRIOR": 0x21, "NEXT": 0x22,
    "INSERT": 0x2D, "DELETE": 0x2E, "BACKSPACE": 0x08,
    "CAPS_LOCK": 0x14, "NUM_LOCK": 0x90, "SCROLL_LOCK": 0x91,
    "PAUSE": 0x13, "PRINT": 0x2A, "SYS_REQ": 0x2C,
    "SUPER_L": 0x5B, "SUPER_R": 0x5C, "WIN_L": 0x5B, "WIN_R": 0x5C,
    "MENU": 0x5D,
    "KP_MULTIPLY": 0x6A, "KP_ADD": 0x6B, "KP_SUBTRACT": 0x6D,
    "KP_DECIMAL": 0x6E, "KP_DIVIDE": 0x6F, "KP_SEPARATOR": 0x6C,
    "MINUS": 0xBD, "EQUAL": 0xBB, "BRACKETLEFT": 0xDB,
    "BRACKETRIGHT": 0xDD, "BACKSLASH": 0xDC, "SEMICOLON": 0xBA,
    "APOSTROPHE": 0xDE, "COMMA": 0xBC, "PERIOD": 0xBE,
    "SLASH": 0xBF, "GRAVE": 0xC0,
})


def icon_path():
    """Ścieżka do ikony: obok skryptu albo w paczce PyInstallera (_MEIPASS)."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "bananclicker.ico")


def parse_interval(value):
    """Interwał: dowolna dodatnia liczba sekund, bez zakresu od–do."""
    try:
        v = float(str(value).strip().replace(",", "."))
    except (TypeError, ValueError):
        return None
    if v != v or v in (float("inf"), float("-inf")) or v <= 0:
        return None
    return v


def format_interval(v):
    text = f"{v:.6f}".rstrip("0").rstrip(".")
    return f"{text} s".replace(".", ",")


def key_name_to_vk(name):
    return KEY_VK.get(str(name).upper())


def click_left():
    """Kliknij lewym przyciskiem myszy (Windows)."""
    if sys.platform.startswith("win"):
        MOUSEEVENTF_LEFTDOWN = 0x0002
        MOUSEEVENTF_LEFTUP = 0x0004
        ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)


def key_pressed(vk):
    if sys.platform.startswith("win") and vk:
        return bool(ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000)
    return False


class Clicker:
    def __init__(self):
        self.enabled = False
        self.interval = 0.1
        self.bind_name = "F8"
        self.bind_vk = key_name_to_vk("F8")
        self.clicks = 0
        self._stop = threading.Event()
        self.on_change = None

    def toggle(self):
        self.enabled = not self.enabled
        if self.on_change:
            self.on_change()
        return self.enabled

    def set_interval(self, value):
        v = parse_interval(value)
        if v is not None:
            self.interval = v
        return self.interval

    def set_bind(self, name):
        vk = key_name_to_vk(name)
        if vk:
            self.bind_name = str(name).upper()
            self.bind_vk = vk
            return True
        return False

    def run(self):
        """Wątek: polling bindu + klikanie."""
        was_down = False
        next_click = 0.0
        while not self._stop.is_set():
            down = key_pressed(self.bind_vk)
            if down and not was_down:
                self.toggle()
                next_click = time.time()
            was_down = down
            now = time.time()
            if self.enabled and now >= next_click:
                click_left()
                self.clicks += 1
                next_click = now + self.interval
            time.sleep(min(0.005, self.interval / 2) if self.enabled else 0.005)

    def start(self):
        threading.Thread(target=self.run, daemon=True).start()

    def stop(self):
        self._stop.set()


def self_test():
    c = Clicker()
    assert parse_interval(0.001) == 0.001
    assert parse_interval(60) == 60.0
    assert parse_interval("0,05") == 0.05
    assert parse_interval("abc") is None
    assert parse_interval(0) is None
    assert parse_interval(-5) is None
    assert c.set_interval(60) == 60.0
    assert c.set_interval(0.01) == 0.01
    assert key_name_to_vk("Y") == ord("Y")
    assert key_name_to_vk("F8") == 0x77
    assert c.set_bind("y") and c.bind_name == "Y"
    assert c.set_bind("F8") and c.bind_vk == 0x77
    assert not c.set_bind("NIEISTNIEJE")
    assert c.toggle() is True and c.toggle() is False
    assert format_interval(0.01) == "0,01 s"
    assert format_interval(60) == "60 s"
    assert os.path.basename(icon_path()) == "bananclicker.ico"
    assert key_name_to_vk("minus") == 0xBD
    assert key_name_to_vk("KP_5") == 0x65
    assert key_name_to_vk("Shift_L") == 0xA0
    print("BananClicker self-test: OK")
    return 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    import tkinter as tk

    clicker = Clicker()
    root = tk.Tk()
    root.title("BananClicker")
    try:
        if os.path.exists(icon_path()):
            root.iconbitmap(icon_path())
    except Exception:
        pass  # ikona jest dodatkiem, brak nie może psuć aplikacji
    root.geometry("420x420")
    root.resizable(False, False)
    root.configure(bg="#1e1e2e")

    tk.Label(root, text="BananClicker", font=("Segoe UI", 24, "bold"),
             bg="#1e1e2e", fg="#ffffff").pack(pady=(18, 2))
    tk.Label(root, text="Auto clicker z globalnym bindem",
             font=("Segoe UI", 10), bg="#1e1e2e", fg="#a6adc8").pack()

    status = tk.Label(root, text="WYŁĄCZONY", font=("Segoe UI", 20, "bold"),
                      bg="#1e1e2e", fg="#f38ba8")
    status.pack(pady=14)

    bind_label = tk.Label(root, text=f"Bind: {clicker.bind_name}",
                          font=("Segoe UI", 13), bg="#1e1e2e", fg="#ffffff")
    bind_label.pack()

    waiting = {"on": False}

    def refresh():
        if clicker.enabled:
            status.config(text="WŁĄCZONY", fg="#a6e3a1")
        else:
            status.config(text="WYŁĄCZONY", fg="#f38ba8")
        bind_label.config(text=f"Bind: {clicker.bind_name}")
        clicks_label.config(text=f"Kliknięć: {clicker.clicks}")

    def on_key(event):
        if not waiting["on"]:
            return
        name = event.keysym.upper()
        if clicker.set_bind(name):
            waiting["on"] = False
            bind_btn.config(text="USTAW BIND")
            refresh()
        else:
            bind_label.config(text=f"Nieobsługiwany klawisz: {name}, spróbuj inny")

    def start_waiting():
        waiting["on"] = True
        bind_btn.config(text="Naciśnij klawisz…")
        bind_label.config(text="Czekam na klawisz z klawiatury (np. Y albo F8)…")
        root.focus_force()

    bind_btn = tk.Button(root, text="USTAW BIND", font=("Segoe UI", 13, "bold"),
                         bg="#89b4fa", fg="#1e1e2e", relief="flat",
                         padx=24, pady=10, command=start_waiting)
    bind_btn.pack(pady=10)
    root.bind("<Key>", on_key)

    tk.Label(root, text="Co ile ma klikać:", font=("Segoe UI", 11),
             bg="#1e1e2e", fg="#ffffff").pack(pady=(8, 0))
    interval_label = tk.Label(root, text=format_interval(clicker.interval),
                              font=("Segoe UI", 16, "bold"),
                              bg="#1e1e2e", fg="#f9e2af")
    interval_label.pack()

    row = tk.Frame(root, bg="#1e1e2e")
    row.pack(pady=8)
    entry_var = tk.StringVar(value="0,1")
    entry = tk.Entry(row, textvariable=entry_var, width=12,
                     font=("Segoe UI", 14), justify="center")
    entry.pack(side="left", padx=4)
    tk.Label(row, text="sekund", bg="#1e1e2e",
             fg="#a6adc8", font=("Segoe UI", 12)).pack(side="left")

    def apply_entry(*_):
        v = parse_interval(entry_var.get())
        if v is not None:
            clicker.set_interval(v)
            interval_label.config(text=format_interval(v), fg="#f9e2af")
        else:
            interval_label.config(
                text="Wpisz liczbę większą od 0, np. 0,01 albo 60",
                fg="#f38ba8")

    entry.bind("<Return>", apply_entry)
    tk.Button(row, text="Ustaw", command=apply_entry, relief="flat",
              bg="#a6e3a1", fg="#1e1e2e", padx=14).pack(side="left", padx=6)
    tk.Label(root, text="Wpisz dokładnie co ile chcesz, np. 0,01, 2 albo 60",
             bg="#1e1e2e", fg="#a6adc8", font=("Segoe UI", 9)).pack()

    clicks_label = tk.Label(root, text="Kliknięć: 0", bg="#1e1e2e",
                            fg="#a6adc8", font=("Segoe UI", 10))
    clicks_label.pack(pady=12)
    tk.Label(root, text="Bind działa też po zminimalizowaniu\n"
                        "i w innym oknie. Naciśnij bind, żeby\n"
                        "włączyć / wyłączyć klikanie.",
             bg="#1e1e2e", fg="#a6adc8", font=("Segoe UI", 9),
             justify="center").pack()

    def tick():
        refresh()
        root.after(200, tick)

    clicker.on_change = lambda: root.after(0, refresh)
    clicker.start()
    tick()
    root.mainloop()
    clicker.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
