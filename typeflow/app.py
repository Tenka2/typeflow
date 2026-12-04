"""Tkinter front-end for TypeFlow."""

from __future__ import annotations

import sys
import time
import tkinter as tk
from tkinter import font as tkfont

from . import texts, theme
from .engine import KeyResult, TypingSession
from .layout import detect_english_layout


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------
def format_time(seconds: float) -> str:
    total = max(0, int(seconds))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def _layout_switch_hint() -> str:
    if sys.platform == "darwin":
        return "Ctrl+Space"
    return "Ctrl+Shift / Alt+Shift"


def _praise(wpm: float) -> str:
    if wpm >= 80:
        return "Blazing fast."
    if wpm >= 60:
        return "Great pace."
    if wpm >= 40:
        return "Solid run."
    if wpm >= 20:
        return "Good start."
    return "Keep practising."


class TypeFlowApp:
    """The whole application: state machine + widgets."""

    def __init__(self, root: tk.Tk, text: str | None = None) -> None:
        self.root = root
        self.session = TypingSession(text or texts.random_text())
        self._rendered_text: str | None = None
        self._closed = False
        self._tick_job: str | None = None
        self._status_job: str | None = None
        self._center_job: str | None = None
        self._hint_state: str | None = None

        self._layout_is_english = detect_english_layout()

        self._setup_window()
        self._setup_fonts()
        self._build_ui()
        self._bind_events()
        self._show_startup_status()
        self._render_text_content()
        self._repaint_text()
        self._refresh_stats()
        self._draw_progress()

        self._tick()
        self.root.after(60, self._grab_focus)

    # ------------------------------------------------------------------
    # Window / fonts
    # ------------------------------------------------------------------
    def _setup_window(self) -> None:
        self.root.title("TypeFlow - English typing trainer")
        self.root.configure(bg=theme.BG)

        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        width = max(720, min(1080, screen_w - 60))
        height = max(600, min(700, screen_h - 100))
        self.root.minsize(min(900, width), min(640, height))

        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height) // 3)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.iconname("TypeFlow")

    def _setup_fonts(self) -> None:
        families = set(tkfont.families(self.root))
        self.mono = theme.pick_font(families, theme.MONO_FONTS)
        self.sans = theme.pick_font(families, theme.SANS_FONTS)

    # ------------------------------------------------------------------
    # Widgets
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        main = tk.Frame(self.root, bg=theme.BG)
        main.pack(fill="both", expand=True, padx=42, pady=(24, 16))
        self._build_header(main)
        self._build_stats(main)
        self._build_card(main)
        self._build_footer(main)
        self._build_progress(main)

    def _build_header(self, parent: tk.Frame) -> None:
        header = tk.Frame(parent, bg=theme.BG)
        header.pack(fill="x")

        brand = tk.Frame(header, bg=theme.BG)
        brand.pack(side="left")
        tk.Label(
            brand,
            text="type",
            font=(self.mono, -19, "bold"),
            fg=theme.FG,
            bg=theme.BG,
        ).pack(side="left")
        tk.Label(
            brand,
            text="flow",
            font=(self.mono, -19, "bold"),
            fg=theme.ACCENT,
            bg=theme.BG,
        ).pack(side="left")

        tk.Label(
            header,
            text="ENGLISH  ·  ONLY",
            font=(self.mono, -9, "bold"),
            fg=theme.MUTED,
            bg=theme.PANEL,
            padx=12,
            pady=6,
            highlightthickness=1,
            highlightbackground=theme.BORDER,
        ).pack(side="right")

    def _build_stats(self, parent: tk.Frame) -> None:
        row = tk.Frame(parent, bg=theme.BG)
        row.pack(fill="x", pady=(16, 14))

        specs = (
            ("time", "TIME", "0:00"),
            ("wpm", "WPM", "0"),
            ("acc", "ACCURACY", "100%"),
            ("errors", "ERRORS", "0"),
        )
        self._stat_labels: dict[str, tk.Label] = {}

        for column, (key, caption, initial) in enumerate(specs):
            cell = tk.Frame(row, bg=theme.BG)
            cell.grid(row=0, column=column, sticky="w", padx=(0, 54))
            value = tk.Label(
                cell,
                text=initial,
                font=(self.mono, -27, "bold"),
                fg=theme.FG,
                bg=theme.BG,
                anchor="w",
            )
            value.pack(anchor="w")
            tk.Label(
                cell,
                text=caption,
                font=(self.mono, -9, "bold"),
                fg=theme.MUTED,
                bg=theme.BG,
                anchor="w",
            ).pack(anchor="w", pady=(1, 0))
            self._stat_labels[key] = value

    def _build_card(self, parent: tk.Frame) -> None:
        card = tk.Frame(
            parent,
            bg=theme.PANEL,
            highlightthickness=1,
            highlightbackground=theme.BORDER,
        )
        card.pack(fill="both", expand=True)
        self.card = card

        status = tk.Frame(card, bg=theme.STATUS_BG, height=38)
        status.pack(fill="x")
        status.pack_propagate(False)
        self.status = status

        self.status_icon = tk.Label(
            status,
            text="●",
            font=(self.mono, -8),
            fg=theme.STATUS_FG,
            bg=theme.STATUS_BG,
            padx=16,
        )
        self.status_icon.pack(side="left")

        self.status_text = tk.Label(
            status,
            text="",
            font=(self.sans, -10),
            fg=theme.STATUS_FG,
            bg=theme.STATUS_BG,
            anchor="w",
        )
        self.status_text.pack(side="left", fill="x", expand=True)

        self.status_badge = tk.Label(
            status,
            text="EN",
            font=(self.mono, -9, "bold"),
            fg=theme.STATUS_FG,
            bg=theme.STATUS_BG,
            padx=16,
        )
        self.status_badge.pack(side="right")

        tk.Frame(card, bg=theme.DIVIDER, height=1).pack(fill="x")

        self.text = tk.Text(
            card,
            wrap="word",
            bg=theme.PANEL,
            width=1,
            height=1,
            fg=theme.TEXT_PENDING,
            font=(self.mono, -30),
            relief="flat",
            bd=0,
            highlightthickness=0,
            insertwidth=0,
            cursor="arrow",
            padx=46,
            pady=44,
            spacing1=0,
            spacing2=12,
            spacing3=0,
            takefocus=0,
            selectbackground=theme.PANEL,
        )
        self.text.pack(fill="both", expand=True)

        self.text.tag_configure("pending", foreground=theme.TEXT_PENDING)
        self.text.tag_configure("correct", foreground=theme.TEXT_TYPED)
        self.text.tag_configure("current", background=theme.CURRENT_BG)
        self.text.tag_configure(
            "wrong", foreground=theme.TEXT_WRONG, background=theme.WRONG_BG
        )

        self._measure_font = tkfont.Font(
            self.root, family=self.mono, size=-30
        )
        self._line_height = self._measure_font.metrics("linespace")

        self._build_result_overlay(card)

    def _build_result_overlay(self, card: tk.Frame) -> None:
        # Opaque layer that hides the practice text once a run is finished.
        self.result_backdrop = tk.Frame(card, bg=theme.PANEL)

        result = tk.Frame(
            card,
            bg=theme.RESULT_BG,
            highlightthickness=1,
            highlightbackground=theme.RESULT_BORDER,
            padx=40,
            pady=30,
        )
        self.result = result

        tk.Label(
            result,
            text="RUN COMPLETE",
            font=(self.mono, -9, "bold"),
            fg=theme.ACCENT,
            bg=theme.RESULT_BG,
        ).pack(anchor="w")

        self.result_title = tk.Label(
            result,
            text="Solid run.",
            font=(self.sans, -17, "bold"),
            fg=theme.FG,
            bg=theme.RESULT_BG,
        )
        self.result_title.pack(anchor="w", pady=(6, 2))

        wpm_row = tk.Frame(result, bg=theme.RESULT_BG)
        wpm_row.pack(anchor="w", pady=(2, 4))
        self.result_wpm = tk.Label(
            wpm_row,
            text="0",
            font=(self.mono, -46, "bold"),
            fg=theme.FG,
            bg=theme.RESULT_BG,
        )
        self.result_wpm.pack(side="left")
        tk.Label(
            wpm_row,
            text=" WPM",
            font=(self.mono, -12),
            fg=theme.MUTED,
            bg=theme.RESULT_BG,
        ).pack(side="left", pady=(0, 9))

        self.result_detail = tk.Label(
            result,
            text="",
            font=(self.mono, -10),
            fg=theme.MUTED,
            bg=theme.RESULT_BG,
        )
        self.result_detail.pack(anchor="w", pady=(0, 18))

        buttons = tk.Frame(result, bg=theme.RESULT_BG)
        buttons.pack(anchor="w", fill="x")
        retry = self._make_button(
            buttons, "TRY AGAIN  R", lambda: self._restart(True), primary=True
        )
        retry.pack(side="left")
        self._make_button(
            buttons, "NEW TEXT  TAB", lambda: self._restart(False)
        ).pack(side="left", padx=(10, 0))

    def _make_button(
        self,
        parent: tk.Widget,
        label: str,
        command,
        primary: bool = False,
    ) -> tk.Button:
        background = theme.ACCENT if primary else theme.BUTTON_BG
        foreground = theme.ACCENT_DARK if primary else theme.FG
        hover = theme.ACCENT_HOVER if primary else theme.BUTTON_HOVER
        button = tk.Button(
            parent,
            text=label,
            command=command,
            bg=background,
            fg=foreground,
            activebackground=hover,
            activeforeground=foreground,
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=18,
            pady=9,
            font=(self.mono, -9, "bold"),
            cursor="hand2",
            takefocus=0,
        )
        button.bind("<Enter>", lambda _event: button.configure(bg=hover))
        button.bind("<Leave>", lambda _event: button.configure(bg=background))
        return button

    def _build_footer(self, parent: tk.Frame) -> None:
        footer = tk.Frame(parent, bg=theme.BG, height=32)
        footer.pack(fill="x", pady=(12, 8))
        footer.pack_propagate(False)

        self.hint = tk.Label(
            footer,
            text="",
            font=(self.sans, -11),
            fg=theme.MUTED,
            bg=theme.BG,
            anchor="w",
        )
        self.hint.pack(side="left")

        tk.Label(
            footer,
            text="Ctrl+Q  quit",
            font=(self.sans, -10),
            fg=theme.FAINT,
            bg=theme.BG,
        ).pack(side="right")

    def _build_progress(self, parent: tk.Frame) -> None:
        self.progress = tk.Canvas(
            parent,
            height=3,
            bg=theme.DIVIDER,
            highlightthickness=0,
            bd=0,
        )
        self.progress.pack(fill="x")
        self._progress_rect = self.progress.create_rectangle(
            0, 0, 0, 3, fill=theme.ACCENT, width=0
        )

    def _bind_events(self) -> None:
        self.root.bind("<KeyPress>", self._on_key)
        self.root.bind("<Control-q>", lambda _event: self.close())
        if sys.platform == "darwin":
            self.root.bind("<Command-q>", lambda _event: self.close())
        self.text.bind("<Configure>", self._schedule_center, add="+")
        self.progress.bind("<Configure>", lambda _event: self._draw_progress())
        self.text.bind("<Button-1>", lambda _event: self.text.focus_set())
        self.card.bind("<Button-1>", lambda _event: self.text.focus_set())

    # ------------------------------------------------------------------
    # Status strip
    # ------------------------------------------------------------------
    def _show_startup_status(self) -> None:
        shortcut = _layout_switch_hint()
        if self._layout_is_english is False:
            self._warn_message = (
                f"Your keyboard layout is not English  ·  switch with {shortcut}"
                "  ·  Перемкніть на англійську"
            )
        else:
            self._warn_message = (
                f"Use the English keyboard layout  ·  switch with {shortcut}"
                "  ·  Перемкніть на англійську, щоб почати"
            )
        self._ok_message = f"English only  ·  {shortcut} changes the layout"
        self._error_message = (
            "Wrong keyboard layout  ·  switch to English with "
            f"{shortcut}  ·  Перемкніть на англійську"
        )
        self._set_status("warn", self._warn_message)

    def _set_status(self, kind: str, message: str) -> None:
        palettes = {
            "ok": (theme.STATUS_BG, theme.STATUS_FG, theme.STATUS_FG),
            "warn": (theme.WARN_BG, theme.WARN_FG, theme.WARN_DIM),
            "error": (theme.ERROR_BG, theme.ERROR_FG, theme.ERROR_FG),
        }
        background, foreground, badge = palettes[kind]
        self.status.configure(bg=background)
        self.status_icon.configure(bg=background, fg=foreground)
        self.status_text.configure(text=message, bg=background, fg=foreground)
        self.status_badge.configure(
            text="!" if kind == "error" else "EN",
            bg=background,
            fg=badge,
        )

    def _cancel_status_job(self) -> None:
        if self._status_job is not None:
            try:
                self.root.after_cancel(self._status_job)
            except Exception:
                pass
            self._status_job = None

    def _flash_layout_warning(self) -> None:
        self._cancel_status_job()
        self._set_status("error", self._error_message)
        self._status_job = self.root.after(2800, self._restore_status)

    def _restore_status(self) -> None:
        self._status_job = None
        if self.session.started:
            self._set_status("ok", self._ok_message)
        else:
            self._set_status("warn", self._warn_message)

    # ------------------------------------------------------------------
    # Session rendering
    # ------------------------------------------------------------------
    def _render_text_content(self) -> None:
        if self._rendered_text == self.session.text:
            return
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", self.session.text)
        self.text.configure(state="disabled")
        self._rendered_text = self.session.text
        self._schedule_center()

    def _repaint_text(self) -> None:
        widget = self.text
        for tag in ("pending", "correct", "current", "wrong"):
            widget.tag_remove(tag, "1.0", "end")

        if not self.session.text:
            return

        widget.tag_add("pending", "1.0", "end-1c")

        if self.session.index:
            end = f"1.0 + {self.session.index} chars"
            widget.tag_add("correct", "1.0", end)
            widget.tag_remove("pending", "1.0", end)

        if not self.session.finished:
            start = f"1.0 + {self.session.index} chars"
            stop = f"1.0 + {self.session.index + 1} chars"
            widget.tag_add("current", start, stop)

        if self.session.flash_index is not None:
            start = f"1.0 + {self.session.flash_index} chars"
            stop = f"1.0 + {self.session.flash_index + 1} chars"
            widget.tag_add("wrong", start, stop)

        # Tag priority: pending < correct < current < wrong.
        for tag in ("pending", "correct", "current", "wrong"):
            widget.tag_raise(tag)

    def _refresh_stats(self) -> None:
        now = time.perf_counter()
        stats = self.session.stats(now)

        self._stat_labels["time"].configure(text=format_time(stats.elapsed))
        wpm = stats.wpm if stats.finished or stats.elapsed >= 1.0 else 0.0
        self._stat_labels["wpm"].configure(text=f"{wpm:.0f}")
        self._stat_labels["acc"].configure(
            text=f"{stats.accuracy:.0f}%",
            fg=theme.ACCENT if 0 < stats.accuracy < 95 else theme.FG,
        )
        self._stat_labels["errors"].configure(
            text=str(stats.errors),
            fg=theme.TEXT_WRONG if stats.errors else theme.FG,
        )

        if stats.finished:
            state = "finished"
            hint = "R  try again      ·      Tab  new text      ·      Esc  restart"
            color = theme.MUTED
            font = (self.sans, -10)
        elif self.session.started:
            state = "running"
            hint = (
                "Tab  new text      ·      Backspace  undo      ·      Esc  restart"
            )
            color = theme.MUTED
            font = (self.sans, -10)
        else:
            state = "idle"
            hint = "If you're ready, then start typing."
            color = "#e0c983"
            font = (self.sans, -12)

        if state != self._hint_state:
            self._hint_state = state
            self.hint.configure(text=hint, fg=color, font=font)

        self._draw_progress()

    def _draw_progress(self) -> None:
        if not hasattr(self, "progress"):
            return
        width = max(1, self.progress.winfo_width())
        progress = self.session.stats().progress
        self.progress.coords(self._progress_rect, 0, 0, width * progress, 3)

    # ------------------------------------------------------------------
    # Vertical centring of the text block
    # ------------------------------------------------------------------
    def _schedule_center(self, _event=None) -> None:
        if self._center_job is not None:
            try:
                self.root.after_cancel(self._center_job)
            except Exception:
                pass
        self._center_job = self.root.after(40, self._center_text)

    def _wrapped_line_count(self, text: str, width: int) -> int:
        """Estimate Tk's word wrapping without relying on visible lines."""
        font = self._measure_font
        space = font.measure(" ")
        lines = 1
        current = 0
        for word in text.split(" "):
            word_width = font.measure(word)
            if current and current + space + word_width > width:
                lines += 1
                current = word_width
            else:
                current = current + space + word_width if current else word_width
        return lines

    def _center_text(self) -> None:
        self._center_job = None
        if not self.text.winfo_ismapped():
            return
        try:
            inner_width = self.text.winfo_width() - 2 * int(self.text.cget("padx")) - 12
        except Exception:
            return
        if inner_width < 80:
            return
        lines = self._wrapped_line_count(self.session.text, inner_width)
        content_height = lines * (self._line_height + 12)
        available = self.text.winfo_height()
        padding = max(24, (available - content_height) // 2)
        try:
            current = int(self.text.cget("pady"))
        except Exception:
            current = 44
        if abs(current - padding) > 3:
            self.text.configure(pady=padding)

    # ------------------------------------------------------------------
    # Results overlay
    # ------------------------------------------------------------------
    def _show_result(self) -> None:
        stats = self.session.stats()
        self.result_wpm.configure(text=f"{stats.wpm:.0f}")
        self.result_title.configure(text=_praise(stats.wpm))
        self.result_detail.configure(
            text=f"{stats.accuracy:.0f}% accuracy   ·   {stats.errors} errors   ·   "
            f"{format_time(stats.elapsed)}"
        )
        self.result_backdrop.place(
            x=0, y=39, relwidth=1.0, relheight=1.0, height=-39
        )
        self.result_backdrop.lift()
        self.result.place(relx=0.5, rely=0.5, anchor="center")
        self.result.lift()
        self._set_status("ok", "Run complete  ·  R to try again  ·  Tab for a new text")

    def _hide_result(self) -> None:
        self.result.place_forget()
        self.result_backdrop.place_forget()

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def _restart(self, same_text: bool) -> None:
        text = (
            self.session.text
            if same_text
            else texts.random_text(exclude=self.session.text)
        )
        self.session = TypingSession(text)
        self._hide_result()
        self._render_text_content()
        self._repaint_text()
        self._refresh_stats()
        self._cancel_status_job()
        self._set_status("ok", self._ok_message)
        self._grab_focus()

    def _grab_focus(self) -> None:
        if self._closed:
            return
        self.root.focus_force()
        self.text.focus_set()

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        for job in (self._tick_job, self._status_job, self._center_job):
            if job is not None:
                try:
                    self.root.after_cancel(job)
                except Exception:
                    pass
        self.root.destroy()

    # ------------------------------------------------------------------
    # Events
    # ------------------------------------------------------------------
    def _on_key(self, event: tk.Event) -> str:
        if self._closed:
            return "break"

        keysym = event.keysym

        if keysym in ("Tab", "ISO_Left_Tab"):
            self._restart(same_text=False)
            return "break"

        if keysym == "Escape":
            self._restart(same_text=True)
            return "break"

        if keysym in ("Return", "KP_Enter"):
            if self.session.finished:
                self._restart(same_text=False)
            return "break"

        if keysym == "BackSpace":
            if self.session.backspace():
                self._hide_result()
                self._repaint_text()
                self._refresh_stats()
            return "break"

        if self.session.finished:
            if keysym.lower() == "r":
                self._restart(same_text=True)
            return "break"

        char = event.char
        if not char:
            return "break"

        result = self.session.press(char)

        if result is KeyResult.LAYOUT:
            self._flash_layout_warning()
            return "break"

        if result is KeyResult.IGNORED:
            return "break"

        if result is KeyResult.WRONG:
            self._repaint_text()
            self._refresh_stats()
            return "break"

        # CORRECT or FINISHED
        self._cancel_status_job()
        self._set_status("ok", self._ok_message)
        self._repaint_text()
        self._refresh_stats()

        if result is KeyResult.FINISHED:
            self._show_result()

        return "break"

    # ------------------------------------------------------------------
    # Clock
    # ------------------------------------------------------------------
    def _tick(self) -> None:
        if self._closed:
            return
        if self.session.clear_expired_flash():
            self._repaint_text()
        self._refresh_stats()
        self._tick_job = self.root.after(100, self._tick)


# ----------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------
def _enable_windows_dpi_awareness() -> None:
    if not sys.platform.startswith("win"):
        return
    try:
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # type: ignore[attr-defined]
    except Exception:
        pass


def launch(text: str | None = None) -> int:
    """Open the trainer and block until the window is closed."""
    _enable_windows_dpi_awareness()

    try:
        root = tk.Tk()
    except tk.TclError as exc:
        print(f"Could not open a window: {exc}", file=sys.stderr)
        return 1

    app = TypeFlowApp(root, text=text)
    try:
        root.mainloop()
    finally:
        if not app._closed:
            app._closed = True
            try:
                root.destroy()
            except Exception:
                pass
    return 0
