import tkinter as tk
from tkinter import ttk


work_min = 25
short_break_min = 5
long_break_min = 15
cycles_before_long_break = 4


class Pomodoro(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pomodoro Timer")
        self.geometry("420x320")
        self.minsize(380, 280)

        self.style = ttk.Style(self)
        if "clam" in self.style.theme_names():
            self.style.theme_use("clam")

        self._make_styles()
        self._build_ui()

        self.after_id = None
        self.is_running = False

        self.cycle_count = 0  # completed work sessions
        self.mode = "Work"    # Work / Short Break / Long Break

        self.total_seconds = work_min * 60
        self.remaining_seconds = self.total_seconds
        self._update_display()

    def _make_styles(self):
        self.option_add("*Font", ("Segoe UI", 11))
        self.style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"))
        self.style.configure("Mode.TLabel", font=("Segoe UI", 12, "bold"))
        self.style.configure("Time.TLabel", font=("Segoe UI", 44, "bold"))
        self.style.configure("Primary.TButton", padding=(12, 8), font=("Segoe UI", 11, "bold"))
        self.style.configure("Ghost.TButton", padding=(12, 8))

    def _build_ui(self):
        outer = ttk.Frame(self, padding=16)
        outer.pack(fill="both", expand=True)

        ttk.Label(outer, text="Pomodoro", style="Header.TLabel").pack(anchor="w")
        self.mode_var = tk.StringVar(value="Work")
        ttk.Label(outer, textvariable=self.mode_var, style="Mode.TLabel").pack(anchor="w", pady=(2, 10))

        card = ttk.Frame(outer, padding=16)
        card.pack(fill="both", expand=True)

        self.time_var = tk.StringVar(value="25:00")
        ttk.Label(card, textvariable=self.time_var, style="Time.TLabel").pack(pady=(6, 4))

        self.progress = ttk.Progressbar(card, mode="determinate", maximum=1.0)
        self.progress.pack(fill="x", pady=(8, 10))

        self.info_var = tk.StringVar(value="Cycle: 0 / 4 (long break after 4 work sessions)")
        ttk.Label(card, textvariable=self.info_var).pack()

        # Controls
        controls = ttk.Frame(outer)
        controls.pack(fill="x", pady=(12, 0))

        self.start_btn = ttk.Button(controls, text="Start", style="Primary.TButton", command=self.start_pause)
        self.start_btn.pack(side="left")

        ttk.Button(controls, text="Reset", style="Ghost.TButton", command=self.reset).pack(side="left", padx=8)
        ttk.Button(controls, text="Skip", style="Ghost.TButton", command=self.skip).pack(side="left")

        ttk.Button(controls, text="Quit", style="Ghost.TButton", command=self.destroy).pack(side="right")

        # Settings row
        settings = ttk.Frame(outer)
        settings.pack(fill="x", pady=(10, 0))

        ttk.Label(settings, text="Work").pack(side="left")
        self.work_var = tk.IntVar(value=work_min)
        ttk.Spinbox(settings, from_=1, to=120, textvariable=self.work_var, width=4, command=self.apply_settings).pack(
            side="left", padx=(6, 14)
        )

        ttk.Label(settings, text="Short").pack(side="left")
        self.short_var = tk.IntVar(value=short_break_min)
        ttk.Spinbox(settings, from_=1, to=60, textvariable=self.short_var, width=4, command=self.apply_settings).pack(
            side="left", padx=(6, 14)
        )

        ttk.Label(settings, text="Long").pack(side="left")
        self.long_var = tk.IntVar(value=long_break_min)
        ttk.Spinbox(settings, from_=1, to=120, textvariable=self.long_var, width=4, command=self.apply_settings).pack(
            side="left", padx=(6, 0)
        )

    def _format_time(self, seconds: int) -> str:
        m = seconds // 60
        s = seconds % 60
        return f"{m:02d}:{s:02d}"

    def _update_display(self):
        self.time_var.set(self._format_time(self.remaining_seconds))
        self.mode_var.set(self.mode)

        # Progress is (elapsed / total)
        if self.total_seconds > 0:
            elapsed = self.total_seconds - self.remaining_seconds
            self.progress["value"] = elapsed / self.total_seconds
        else:
            self.progress["value"] = 0

        self.info_var.set(f"Cycle: {self.cycle_count} / {cycles_before_long_break} "
                          f"(long break after {cycles_before_long_break} work sessions)")

    def apply_settings(self):
        if self.is_running:
            return


        self._set_mode(self.mode)

    def _set_mode(self, mode: str):
        self.mode = mode
        if mode == "Work":
            self.total_seconds = int(self.work_var.get()) * 60
        elif mode == "Short Break":
            self.total_seconds = int(self.short_var.get()) * 60
        else:
            self.total_seconds = int(self.long_var.get()) * 60

        self.remaining_seconds = self.total_seconds
        self._update_display()

    def start_pause(self):
        if not self.is_running:
            self.is_running = True
            self.start_btn.config(text="Pause")
            self._tick()
        else:
            self.is_running = False
            self.start_btn.config(text="Start")
            if self.after_id is not None:
                self.after_cancel(self.after_id)
                self.after_id = None

    def reset(self):
        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None
        self.is_running = False
        self.start_btn.config(text="Start")
        self._set_mode("Work")

    def skip(self):
        self._finish_session()

    def _tick(self):
        if not self.is_running:
            return

        if self.remaining_seconds <= 0:
            self._finish_session()
            return

        self.remaining_seconds -= 1
        self._update_display()
        self.after_id = self.after(1000, self._tick)

    def _finish_session(self):
        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None

        try:
            self.bell()
        except Exception:
            pass

        # Decide next mode
        if self.mode == "Work":
            self.cycle_count += 1
            if self.cycle_count % cycles_before_long_break == 0:
                self._set_mode("Long Break")
            else:
                self._set_mode("Short Break")
        else:
            self._set_mode("Work")

        if self.is_running:
            self._tick()
        else:
            self._update_display()


if __name__ == "__main__":
    Pomodoro().mainloop()
