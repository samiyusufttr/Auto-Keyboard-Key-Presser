# -*- coding: utf-8 -*-
"""
Klavye Otomatik Tuş Basıcı (v3 - çok dilli, Razer Synapse tarzı arayüz)
--------------------------------------------------------------------------
- Ortalanmış, gerçek klavye gibi görünen (ok tuşları gerçek yerinde) klavye görseli.
- %60 / %65 / %75 / %80 (TKL) / %100 (Full) klavye boyutu seçenekleri.
- Dil seçimi: Türkçe / English / Español / العربية.
- Tek veya birden fazla tuş seçilebilir, tek tıkla temizlenebilir.
- "Basılı Tut" veya "Aralıklı Bas" (saniye girilebilir) modları.
- Çalışırken canlı sayaç: kaç kez basıldığı ya da ne kadar süredir basılı tutulduğu.
- Kullanıcının kendi belirlediği bir kısayol tuşuyla arka planda başlat/durdur.
- İsim + renk + boyut ile sınırsız profil kaydetme (kalıcı, profiller.json).

Gereksinim:
    pip install keyboard
"""

import json
import os
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, colorchooser

try:
    import keyboard
except ImportError:
    raise SystemExit(
        "Bu program 'keyboard' kütüphanesine ihtiyaç duyuyor.\n"
        "Kurmak için terminalde şunu çalıştırın:\n\n    pip install keyboard\n"
    )

PROFILE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "profiller.json")

# ---------------------------------------------------------------------------
# Renk paleti (Razer Synapse esintili koyu tema)
# ---------------------------------------------------------------------------
BG_MAIN = "#0b0d10"
BG_PANEL = "#14171c"
BG_PANEL_ALT = "#1b1f26"
BORDER = "#262b33"
ACCENT = "#44d62c"
ACCENT_DIM = "#2c8e1c"
ACCENT_PULSE = "#1f6b16"
TEXT_PRIMARY = "#eef0f2"
TEXT_SECONDARY = "#8b929c"
KEY_BG = "#1c2128"
KEY_BG_HOVER = "#272e37"
KEY_SELECTED = ACCENT
KEY_TEXT = "#dfe3e8"
KEY_TEXT_SELECTED = "#0b0d10"
DANGER = "#e5484d"
INFO = "#3b82f6"

UNIT = 34
KEY_GAP = 5
BLOCK_GAP = 0.45

SIZES = ["%60", "%65", "%75", "%80 (TKL)", "%100 (Full)"]
LANGUAGES = [("tr", "Türkçe"), ("en", "English"), ("es", "Español"), ("ar", "العربية")]

# ---------------------------------------------------------------------------
# Çeviriler
# ---------------------------------------------------------------------------
TR = {
    "app_title": "\u2328  KLAVYE OTOMATİK BASICI",
    "status_stopped": "\u25cf  DURDU",
    "status_running": "\u25cf  ÇALIŞIYOR",
    "lang_label": "Dil:",
    "size_label": "Klavye Boyutu:",
    "no_key_selected": "Seçili tuş yok",
    "selected_prefix": "Seçili:",
    "clear_selection": "Temizle",
    "section_mode": "BASIŞ MODU",
    "mode_hold": "Basılı Tut",
    "mode_interval": "Aralıklı Bas",
    "interval_label": "Aralık (saniye)",
    "section_hotkey": "BAŞLAT / DURDUR KISAYOLU",
    "assign_key": "Tuş Ata",
    "listening_key": "...",
    "start_stop_now": "\u25b6  ŞİMDİ BAŞLAT / DURDUR",
    "section_profiles": "KAYITLI MODLAR (PROFİLLER)",
    "load_btn": "Yükle",
    "delete_btn": "Sil",
    "section_save": "YENİ PROFİL KAYDET",
    "name_label": "İsim",
    "color_label": "Renk",
    "pick_color": "Renk Seç",
    "save_profile_btn": "Bu Ayarları Profil Olarak Kaydet",
    "warn_title": "Uyarı",
    "warn_select_key": "Önce en az bir tuş seçmelisiniz.",
    "warn_valid_seconds": "Geçerli bir saniye değeri girin.",
    "error_title": "Hata",
    "error_hotkey": "Kısayol tuşu ayarlanamadı: {e}",
    "warn_profile_name": "Profile bir isim verin.",
    "warn_profile_keys": "Kaydetmeden önce en az bir tuş seçin.",
    "saved_title": "Kaydedildi",
    "saved_msg_tpl": "'{name}' profili kaydedildi.",
    "warn_select_profile": "Önce listeden bir profil seçin.",
    "confirm_title": "Onay",
    "confirm_delete_tpl": "'{name}' profilini silmek istiyor musunuz?",
    "press_count_tpl": "Basış: {n}",
    "held_time_tpl": "Süre: {s} sn",
}

EN = {
    "app_title": "\u2328  KEYBOARD AUTO PRESSER",
    "status_stopped": "\u25cf  STOPPED",
    "status_running": "\u25cf  RUNNING",
    "lang_label": "Language:",
    "size_label": "Keyboard Size:",
    "no_key_selected": "No key selected",
    "selected_prefix": "Selected:",
    "clear_selection": "Clear",
    "section_mode": "PRESS MODE",
    "mode_hold": "Hold Down",
    "mode_interval": "Press at Interval",
    "interval_label": "Interval (seconds)",
    "section_hotkey": "START / STOP SHORTCUT",
    "assign_key": "Assign Key",
    "listening_key": "...",
    "start_stop_now": "\u25b6  START / STOP NOW",
    "section_profiles": "SAVED MODES (PROFILES)",
    "load_btn": "Load",
    "delete_btn": "Delete",
    "section_save": "SAVE NEW PROFILE",
    "name_label": "Name",
    "color_label": "Color",
    "pick_color": "Pick Color",
    "save_profile_btn": "Save These Settings as Profile",
    "warn_title": "Warning",
    "warn_select_key": "You must select at least one key first.",
    "warn_valid_seconds": "Enter a valid number of seconds.",
    "error_title": "Error",
    "error_hotkey": "Could not set shortcut key: {e}",
    "warn_profile_name": "Give the profile a name.",
    "warn_profile_keys": "Select at least one key before saving.",
    "saved_title": "Saved",
    "saved_msg_tpl": "Profile '{name}' has been saved.",
    "warn_select_profile": "Select a profile from the list first.",
    "confirm_title": "Confirm",
    "confirm_delete_tpl": "Do you want to delete the profile '{name}'?",
    "press_count_tpl": "Presses: {n}",
    "held_time_tpl": "Time: {s}s",
}

ES = {
    "app_title": "\u2328  PULSADOR AUTOMÁTICO DE TECLADO",
    "status_stopped": "\u25cf  DETENIDO",
    "status_running": "\u25cf  EN EJECUCIÓN",
    "lang_label": "Idioma:",
    "size_label": "Tamaño de Teclado:",
    "no_key_selected": "Ninguna tecla seleccionada",
    "selected_prefix": "Seleccionado:",
    "clear_selection": "Limpiar",
    "section_mode": "MODO DE PULSACIÓN",
    "mode_hold": "Mantener Pulsado",
    "mode_interval": "Pulsar por Intervalo",
    "interval_label": "Intervalo (segundos)",
    "section_hotkey": "ATAJO DE INICIO / PARADA",
    "assign_key": "Asignar Tecla",
    "listening_key": "...",
    "start_stop_now": "\u25b6  INICIAR / DETENER AHORA",
    "section_profiles": "MODOS GUARDADOS (PERFILES)",
    "load_btn": "Cargar",
    "delete_btn": "Eliminar",
    "section_save": "GUARDAR NUEVO PERFIL",
    "name_label": "Nombre",
    "color_label": "Color",
    "pick_color": "Elegir Color",
    "save_profile_btn": "Guardar Estos Ajustes como Perfil",
    "warn_title": "Advertencia",
    "warn_select_key": "Primero debes seleccionar al menos una tecla.",
    "warn_valid_seconds": "Introduce un valor de segundos válido.",
    "error_title": "Error",
    "error_hotkey": "No se pudo asignar la tecla de acceso rápido: {e}",
    "warn_profile_name": "Ponle un nombre al perfil.",
    "warn_profile_keys": "Selecciona al menos una tecla antes de guardar.",
    "saved_title": "Guardado",
    "saved_msg_tpl": "Se guardó el perfil '{name}'.",
    "warn_select_profile": "Selecciona primero un perfil de la lista.",
    "confirm_title": "Confirmar",
    "confirm_delete_tpl": "¿Deseas eliminar el perfil '{name}'?",
    "press_count_tpl": "Pulsaciones: {n}",
    "held_time_tpl": "Tiempo: {s}s",
}

AR = {
    "app_title": "\u2328  الضاغط التلقائي للوحة المفاتيح",
    "status_stopped": "\u25cf  متوقف",
    "status_running": "\u25cf  يعمل",
    "lang_label": ":اللغة",
    "size_label": ":حجم لوحة المفاتيح",
    "no_key_selected": "لا يوجد مفتاح محدد",
    "selected_prefix": ":المحدد",
    "clear_selection": "مسح",
    "section_mode": "وضع الضغط",
    "mode_hold": "استمرار الضغط",
    "mode_interval": "ضغط بفواصل زمنية",
    "interval_label": "الفاصل الزمني (ثانية)",
    "section_hotkey": "اختصار البدء / الإيقاف",
    "assign_key": "تعيين مفتاح",
    "listening_key": "...",
    "start_stop_now": "\u25b6  بدء / إيقاف الآن",
    "section_profiles": "الأوضاع المحفوظة (الملفات)",
    "load_btn": "تحميل",
    "delete_btn": "حذف",
    "section_save": "حفظ ملف جديد",
    "name_label": "الاسم",
    "color_label": "اللون",
    "pick_color": "اختيار اللون",
    "save_profile_btn": "حفظ هذه الإعدادات كملف",
    "warn_title": "تحذير",
    "warn_select_key": ".يجب عليك اختيار مفتاح واحد على الأقل أولاً",
    "warn_valid_seconds": ".أدخل قيمة صحيحة بالثواني",
    "error_title": "خطأ",
    "error_hotkey": "{e} :تعذر تعيين مفتاح الاختصار",
    "warn_profile_name": ".أعط الملف اسمًا",
    "warn_profile_keys": ".اختر مفتاحًا واحدًا على الأقل قبل الحفظ",
    "saved_title": "تم الحفظ",
    "saved_msg_tpl": ".تم حفظ الملف '{name}'",
    "warn_select_profile": ".اختر ملفًا من القائمة أولاً",
    "confirm_title": "تأكيد",
    "confirm_delete_tpl": "هل تريد حذف الملف '{name}'؟",
    "press_count_tpl": "الضغطات: {n}",
    "held_time_tpl": "المدة: {s} ث",
}

TRANSLATIONS = {"tr": TR, "en": EN, "es": ES, "ar": AR}


def _row(items, x0, y0):
    out = []
    cx = x0
    for label, name, w in items:
        if name is not None:
            out.append((label, name, cx, y0, w, 1))
        cx += w
    return out


def main_block(x0, y0):
    keys = []
    keys += _row([("`", "`", 1), ("1", "1", 1), ("2", "2", 1), ("3", "3", 1), ("4", "4", 1),
                  ("5", "5", 1), ("6", "6", 1), ("7", "7", 1), ("8", "8", 1), ("9", "9", 1),
                  ("0", "0", 1), ("-", "-", 1), ("=", "=", 1), ("Backspace", "backspace", 2)], x0, y0)
    keys += _row([("Tab", "tab", 1.5), ("Q", "q", 1), ("W", "w", 1), ("E", "e", 1), ("R", "r", 1),
                  ("T", "t", 1), ("Y", "y", 1), ("U", "u", 1), ("I", "i", 1), ("O", "o", 1),
                  ("P", "p", 1), ("[", "[", 1), ("]", "]", 1), ("\\", "\\", 1.5)], x0, y0 + 1)
    keys += _row([("Caps", "caps lock", 1.75), ("A", "a", 1), ("S", "s", 1), ("D", "d", 1),
                  ("F", "f", 1), ("G", "g", 1), ("H", "h", 1), ("J", "j", 1), ("K", "k", 1),
                  ("L", "l", 1), (";", ";", 1), ("'", "'", 1), ("Enter", "enter", 2.25)], x0, y0 + 2)
    keys += _row([("Shift", "shift", 2.25), ("Z", "z", 1), ("X", "x", 1), ("C", "c", 1),
                  ("V", "v", 1), ("B", "b", 1), ("N", "n", 1), ("M", "m", 1), (",", ",", 1),
                  (".", ".", 1), ("/", "/", 1), ("Shift", "shift", 2.75)], x0, y0 + 3)
    keys += _row([("Ctrl", "ctrl", 1.5), ("Win", "windows", 1.25), ("Alt", "alt", 1.25),
                  ("Space", "space", 6.5), ("Alt", "alt", 1.25), ("Win", "windows", 1.25),
                  ("Ctrl", "ctrl", 1.5)], x0, y0 + 4)
    return keys, 15.0, 5


def frow_block(x0, y0, compact=False):
    gap = 0.5 if not compact else 0.25
    keys = _row([("Esc", "esc", 1), ("", None, 1),
                 ("F1", "f1", 1), ("F2", "f2", 1), ("F3", "f3", 1), ("F4", "f4", 1), ("", None, gap),
                 ("F5", "f5", 1), ("F6", "f6", 1), ("F7", "f7", 1), ("F8", "f8", 1), ("", None, gap),
                 ("F9", "f9", 1), ("F10", "f10", 1), ("F11", "f11", 1), ("F12", "f12", 1)], x0, y0)
    return keys, 1


def nav_block(x0, y0):
    keys = [
        ("Ins", "insert", x0, y0, 1, 1), ("Home", "home", x0 + 1, y0, 1, 1), ("PgUp", "page up", x0 + 2, y0, 1, 1),
        ("Del", "delete", x0, y0 + 1, 1, 1), ("End", "end", x0 + 1, y0 + 1, 1, 1), ("PgDn", "page down", x0 + 2, y0 + 1, 1, 1),
    ]
    return keys, 3, 2


def arrow_block(x0, y0):
    keys = [
        ("\u2191", "up", x0 + 1, y0, 1, 1),
        ("\u2190", "left", x0, y0 + 1, 1, 1), ("\u2193", "down", x0 + 1, y0 + 1, 1, 1), ("\u2192", "right", x0 + 2, y0 + 1, 1, 1),
    ]
    return keys, 3, 2


def numpad_block(x0, y0):
    keys = [
        ("Num", "num lock", x0, y0, 1, 1), ("/", "num divide", x0 + 1, y0, 1, 1),
        ("*", "num multiply", x0 + 2, y0, 1, 1), ("-", "num minus", x0 + 3, y0, 1, 1),
        ("7", "num 7", x0, y0 + 1, 1, 1), ("8", "num 8", x0 + 1, y0 + 1, 1, 1),
        ("9", "num 9", x0 + 2, y0 + 1, 1, 1), ("+", "num plus", x0 + 3, y0 + 1, 1, 2),
        ("4", "num 4", x0, y0 + 2, 1, 1), ("5", "num 5", x0 + 1, y0 + 2, 1, 1), ("6", "num 6", x0 + 2, y0 + 2, 1, 1),
        ("1", "num 1", x0, y0 + 3, 1, 1), ("2", "num 2", x0 + 1, y0 + 3, 1, 1), ("3", "num 3", x0 + 2, y0 + 3, 1, 1),
        ("Enter", "num enter", x0 + 3, y0 + 3, 1, 2),
        ("0", "num 0", x0, y0 + 4, 2, 1), (".", ".", x0 + 2, y0 + 4, 1, 1),
    ]
    return keys, 4, 5


def build_layout(size):
    has_frow = size in ("%75", "%80 (TKL)", "%100 (Full)")
    has_nav = size in ("%75", "%80 (TKL)", "%100 (Full)")
    has_arrows = size in ("%65", "%75", "%80 (TKL)", "%100 (Full)")
    has_numpad = size == "%100 (Full)"
    compact = size == "%75"

    all_keys = []
    y = 0.0
    if has_frow:
        fkeys, fh = frow_block(0, 0, compact=compact)
        all_keys += fkeys
        y = fh + (0.35 if compact else 0.5)

    mkeys, mw, mh = main_block(0, y)
    all_keys += mkeys
    main_bottom = y + mh
    x_cursor = mw + BLOCK_GAP

    if has_nav:
        nkeys, nw, nh = nav_block(x_cursor, y)
        all_keys += nkeys
        x_cursor += nw + BLOCK_GAP

    if has_arrows:
        akeys, aw, ah = arrow_block(x_cursor, main_bottom - 2)
        all_keys += akeys
        x_cursor += aw + BLOCK_GAP

    if has_numpad:
        pkeys, pw, ph = numpad_block(x_cursor, y)
        all_keys += pkeys
        x_cursor += pw

    total_w = x_cursor
    total_h = main_bottom
    return all_keys, total_w, total_h


def rounded_rect(canvas, x1, y1, x2, y2, radius=7, **kwargs):
    points = [
        x1 + radius, y1, x2 - radius, y1, x2, y1, x2, y1 + radius,
        x2, y2 - radius, x2, y2, x2 - radius, y2, x1 + radius, y2,
        x1, y2, x1, y2 - radius, x1, y1 + radius, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, splinesteps=12, **kwargs)


class KlavyeOtomatikBasici:
    def __init__(self, root):
        self.root = root
        self.root.configure(bg=BG_MAIN)
        self.root.geometry("1300x730")
        self.root.minsize(1080, 640)

        self._setup_ttk_style()

        self.lang = "tr"
        self.selected_keys = []
        self.key_items = {}
        self.current_size = tk.StringVar(value="%100 (Full)")
        self.mode = "interval"
        self.interval_var = tk.DoubleVar(value=3.0)
        self.hotkey_var = tk.StringVar(value="f6")
        self.is_running = False
        self.stop_event = threading.Event()
        self.worker_thread = None
        self.listening_for_hotkey = False
        self.registered_hotkey_handle = None
        self.press_count = 0
        self.hold_start_time = None
        self._pulse_on = True

        self.profiles = self.load_profiles()

        self._build_ui()
        self._redraw_keyboard()
        self._register_hotkey(self.hotkey_var.get())

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------
    def t(self, key, **kwargs):
        text = TRANSLATIONS[self.lang].get(key, key)
        if kwargs:
            try:
                text = text.format(**kwargs)
            except Exception:
                pass
        return text

    def _setup_ttk_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TCombobox", fieldbackground=KEY_BG, background=BG_PANEL_ALT,
                         foreground=TEXT_PRIMARY, arrowcolor=TEXT_PRIMARY, bordercolor=BORDER,
                         lightcolor=BG_PANEL_ALT, darkcolor=BG_PANEL_ALT)
        style.map("TCombobox", fieldbackground=[("readonly", KEY_BG)],
                   selectbackground=[("readonly", KEY_BG)], selectforeground=[("readonly", TEXT_PRIMARY)])
        style.configure("TSeparator", background=BORDER)

    # ------------------------------------------------------------------
    # Arayüz
    # ------------------------------------------------------------------
    def _build_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.title(self.t("app_title").strip("\u2328  "))

        header = tk.Frame(self.root, bg=BG_MAIN, height=56)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        tk.Label(header, text=self.t("app_title"), bg=BG_MAIN, fg=ACCENT,
                 font=("Segoe UI", 15, "bold")).pack(side="left", padx=20, pady=10)

        right_header = tk.Frame(header, bg=BG_MAIN)
        right_header.pack(side="right", padx=20)

        self.live_label = tk.Label(right_header, text="", bg=BG_MAIN, fg=TEXT_SECONDARY,
                                     font=("Consolas", 10))
        self.live_label.pack(side="left", padx=(0, 16))

        self.status_dot = tk.Label(right_header, bg=BG_MAIN,
                                     text=self.t("status_running") if self.is_running else self.t("status_stopped"),
                                     fg=ACCENT if self.is_running else DANGER,
                                     font=("Segoe UI", 11, "bold"))
        self.status_dot.pack(side="left", padx=(0, 20))

        tk.Label(right_header, text=self.t("lang_label"), bg=BG_MAIN, fg=TEXT_SECONDARY,
                 font=("Segoe UI", 10)).pack(side="left", padx=(0, 6))
        self.lang_combo = ttk.Combobox(right_header, values=[name for _, name in LANGUAGES],
                                         state="readonly", width=10, font=("Segoe UI", 10))
        self.lang_combo.set(dict(LANGUAGES)[self.lang])
        self.lang_combo.pack(side="left")
        self.lang_combo.bind("<<ComboboxSelected>>", self._on_language_change)

        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x")

        body = tk.Frame(self.root, bg=BG_MAIN)
        body.pack(fill="both", expand=True)

        left = tk.Frame(body, bg=BG_MAIN)
        left.pack(side="left", fill="both", expand=True)

        top_bar = tk.Frame(left, bg=BG_MAIN)
        top_bar.pack(fill="x", padx=24, pady=(18, 4))
        tk.Label(top_bar, text=self.t("size_label"), bg=BG_MAIN, fg=TEXT_SECONDARY,
                 font=("Segoe UI", 10)).pack(side="left")
        self.size_combo = ttk.Combobox(top_bar, textvariable=self.current_size, values=SIZES,
                                         state="readonly", width=14, font=("Segoe UI", 10))
        self.size_combo.pack(side="left", padx=10)
        self.size_combo.bind("<<ComboboxSelected>>", lambda e: self._redraw_keyboard(clear_selection=True))

        right_top = tk.Frame(top_bar, bg=BG_MAIN)
        right_top.pack(side="right")
        self.selection_label = tk.Label(right_top, text=self.t("no_key_selected"), bg=BG_MAIN, fg=ACCENT,
                                          font=("Segoe UI", 10, "bold"))
        self.selection_label.pack(side="left", padx=(0, 12))
        self._flat_button(right_top, self.t("clear_selection"), self._clear_selection, bg=BG_PANEL_ALT,
                            fg=TEXT_SECONDARY, hover=KEY_BG_HOVER, font=("Segoe UI", 9)).pack(side="left", ipadx=6, ipady=2)

        canvas_holder = tk.Frame(left, bg=BG_MAIN)
        canvas_holder.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(canvas_holder, bg=BG_MAIN, highlightthickness=0)
        self.canvas.pack(expand=True)

        side = tk.Frame(body, bg=BG_PANEL, width=360)
        side.pack(side="right", fill="y")
        side.pack_propagate(False)

        sc = ScrollableFrame(side, bg=BG_PANEL)
        sc.pack(fill="both", expand=True)
        s = sc.inner

        self._section_title(s, self.t("section_mode"))
        mode_row = tk.Frame(s, bg=BG_PANEL)
        mode_row.pack(fill="x", padx=20, pady=(2, 10))
        self.hold_btn = self._segment_button(mode_row, self.t("mode_hold"), lambda: self._set_mode("hold"))
        self.interval_btn = self._segment_button(mode_row, self.t("mode_interval"), lambda: self._set_mode("interval"))
        self.hold_btn.pack(side="left", fill="x", expand=True, padx=(0, 4))
        self.interval_btn.pack(side="left", fill="x", expand=True, padx=(4, 0))

        interval_card = self._card(s)
        interval_row = tk.Frame(interval_card, bg=BG_PANEL_ALT)
        interval_row.pack(fill="x", padx=14, pady=12)
        tk.Label(interval_row, text=self.t("interval_label"), bg=BG_PANEL_ALT, fg=TEXT_SECONDARY,
                 font=("Segoe UI", 9)).pack(side="left")
        self.interval_entry = tk.Entry(interval_row, textvariable=self.interval_var, width=8,
                                         bg=KEY_BG, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY,
                                         relief="flat", justify="center", font=("Segoe UI", 10))
        self.interval_entry.pack(side="right", ipady=4)

        self._section_title(s, self.t("section_hotkey"))
        hotkey_card = self._card(s)
        hk_row = tk.Frame(hotkey_card, bg=BG_PANEL_ALT)
        hk_row.pack(fill="x", padx=14, pady=12)
        self.hotkey_display = tk.Label(hk_row, textvariable=self.hotkey_var, bg=KEY_BG, fg=ACCENT,
                                         font=("Consolas", 12, "bold"), width=10)
        self.hotkey_display.pack(side="left", ipady=6)
        self._flat_button(hk_row, self.t("assign_key"), self._start_hotkey_listen, bg=BG_PANEL_ALT,
                            fg=TEXT_PRIMARY, hover=KEY_BG_HOVER).pack(side="right")

        self._flat_button(s, self.t("start_stop_now"), self._toggle_run,
                            bg=ACCENT, fg="#06210a", hover="#57e043",
                            font=("Segoe UI", 11, "bold")).pack(fill="x", padx=20, pady=(14, 6), ipady=8)

        ttk.Separator(s, orient="horizontal").pack(fill="x", padx=20, pady=14)

        self._section_title(s, self.t("section_profiles"))
        self.profile_listbox = tk.Listbox(s, bg=KEY_BG, fg=TEXT_PRIMARY, selectbackground=ACCENT,
                                            selectforeground="#06210a", height=7, bd=0,
                                            highlightthickness=1, highlightbackground=BORDER,
                                            font=("Segoe UI", 10), activestyle="none")
        self.profile_listbox.pack(fill="x", padx=20, pady=(4, 8))
        self._refresh_profile_list()

        profile_btns = tk.Frame(s, bg=BG_PANEL)
        profile_btns.pack(fill="x", padx=20, pady=(0, 4))
        self._flat_button(profile_btns, self.t("load_btn"), self._load_selected_profile, bg=INFO, fg="#ffffff",
                            hover="#5a97f5").pack(side="left", fill="x", expand=True, padx=(0, 4))
        self._flat_button(profile_btns, self.t("delete_btn"), self._delete_selected_profile, bg=DANGER, fg="#ffffff",
                            hover="#f16a6e").pack(side="left", fill="x", expand=True, padx=(4, 0))

        self._section_title(s, self.t("section_save"))
        save_card = self._card(s)

        name_row = tk.Frame(save_card, bg=BG_PANEL_ALT)
        name_row.pack(fill="x", padx=14, pady=(12, 6))
        tk.Label(name_row, text=self.t("name_label"), bg=BG_PANEL_ALT, fg=TEXT_SECONDARY,
                 font=("Segoe UI", 9)).pack(anchor="w")
        self.profile_name_entry = tk.Entry(name_row, bg=KEY_BG, fg=TEXT_PRIMARY,
                                             insertbackground=TEXT_PRIMARY, relief="flat",
                                             font=("Segoe UI", 10))
        self.profile_name_entry.pack(fill="x", ipady=5, pady=(3, 0))

        color_row = tk.Frame(save_card, bg=BG_PANEL_ALT)
        color_row.pack(fill="x", padx=14, pady=6)
        tk.Label(color_row, text=self.t("color_label"), bg=BG_PANEL_ALT, fg=TEXT_SECONDARY,
                 font=("Segoe UI", 9)).pack(side="left")
        if not hasattr(self, "selected_color"):
            self.selected_color = ACCENT
        self.color_preview = tk.Label(color_row, bg=self.selected_color, width=3)
        self.color_preview.pack(side="right", padx=(8, 0), ipady=6)
        self._flat_button(color_row, self.t("pick_color"), self._pick_color, bg=BG_PANEL,
                            fg=TEXT_PRIMARY, hover=KEY_BG_HOVER).pack(side="right")

        self._flat_button(save_card, self.t("save_profile_btn"), self._save_current_as_profile,
                            bg=ACCENT_DIM, fg="#ffffff", hover=ACCENT,
                            font=("Segoe UI", 10, "bold")).pack(fill="x", padx=14, pady=(10, 14), ipady=6)

        self._set_mode(self.mode)

    # ---- küçük UI yardımcıları -----------------------------------------
    def _section_title(self, parent, text):
        tk.Label(parent, text=text, bg=BG_PANEL, fg=TEXT_SECONDARY,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=20, pady=(14, 4))

    def _card(self, parent):
        card = tk.Frame(parent, bg=BG_PANEL_ALT, highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill="x", padx=20)
        return card

    def _flat_button(self, parent, text, command, bg, fg, hover=None, font=("Segoe UI", 10)):
        btn = tk.Button(parent, text=text, command=command, bg=bg, fg=fg, activebackground=hover or bg,
                          activeforeground=fg, relief="flat", bd=0, font=font, cursor="hand2")
        if hover:
            btn.bind("<Enter>", lambda e: btn.configure(bg=hover))
            btn.bind("<Leave>", lambda e: btn.configure(bg=bg))
        return btn

    def _segment_button(self, parent, text, command):
        btn = tk.Button(parent, text=text, command=command, bg=BG_PANEL_ALT, fg=TEXT_SECONDARY,
                          activebackground=BG_PANEL_ALT, activeforeground=TEXT_PRIMARY,
                          relief="flat", bd=0, font=("Segoe UI", 10, "bold"), cursor="hand2")
        return btn

    def _set_mode(self, mode):
        self.mode = mode
        if mode == "hold":
            self.hold_btn.configure(bg=ACCENT, fg="#06210a")
            self.interval_btn.configure(bg=BG_PANEL_ALT, fg=TEXT_SECONDARY)
            self.interval_entry.configure(state="disabled")
        else:
            self.interval_btn.configure(bg=ACCENT, fg="#06210a")
            self.hold_btn.configure(bg=BG_PANEL_ALT, fg=TEXT_SECONDARY)
            self.interval_entry.configure(state="normal")

    # ------------------------------------------------------------------
    # Dil değişimi
    # ------------------------------------------------------------------
    def _on_language_change(self, event=None):
        selected_name = self.lang_combo.get()
        for code, name in LANGUAGES:
            if name == selected_name:
                self.lang = code
                break
        was_running = self.is_running
        self._build_ui()
        self._redraw_keyboard(clear_selection=False)
        self._apply_status_display()

    def _apply_status_display(self):
        if self.is_running:
            self.status_dot.configure(text=self.t("status_running"), fg=ACCENT)
        else:
            self.status_dot.configure(text=self.t("status_stopped"), fg=DANGER)

    # ------------------------------------------------------------------
    # Klavye çizimi
    # ------------------------------------------------------------------
    def _redraw_keyboard(self, clear_selection=False):
        if clear_selection:
            self.selected_keys = []
        self.canvas.delete("all")
        self.key_items = {}

        size = self.current_size.get()
        keys, total_w, total_h = build_layout(size)

        pw = int(total_w * UNIT) + 20
        ph = int(total_h * UNIT) + 20
        self.canvas.configure(width=pw, height=ph)

        for label, key_name, xu, yu, wu, hu in keys:
            x1 = 10 + xu * UNIT
            y1 = 10 + yu * UNIT
            x2 = 10 + (xu + wu) * UNIT - KEY_GAP
            y2 = 10 + (yu + hu) * UNIT - KEY_GAP
            selected = key_name in self.selected_keys
            fill = KEY_SELECTED if selected else KEY_BG
            rect_id = rounded_rect(self.canvas, x1, y1, x2, y2, radius=6, fill=fill, outline="")
            text_fill = KEY_TEXT_SELECTED if selected else KEY_TEXT
            font_size = 9 if len(label) <= 4 else 8
            text_id = self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=label,
                                                fill=text_fill, font=("Segoe UI", font_size, "bold"))

            self.key_items.setdefault(key_name, []).append((rect_id, text_id))

            for item_id in (rect_id, text_id):
                self.canvas.tag_bind(item_id, "<Button-1>", lambda e, k=key_name: self._toggle_key_selection(k))
                self.canvas.tag_bind(item_id, "<Enter>", lambda e, k=key_name: self._hover_key(k, True))
                self.canvas.tag_bind(item_id, "<Leave>", lambda e, k=key_name: self._hover_key(k, False))

        self._update_selection_label()

    def _hover_key(self, key_name, entering):
        if key_name in self.selected_keys:
            return
        color = KEY_BG_HOVER if entering else KEY_BG
        for rect_id, _ in self.key_items.get(key_name, []):
            self.canvas.itemconfig(rect_id, fill=color)

    def _toggle_key_selection(self, key_name):
        if key_name in self.selected_keys:
            self.selected_keys.remove(key_name)
            fill, tfill = KEY_BG, KEY_TEXT
        else:
            self.selected_keys.append(key_name)
            fill, tfill = KEY_SELECTED, KEY_TEXT_SELECTED
        for rect_id, text_id in self.key_items.get(key_name, []):
            self.canvas.itemconfig(rect_id, fill=fill)
            self.canvas.itemconfig(text_id, fill=tfill)
        self._update_selection_label()

    def _clear_selection(self):
        self.selected_keys = []
        self._redraw_keyboard(clear_selection=False)

    def _update_selection_label(self):
        if self.selected_keys:
            self.selection_label.configure(text=self.t("selected_prefix") + " " + ", ".join(self.selected_keys))
        else:
            self.selection_label.configure(text=self.t("no_key_selected"))

    def _set_selected_keys(self, keys):
        self.selected_keys = list(keys)
        self._redraw_keyboard(clear_selection=False)

    # ------------------------------------------------------------------
    # Kısayol tuşu atama
    # ------------------------------------------------------------------
    def _start_hotkey_listen(self):
        if self.listening_for_hotkey:
            return
        self.listening_for_hotkey = True
        self.hotkey_display.configure(text=self.t("listening_key"), fg="#f1c40f")

        def wait_for_key():
            event = keyboard.read_event(suppress=False)
            while event.event_type != "down":
                event = keyboard.read_event(suppress=False)
            new_hotkey = event.name
            self.root.after(0, lambda: self._finish_hotkey_listen(new_hotkey))

        threading.Thread(target=wait_for_key, daemon=True).start()

    def _finish_hotkey_listen(self, new_hotkey):
        self.hotkey_var.set(new_hotkey)
        self.hotkey_display.configure(fg=ACCENT)
        self.listening_for_hotkey = False
        self._register_hotkey(new_hotkey)

    def _register_hotkey(self, hotkey_name):
        try:
            if self.registered_hotkey_handle is not None:
                keyboard.remove_hotkey(self.registered_hotkey_handle)
        except Exception:
            pass
        try:
            self.registered_hotkey_handle = keyboard.add_hotkey(
                hotkey_name, lambda: self.root.after(0, self._toggle_run)
            )
        except Exception as e:
            messagebox.showerror(self.t("error_title"), self.t("error_hotkey", e=e))

    # ------------------------------------------------------------------
    # Başlat / Durdur
    # ------------------------------------------------------------------
    def _toggle_run(self):
        if self.is_running:
            self._stop()
        else:
            self._start()

    def _start(self):
        if not self.selected_keys:
            messagebox.showwarning(self.t("warn_title"), self.t("warn_select_key"))
            return
        try:
            interval = max(0.05, float(self.interval_var.get()))
        except (tk.TclError, ValueError):
            messagebox.showwarning(self.t("warn_title"), self.t("warn_valid_seconds"))
            return

        self.is_running = True
        self._apply_status_display()
        self.stop_event.clear()
        self.press_count = 0
        self.hold_start_time = time.time()

        keys = list(self.selected_keys)
        if self.mode == "hold":
            for k in keys:
                keyboard.press(k)
            self.worker_thread = None
        else:
            self.worker_thread = threading.Thread(
                target=self._interval_loop, args=(keys, interval), daemon=True
            )
            self.worker_thread.start()

        self._poll_live_status()

    def _interval_loop(self, keys, interval):
        while not self.stop_event.is_set():
            for k in keys:
                keyboard.press(k)
            time.sleep(0.05)
            for k in keys:
                keyboard.release(k)
            self.press_count += 1
            waited = 0.0
            step = 0.05
            while waited < interval and not self.stop_event.is_set():
                time.sleep(step)
                waited += step

    def _poll_live_status(self):
        if not self.is_running:
            self.live_label.configure(text="")
            return
        # durum noktasını hafifçe yanıp söndür
        self._pulse_on = not self._pulse_on
        self.status_dot.configure(fg=ACCENT if self._pulse_on else ACCENT_PULSE)
        # canlı sayaç / süre
        if self.mode == "hold":
            elapsed = int(time.time() - self.hold_start_time) if self.hold_start_time else 0
            self.live_label.configure(text=self.t("held_time_tpl", s=elapsed))
        else:
            self.live_label.configure(text=self.t("press_count_tpl", n=self.press_count))
        self.root.after(400, self._poll_live_status)

    def _stop(self):
        self.is_running = False
        self._apply_status_display()
        self.live_label.configure(text="")
        self.stop_event.set()
        if self.mode == "hold":
            for k in self.selected_keys:
                try:
                    keyboard.release(k)
                except Exception:
                    pass
        if self.worker_thread is not None:
            self.worker_thread.join(timeout=1.0)
            self.worker_thread = None

    # ------------------------------------------------------------------
    # Profil yönetimi
    # ------------------------------------------------------------------
    def load_profiles(self):
        if os.path.exists(PROFILE_FILE):
            try:
                with open(PROFILE_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def save_profiles_to_disk(self):
        with open(PROFILE_FILE, "w", encoding="utf-8") as f:
            json.dump(self.profiles, f, ensure_ascii=False, indent=2)

    def _refresh_profile_list(self):
        self.profile_listbox.delete(0, tk.END)
        for p in self.profiles:
            self.profile_listbox.insert(tk.END, "  " + p["name"])
            self.profile_listbox.itemconfig(tk.END, fg=p.get("color", ACCENT))

    def _pick_color(self):
        color = colorchooser.askcolor(color=self.selected_color, title=self.t("pick_color"))
        if color and color[1]:
            self.selected_color = color[1]
            self.color_preview.configure(bg=self.selected_color)

    def _save_current_as_profile(self):
        name = self.profile_name_entry.get().strip()
        if not name:
            messagebox.showwarning(self.t("warn_title"), self.t("warn_profile_name"))
            return
        if not self.selected_keys:
            messagebox.showwarning(self.t("warn_title"), self.t("warn_profile_keys"))
            return
        try:
            interval = float(self.interval_var.get())
        except (tk.TclError, ValueError):
            interval = 3.0

        profile = {
            "name": name,
            "color": self.selected_color,
            "keys": list(self.selected_keys),
            "mode": self.mode,
            "interval": interval,
            "size": self.current_size.get(),
        }
        self.profiles = [p for p in self.profiles if p["name"] != name]
        self.profiles.append(profile)
        self.save_profiles_to_disk()
        self._refresh_profile_list()
        messagebox.showinfo(self.t("saved_title"), self.t("saved_msg_tpl", name=name))

    def _get_selected_profile(self):
        sel = self.profile_listbox.curselection()
        if not sel:
            return None
        idx = sel[0]
        if 0 <= idx < len(self.profiles):
            return self.profiles[idx]
        return None

    def _load_selected_profile(self):
        profile = self._get_selected_profile()
        if not profile:
            messagebox.showwarning(self.t("warn_title"), self.t("warn_select_profile"))
            return
        self.current_size.set(profile.get("size", "%100 (Full)"))
        self._redraw_keyboard(clear_selection=True)
        self._set_selected_keys(profile["keys"])
        self._set_mode(profile.get("mode", "interval"))
        self.interval_var.set(profile.get("interval", 3.0))
        self.selected_color = profile.get("color", ACCENT)
        self.color_preview.configure(bg=self.selected_color)
        self.profile_name_entry.delete(0, tk.END)
        self.profile_name_entry.insert(0, profile["name"])

    def _delete_selected_profile(self):
        profile = self._get_selected_profile()
        if not profile:
            messagebox.showwarning(self.t("warn_title"), self.t("warn_select_profile"))
            return
        if messagebox.askyesno(self.t("confirm_title"), self.t("confirm_delete_tpl", name=profile["name"])):
            self.profiles = [p for p in self.profiles if p["name"] != profile["name"]]
            self.save_profiles_to_disk()
            self._refresh_profile_list()

    # ------------------------------------------------------------------
    def _on_close(self):
        self._stop()
        try:
            keyboard.unhook_all_hotkeys()
        except Exception:
            pass
        self.root.destroy()


class ScrollableFrame(tk.Frame):
    """Sağ panel içeriği sığmazsa dikey kaydırılabilir hale getirir."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        canvas = tk.Canvas(self, bg=kwargs.get("bg", BG_PANEL), highlightthickness=0)
        scrollbar = tk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.inner = tk.Frame(canvas, bg=kwargs.get("bg", BG_PANEL))

        self.inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.inner, anchor="nw", width=340)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)


if __name__ == "__main__":
    root = tk.Tk()
    app = KlavyeOtomatikBasici(root)
    root.mainloop()
