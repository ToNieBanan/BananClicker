#!/usr/bin/env python3
"""BananClicker - auto clicker z globalnym bindem (Windows).

Bind działa także po zminimalizowaniu aplikacji i w innym oknie,
bo klawisz jest sprawdzany przez GetAsyncKeyState w osobnym wątku.
Kliknięcia myszy przez ctypes mouse_event (lewy przycisk).
"""
import ctypes
import sys
import threading
import time

VERSION = "1.0"
MIN_INTERVAL = 0.01
MAX_INTERVAL = 10.0

# Mapa nazw klawiszy tkinter -> kod wirtualny Windows (VK)
KEY_VK = {}
for _c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    KEY_VK[_c] = ord(_c)
for _d in "0123456789":
    KEY_VK[_d] = ord(_d)
for _i in range(1, 13):
    KEY_VK[f"F{_i}"] = 0x6F + _i
KEY_VK.update({
    "SPACE": 0x20, "ENTER": 0x0D, "TAB": 0x09, "ESCAPE": 0x1B,
    "SHIFT": 0x10, "CONTROL": 0x11, "ALT": 0x12,
    "LEFT": 0x25, "UP": 0x26, "RIGHT": 0x27, "DOWN": 0x28,
    "HOME": 0x24, "END": 0x23, "PRIOR": 0x21, "NEXT": 0x22,
    "INSERT": 0x2D, "DELETE": 0x2E, "BACKSPACE": 0x08,
    "CAPS_LOCK": 0x14, "NUM_LOCK": 0x90,
})


def clamp_interval(value):
    """Ogranicz interwał do zakresu 0,01–10 s."""
    try:
        v = float(str(value).replace(",", "."))
    except (TypeError, ValueError):
        return None
    return max(MIN_INTERVAL, min(MAX_INTERVAL, v))


def format_interval(v):
    return f"{v:.2f} s".replace(".", ",")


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
        v = clamp_interval(value)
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
            time.sleep(0.005)

    def start(self):
        threading.Thread(target=self.run, daemon=True).start()

    def stop(self):
        self._stop.set()


def self_test():
    c = Clicker()
    assert clamp_interval(0.001) == MIN_INTERVAL
    assert clamp_interval(99) == MAX_INTERVAL
    assert clamp_interval("0,05") == 0.05
    assert clamp_interval("abc") is None
    assert c.set_interval(10) == 10.0
    assert c.set_interval(0.01) == 0.01
    assert key_name_to_vk("Y") == ord("Y")
    assert key_name_to_vk("F8") == 0x77
    assert c.set_bind("y") and c.bind_name == "Y"
    assert c.set_bind("F8") and c.bind_vk == 0x77
    assert not c.set_bind("NIEISTNIEJE")
    assert c.toggle() is True and c.toggle() is False
    assert format_interval(0.01) == "0,01 s"
    print("BananClicker self-test: OK")
    return 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    import tkinter as tk
    from tkinter import ttk

    clicker = Clicker()
    root = tk.Tk()
    root.title("BananClicker")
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

    def on_slider(v):
        clicker.set_interval(float(v))
        interval_label.config(text=format_interval(clicker.interval))
        entry_var.set(f"{clicker.interval:.2f}")

    slider = ttk.Scale(root, from_=MIN_INTERVAL, to=MAX_INTERVAL,
                       orient="horizontal", length=320, command=on_slider)
    slider.set(clicker.interval)
    slider.pack(pady=6)

    row = tk.Frame(root, bg="#1e1e2e")
    row.pack()
    entry_var = tk.StringVar(value=f"{clicker.interval:.2f}")
    tk.Entry(row, textvariable=entry_var, width=8,
             font=("Segoe UI", 12), justify="center").pack(side="left", padx=4)
    tk.Label(row, text="sekund (0,01 – 10)", bg="#1e1e2e",
             fg="#a6adc8").pack(side="left")

    def apply_entry(*_):
        v = clamp_interval(entry_var.get())
        if v is not None:
            clicker.set_interval(v)
            slider.set(v)
            interval_label.config(text=format_interval(v))

    tk.Button(row, text="Ustaw", command=apply_entry, relief="flat",
              bg="#a6e3a1", fg="#1e1e2e", padx=14).pack(side="left", padx=6)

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
