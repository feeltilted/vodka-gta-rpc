import asyncio
from collections import deque
import ctypes
from ctypes import wintypes
import datetime
import gc
import hashlib
import io
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import zlib
import time
import tkinter as tk
from tkinter import filedialog
import tkinter.font as tkfont
import urllib.parse
import urllib.request
import webbrowser
import winreg
import customtkinter as ctk
from PIL import Image, ImageDraw, ImageOps
from pypresence import Presence

try:
    from pypresence.types import ActivityType
    HAS_ACTIVITY_TYPE = True
except Exception:
    ActivityType = None
    HAS_ACTIVITY_TYPE = False

_SMTC_ERR = ""
try:
    from winrt.windows.media.control import (
        GlobalSystemMediaTransportControlsSessionManager as MediaManager,
    )
    from winrt.windows.storage.streams import DataReader, Buffer, InputStreamOptions
    HAS_SMTC = True
except Exception as _e:
    HAS_SMTC = False
    _SMTC_ERR = str(_e)

# ==============================================================================
# НАСТРОЙКИ РЕЛИЗА
# ==============================================================================
APP_VERSION = "3.1.6"
APP_BUILD_DATE = "23.12.2026"
EMBEDDED_CLIENT_ID = "1581312095171903622"
EMBEDDED_MUSIC_CLIENT_ID = "1581415534044389438"
GITHUB_PROFILE_URL = "https://github.com/feeltilted"
GITHUB_REPO = "feeltilted/vodka-gta-rpc"
APP_CHANGELOG = (
    ("v3.1.6", "23.12.2026", (
        "Векторный значок батареи в оверлее вместо текста «BAT» — с молнией при зарядке, автоскрытием на 100% от сети и предупреждением при ≤15% в игре",
        "Выбор размера оверлея (90% / 100% / 115%) в настройках и плавное появление меню трея",
        "Умная кнопка «Играть» (разворачивает уже запущенную игру или лаунчер) и подсветка некорректных ссылок в кнопках Discord RPC",
        "Автоперезапуск Intel PresentMon при сбое во время игры, отложенное уведомление об обновлении после выхода из игры и сброс счётчика «Сегодня» в полночь",
        "Обновлённая компоновка Настроек: убраны Авто-AFK, выбор формата скриншота (всегда PNG без потерь) и лишний переключатель таймера",
        "Снижена фоновая нагрузка на интерфейс в режиме оверлея и исправлено отображение чёрных обложек треков",
    )),
    ("v3.1.5", "16.12.2026", (
        "Обновлённое окно автообновления с размером файла, уведомлением о проверке SHA-256 и встроенным прогрессом загрузки",
        "Автоматическая адаптация интерфейса под масштаб экрана Windows (125%–200%) и фикс смещения оверлея на высоком DPI",
        "Колёсико в оверлее: на обложке трека — громкость музыки, в остальных местах — игра (или громкость Windows, если игра не запущена)",
        "Авто-пометка возможной причины вылета в журнале и истории сессий при закрытии игры на пике RAM / VRAM / GPU",
        "Плавное расширение оверлея под название трека без дёрганья на цифрах, фикс появления часов и плавный переход в оверлей и обратно",
        "Единая плавная анимация всех всплывающих окон, подтверждение при смене темы, убран лишний хоткей невидимки и оптимизирован код",
    )),
    ("v3.1.4", "15.12.2026", (
        "Раздельная громкость в оверлее: колёсико над показателями регулирует игру, над блоком трека — плеер или браузер",
        "Индикатор заряда батареи в оверлее при работе ноутбука от аккумулятора",
        "Убраны лишние дубли кнопок в шапке и вкладке «Игра», ссылка на Intel PresentMon перенесена в компактную кнопку",
        "Снижена нагрузка в фоне и улучшена стабильность интерфейса",
    )),
    ("v3.1.3", "15.12.2026", (
        "Проверка целостности SHA-256 при автоматическом обновлении программы",
        "Поддержка нескольких мониторов в ПКМ-меню оверлея и привязка к углам текущего монитора",
        "Фильтрация системных процессов Windows в автоопределении игры и наглядный пик температуры GPU в истории сессий",
        "Убран лишний ползунок интервала проверки в «Общих» (работает оптимальный автоинтервал)",
    )),
    ("v3.1.2", "14.12.2026", (
        "Обновлён интерфейс автообновления: отдельное окно со списком изменений, читаемая кнопка «Обновить до v...» с подсказкой и проценты без лишних символов",
        "Исправлен автоматический перезапуск программы после обновления и сохранение иконки окна при смене языка",
        "Добавлен переключатель проверки обновлений при запуске и автоочистка старых файлов обновлений",
    )),
    ("v3.1.1", "14.12.2026", (
        "Исправлена пропажа обложек треков из браузера в Discord (очистка названий, автоповтор и запасная иконка вместо «?»)",
    )),
    ("v3.1.0", "14.12.2026", (
        "Первый публичный релиз на GitHub с автоматической проверкой и установкой обновлений",
    )),
    ("v3.0.9", "14.12.2026", (
        "Исправлена плавная анимация сворачивания и разворачивания из трея — больше не пропадает после повторных циклов",
        "Кнопки быстрого исправления прямо в окне «Диагностика» (запуск Discord, загрузка PresentMon, запуск от админа)",
        "Живой статус проверки обновлений на кнопке «Обновления» и оптимизация модальных окон",
    )),
    ("v3.0.8", "14.12.2026", (
        "Выровнены отступы и компоновка вкладок «Игра» и «Настройки», скрыта лишняя кнопка скачивания PresentMon",
        "Плавное сворачивание в трей и разворачивание окна обратно",
        "Наглядное окно «Диагностика» с чеклистом всех систем и копированием отчёта в один клик",
        "Обновлён Мастер настройки: кнопка «Изменить» для лаунчера и убрана лишняя кнопка «Применить позже»",
    )),
    ("v3.0.7", "14.12.2026", (
        "Подвкладки Настроек («Общие» и «Оверлей и система») с плавной анимацией и точной компоновкой без обрезки",
        "Защита от дублей горячих клавиш и плавное подтверждение при сбросе настроек",
        "Защита от потери окна и оверлея при отключении второго монитора",
        "Мастер настройки теперь показывает уже выбранный лаунчер при повторном открытии",
    )),
    ("v3.0.6", "14.12.2026", (
        "Раздел «Настройки» разделён на две компактные подвкладки («Общие» и «Оверлей и система») без прокрутки и шлейфов",
        "Кнопка «Переподключить RPC» в шапке при потере связи с Discord",
        "Оптимизация обновления скрытых вкладок и ускорение отклика интерфейса",
    )),
    ("v3.0.5", "14.12.2026", (
        "Оверлей из трея и по горячей клавише открывается сразу, без мелькания главного окна",
        "Автовосстановление списка процессов игры и кнопка «По умолчанию» рядом с полем",
        "Подсказки для кнопок внизу настроек и диагностическая шапка при копировании лога",
    )),
    ("v3.0.4", "14.12.2026", (
        "Плавные диалоги подтверждения при смене языка, сбросе статистики и запуске без Discord",
        "Кнопка «Мастер настройки» в разделе Настроек",
    )),
    ("v3.0.3", "14.12.2026", (
        "Компактное меню трея без лишней нагрузки системы и обновлённое название VODKA GTA RPC",
        "Исправлен перевод индикатора статуса при смене языка",
        "Оптимизация работы программы и мелкие улучшения интерфейса",
    )),
    ("v3.0.0", "14.12.2026", (
        "Удобный установщик для Windows без прав администратора",
        "Автоматическое обновление программы прямо из интерфейса",
        "Полный перевод интерфейса на английский язык (Русский / English)",
        "Музыка в оверлее отображается всегда, даже без Discord Music RPC",
        "Улучшена стабильность определения музыки и счётчика FPS",
    )),
    ("v2.28.0", "13.12.2026", (
        "Опциональная плашка «1%» в конструкторе оверлея и стандартная прозрачность 75%",
        "Более компактная компоновка оверлея и аккуратные кнопки управления музыкой",
    )),
    ("v2.27.0", "13.12.2026", (
        "Главное окно остаётся открытым вместе с лаунчером до старта самой игры",
        "Плавное открытие окна «Что нового» и убраны лишние уведомления о скриншоте",
        "Улучшена надёжность сохранения настроек и статистики",
    )),
    ("v2.25.0 – v2.26.0", "13.12.2026", (
        "Вкладка «Инфо и логи» с разделом «О программе», ссылкой на GitHub и диагностикой",
        "Окно «Что нового» и проверка обновлений",
    )),
    ("v2.23.0 – v2.24.0", "13.12.2026", (
        "Ползунок прозрачности оверлея и режим «Центр сверху» (Dynamic Island)",
        "Быстрый доступ к папке скриншотов из меню трея",
    )),
    ("v2.20.0 – v2.22.0", "13.12.2026", (
        "Выбор формата скриншота (PNG / JPG), звук затвора и бегущая строка трека в оверлее",
        "Автопоиск лаунчера, автозапуск Windows и средний FPS сессии в истории",
    )),
    ("v2.16.0 – v2.19.0", "13.12.2026", (
        "Компактный оверлей поверх игры с конструктором показателей и громкостью колёсиком мыши",
        "Счётчик FPS и 1% Low (Intel PresentMon), авто-мут при Alt-Tab и скриншот игры по хоткею",
    )),
)

APP_CHANGELOG_EN = (
    ("v3.1.6", "23.12.2026", (
        "Vector battery icon in the overlay instead of 'BAT' text — with charging bolt, auto-hide at 100% on AC, and in-game ≤15% low-battery alert",
        "Overlay size selector (90% / 100% / 115%) in Settings and smooth fade-in animation for the tray menu",
        "Smart Play button (focuses an already running game or launcher) and red-border validation for Discord RPC button links",
        "Silent Intel PresentMon auto-restart on crash, deferred update notifications after exiting a game, and automatic midnight reset for Today's playtime",
        "Refreshed Settings layout: removed Auto-AFK, PNG/JPG selector (always lossless PNG), and the redundant profile timer toggle",
        "Lower UI overhead while in overlay mode and fixed rendering of pure-black album covers",
    )),
    ("v3.1.5", "16.12.2026", (
        "Redesigned auto-update dialog showing installer size, SHA-256 verification notice, and built-in download progress",
        "Automatic Windows DPI scaling adaptation (125%–200%) and fixed overlay drift at high DPI",
        "Overlay scroll: over cover art adjusts music volume; elsewhere adjusts game volume (or Windows master volume when no game is running)",
        "Automatic crash-hint note in event log and session history if the game closes under peak RAM / VRAM / GPU load",
        "Overlay smoothly expands for long track titles without digit jitter, fixed clock pop-in, and smooth overlay enter/exit transitions",
        "Unified smooth animations for all dialogs, theme-switch confirmation, removed stealth hotkey, and code optimizations",
    )),
    ("v3.1.4", "15.12.2026", (
        "Separate overlay volume control: scroll over stats for game volume, over the track block for music player / browser volume",
        "Automatic battery level indicator in the overlay when running a laptop on battery",
        "Removed duplicate buttons in the header and Game tab; moved Intel PresentMon link into a compact button",
        "Reduced background CPU usage and improved UI stability",
    )),
    ("v3.1.3", "15.12.2026", (
        "SHA-256 integrity verification for automatic OTA updates",
        "Multi-monitor support in the overlay right-click menu and per-monitor corner snapping",
        "Filtered out Windows system processes from game auto-detect and highlighted peak GPU temperature in session history",
        "Removed the redundant check-interval slider from General settings (smart default interval used automatically)",
    )),
    ("v3.1.2", "14.12.2026", (
        "Improved auto-update UI: release notes popup, readable 'Update to v...' button with tooltip, and clean download progress",
        "Fixed automatic app relaunch after silent updates and preserved the taskbar icon when switching language",
        "Added startup update-check toggle and automatic cleanup of old temporary installers",
    )),
    ("v3.1.1", "14.12.2026", (
        "Fixed missing browser track cover art in Discord (title cleanup, automatic retry, and clean fallback icon instead of '?')",
    )),
    ("v3.1.0", "14.12.2026", (
        "First public GitHub release with automatic update checking and one-click installer updates",
    )),
    ("v3.0.9", "14.12.2026", (
        "Fixed tray minimize/restore fade animation so it stays smooth across repeated cycles",
        "Quick action buttons inside Diagnostics modal (Launch Discord, Download PresentMon, Run as Admin)",
        "Live update-check status on the Updates button and modal helper optimization",
    )),
    ("v3.0.8", "14.12.2026", (
        "Balanced spacing in Game & Settings tabs and auto-hidden Download PresentMon button when installed",
        "Smooth fade animation when minimizing to and restoring from system tray",
        "Interactive Diagnostics modal with live system checklist and one-click report copy",
        "Polished Quick Setup: active Change launcher button and no redundant Later button when opened from Settings",
    )),
    ("v3.0.7", "14.12.2026", (
        "Smoothly animated Settings sub-tabs (General & Overlay/System) with clean zero-clipping layout",
        "Duplicate hotkey protection and smooth confirmation dialog for Reset Settings",
        "Multi-monitor off-screen protection for both main window and overlay",
        "Quick Setup now displays your already configured launcher when reopened",
    )),
    ("v3.0.6", "14.12.2026", (
        "Settings split into two compact sub-tabs (General & Overlay/System) with zero scrolling or ghosting",
        "Quick Reconnect RPC button in the header whenever Discord connection drops",
        "Optimized background UI updates for hidden tabs and smoother responsiveness",
    )),
    ("v3.0.5", "14.12.2026", (
        "Overlay opens directly from tray and hotkey without briefly flashing the main window",
        "Automatic recovery of default game processes and a Default button next to the field",
        "Tooltips for Settings footer buttons and diagnostic header when copying the log",
    )),
    ("v3.0.4", "14.12.2026", (
        "Smooth confirmation dialogs for language switch, stats reset, and launching without Discord",
        "Added Quick Setup button in Settings",
    )),
    ("v3.0.3", "14.12.2026", (
        "Streamlined system tray menu and unified VODKA GTA RPC branding",
        "Fixed status badge translation when switching languages",
        "Performance optimizations and minor UI polish",
    )),
    ("v3.0.0", "14.12.2026", (
        "Windows installer with no administrator rights required",
        "One-click automatic updates directly from the app",
        "Full English & Russian interface support",
        "Overlay always displays playing music even with Discord Music RPC off",
        "Improved music detection and FPS counter reliability",
    )),
    ("v2.28.0", "13.12.2026", (
        "Optional «1%» pill in Overlay Constructor and 75% default idle opacity",
        "Tighter overlay layout with compact media controls",
    )),
    ("v2.27.0", "13.12.2026", (
        "Main window stays open alongside the launcher until the game starts",
        "Smooth What's New dialog animation and cleaner screenshot handling",
        "More reliable settings and stats saving",
    )),
    ("v2.25.0 – v2.26.0", "13.12.2026", (
        "Info & Logs tab with About card, GitHub link, and one-click Diagnostics",
        "What's New changelog dialog and update checker",
    )),
    ("v2.23.0 – v2.24.0", "13.12.2026", (
        "Overlay idle opacity slider and Top Center (Dynamic Island) mode",
        "Quick Screenshots Folder shortcut in the tray menu",
    )),
    ("v2.20.0 – v2.22.0", "13.12.2026", (
        "Screenshot format selector (PNG / JPG), shutter sound, and track title marquee",
        "Launcher auto-detection, Windows autostart, and average session FPS in History",
    )),
    ("v2.16.0 – v2.19.0", "13.12.2026", (
        "Compact in-game overlay with customizable metrics and mouse-wheel volume control",
        "FPS & 1% Low counter (Intel PresentMon), Alt-Tab auto-mute, and screenshot hotkey",
    )),
)
# ==============================================================================

MAIN_W, MAIN_H = 980, 725
OVERLAY_COMPACT_W, OVERLAY_COMPACT_H = 356, 44
OVERLAY_MUSIC_W, OVERLAY_MUSIC_H = 472, 62
TRANSP_KEY = "#010101"

RUN_KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_REG_NAME = "VodkaGTA6RPC"
MUTEX_NAME = "Local\\VodkaGTA6RPC_SingleInstance_v2"
APP_USER_MODEL_ID = "VodkaTools.GTA6DiscordRPC.316"
APP_DISPLAY_NAME = "VODKA GTA RPC"
CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp")
FIXED_LARGE_TEXT = "Grand Theft Auto VI"
BROWSER_MAX_TRACK_SEC = 15 * 60
BROWSER_BLOCK_KEYWORDS = ("twitch", "kick.com", " - kick", "прямой эфир", "трансляция")
SMTC_BLOCK_APPS = ("telegram", "ayugram", "unigram", "kotatogram", "64gram")
GPU_OVERHEAT_TEMP = 85
CPU_OVERHEAT_TEMP = 90
RAM_HIGH_PCT = 90.0
VRAM_HIGH_PCT = 90.0
TEST_RPC_IDLE_TIMEOUT = 300  # 5 мин простоя -> авто-выключение Теста RPC

DISCORD_PROCS = {
    "discord.exe": "Discord",
    "discordptb.exe": "Discord PTB",
    "discordcanary.exe": "Discord Canary",
    "vesktop.exe": "Vesktop",
}

ICON_PRESETS = [
    {"key": "gta6_vi", "title": "Чистая VI", "bases": ["gta6_new", "gta6_vi"]},
    {"key": "gta6_cover", "title": "Обложка", "bases": ["gta6_cover", "gta6_1"]},
    {"key": "gta6_logo", "title": "Лого GTA VI", "bases": ["gta6_logo"]},
]

THEMES = {
    "vice_pink": {
        "label": "Vice Pink", "bg_main": "#0d0d16", "bg_card": "#151524", "bg_input": "#1d1d30",
        "bg_hover": "#282842", "border": "#26263d", "accent": "#e84393", "accent_hover": "#fd79a8",
        "accent_alt": "#00cec9", "accent_sec": "#6c5ce7", "accent_sec_hover": "#8275f0",
        "accent_text": "#ffffff", "selected_bg": "#281b36", "green": "#2ecc71", "yellow": "#feca57",
        "red": "#ff5e57", "text_main": "#f5f6fa", "text_muted": "#9aa0b8", "placeholder": "#676d85",
        "tray_idle": (232, 67, 147, 255),
    },
    "discord_dark": {
        "label": "Discord Dark", "bg_main": "#1a1b1e", "bg_card": "#24262b", "bg_input": "#2c2e34",
        "bg_hover": "#383b42", "border": "#32353c", "accent": "#5865f2", "accent_hover": "#7289da",
        "accent_alt": "#00aff4", "accent_sec": "#4752c4", "accent_sec_hover": "#5865f2",
        "accent_text": "#ffffff", "selected_bg": "#32364d", "green": "#23a55a", "yellow": "#f0b232",
        "red": "#f23f43", "text_main": "#f2f3f5", "text_muted": "#a8aeb8", "placeholder": "#767c87",
        "tray_idle": (88, 101, 242, 255),
    },
    "monochrome": {
        "label": "Monochrome", "bg_main": "#0a0a0c", "bg_card": "#121216", "bg_input": "#1b1b21",
        "bg_hover": "#26262e", "border": "#282832", "accent": "#e6e6eb", "accent_hover": "#ffffff",
        "accent_alt": "#b5b5c2", "accent_sec": "#3b3b47", "accent_sec_hover": "#505060",
        "accent_text": "#0d0d10", "selected_bg": "#23232c", "green": "#38d982", "yellow": "#feca57",
        "red": "#ff6b6b", "text_main": "#f5f5f7", "text_muted": "#9898a6", "placeholder": "#60606e",
        "tray_idle": (230, 230, 235, 255),
    },
}

def _ui_start_actions() -> dict[str, str]:
    return {"none": L("Ничего", "Nothing"), "overlay": L("Оверлей", "Overlay"), "tray": L("В трей", "To Tray")}

def _icon_title(p: dict) -> str:
    k = p.get("key", "")
    if k == "gta6_vi":
        return L("Чистая VI", "Clean VI")
    if k == "gta6_cover":
        return L("Обложка", "Cover Art")
    if k == "gta6_logo":
        return L("Лого GTA VI", "GTA VI Logo")
    return p.get("title", "")
AFK_MINUTES = ["5", "10", "15", "30"]

MOD_ALT, MOD_CONTROL, MOD_SHIFT, MOD_NOREPEAT = 0x0001, 0x0002, 0x0004, 0x4000
HK_IDS = {"overlay": 2, "screenshot": 3}
VK_SHIFT, VK_CONTROL, VK_MENU = 0x10, 0x11, 0x12
MODIFIER_VKS = {0x10, 0x11, 0x12, 0xA0, 0xA1, 0xA2, 0xA3, 0xA4, 0xA5, 0x5B, 0x5C, 0x14}
VK_NAMES = {
    **{c: chr(c) for c in range(0x41, 0x5B)},
    **{c: chr(c) for c in range(0x30, 0x3A)},
    **{0x70 + i: f"F{i + 1}" for i in range(12)},
    **{0x60 + i: f"Num{i}" for i in range(10)},
    0x20: "Space", 0x21: "PgUp", 0x22: "PgDn", 0x23: "End", 0x24: "Home",
    0x2D: "Insert", 0x2E: "Delete", 0xC0: "`", 0xBD: "-", 0xBB: "=", 0xDB: "[", 0xDD: "]",
}

DEFAULT_CONFIG = {
    "lang": "ru",
    "theme": "vice_pink",
    "details": "",
    "state": "",
    "icon_key": "gta6_vi",
    "button_enabled": False,
    "button_label": "",
    "button_url": "",
    "button2_enabled": False,
    "button2_label": "",
    "button2_url": "",
    "music_rpc_enabled": False,
    "music_client_id": "",
    "process_names": ["VODKA.exe", "GTA6.exe", "LarpCity.exe"],
    "game_exe_path": "",
    "auto_boost_priority": True,
    "saved_game_volume": None,
    "auto_mute_alttab": False,
    "fps_monitor_enabled": False,
    "ov_show_cpu": True,
    "ov_show_ram": True,
    "ov_show_gpu": True,
    "ov_show_fps": True,
    "ov_show_fps_1low": False,
    "ov_show_clock": True,
    "overlay_opacity": 75,
    "overlay_scale": 100,
    "auto_launch_on_start": False,
    "auto_check_updates": True,
    "on_game_start": "overlay",
    "return_from_overlay_on_exit": True,
    "overlay_x": None,
    "overlay_y": None,
    "win_x": None,
    "win_y": None,
    "overlay_hotkey_label": "Ctrl + Shift + O",
    "overlay_hotkey_mods": MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT,
    "overlay_hotkey_vk": 0x4F,
    "screenshot_hotkey_label": "Ctrl + Shift + S",
    "screenshot_hotkey_mods": MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT,
    "screenshot_hotkey_vk": 0x53,
    "minimize_to_tray": True,
    "start_minimized": False,
    "first_run_prompted": False,
    "ask_discord_on_play": True,
}

DEFAULT_STATS = {
    "total_seconds": 0,
    "today_date": "",
    "today_seconds": 0,
    "sessions": 0,
    "max_gpu_temp": None,
    "history": [],
}

UI_FONT = "Segoe UI"


def detect_ui_font() -> str:
    try:
        fams = set(tkfont.families())
        for cand in ("Segoe UI Variable Text", "Segoe UI Variable", "Segoe UI"):
            if cand in fams:
                return cand
    except Exception:
        pass
    return "Segoe UI"


def ui_font(size: int = 12, bold: bool = False) -> ctk.CTkFont:
    return ctk.CTkFont(family=UI_FONT, size=size, weight="bold" if bold else "normal")


# ==============================================================================
# УТИЛИТЫ, КОНФИГ, СТАТИСТИКА И ВЕКТОРНЫЕ ИКОНКИ
# ==============================================================================
_CURRENT_LANG = "ru"


def set_lang(lang: str) -> None:
    global _CURRENT_LANG
    _CURRENT_LANG = "en" if str(lang).lower().startswith("en") else "ru"


def get_lang() -> str:
    return _CURRENT_LANG


def L(ru: str, en: str) -> str:
    return en if _CURRENT_LANG == "en" else ru


def get_app_dir() -> str:
    return os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))


def get_data_dir() -> str:
    app_d = get_app_dir()
    if os.path.exists(os.path.join(app_d, "config.json")) or os.path.exists(os.path.join(app_d, "portable.flag")):
        return app_d
    appdata = os.environ.get("APPDATA", "")
    if appdata:
        d = os.path.join(appdata, "VODKA GTA RPC")
        try:
            os.makedirs(d, exist_ok=True)
            return d
        except Exception:
            pass
    return app_d


def get_screenshots_dir() -> str:
    try:
        buf = ctypes.create_unicode_buffer(260)
        if shell32.SHGetFolderPathW(0, 0x0027, 0, 0, buf) == 0 and buf.value:
            return os.path.join(buf.value, "VODKA GTA RPC")
    except Exception:
        pass
    return os.path.join(os.path.expanduser("~"), "Pictures", "VODKA GTA RPC")


def get_resource_path(filename: str) -> str | None:
    for base in (get_app_dir(), getattr(sys, "_MEIPASS", None)):
        if base:
            p = os.path.join(base, filename)
            if os.path.exists(p):
                return p
    return None


def _shrink_pil(img: Image.Image, max_side: int = 96) -> Image.Image:
    rgba = img.convert("RGBA")
    return ImageOps.contain(rgba, (max_side, max_side), Image.Resampling.LANCZOS) if max(rgba.size) > max_side else rgba


def find_local_preset_image(bases: list[str]) -> Image.Image | None:
    for base in bases:
        for ext in IMAGE_EXTS:
            path = get_resource_path(f"{base}{ext}")
            if path:
                try:
                    with Image.open(path) as raw:
                        return _shrink_pil(raw, 96)
                except Exception:
                    pass
    return None


def get_autostart_command() -> str:
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    return f'"{pyw if os.path.exists(pyw) else sys.executable}" "{os.path.abspath(__file__)}"'


CONFIG_PATH = os.path.join(get_data_dir(), "config.json")
STATS_PATH = os.path.join(get_data_dir(), "stats.json")


def load_json_merged(path: str, defaults: dict) -> dict:
    data = {}
    for cand in (path, f"{path}.bak"):
        if os.path.exists(cand):
            try:
                with open(cand, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    data = loaded
                    break
            except Exception:
                data = {}
    merged = {k: (list(v) if isinstance(v, list) else v) for k, v in defaults.items()}
    merged.update(data)
    return merged


def save_json(path: str, data: dict) -> None:
    tmp = f"{path}.tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        if path == STATS_PATH and os.path.exists(path):
            try:
                shutil.copy2(path, f"{path}.bak")
            except Exception:
                pass
        os.replace(tmp, path)
    except Exception:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass


def load_config() -> dict:
    cfg = load_json_merged(CONFIG_PATH, DEFAULT_CONFIG)
    if cfg.get("theme") not in THEMES:
        cfg["theme"] = "vice_pink"
    if cfg.get("on_game_start") not in ("none", "overlay", "tray"):
        cfg["on_game_start"] = "overlay"
    if not any(p["key"] == cfg.get("icon_key") for p in ICON_PRESETS):
        cfg["icon_key"] = "gta6_vi"
    procs = [str(p).strip() for p in (cfg.get("process_names") or []) if str(p).strip()]
    need_save = not os.path.exists(CONFIG_PATH)
    if not procs:
        cfg["process_names"] = list(DEFAULT_CONFIG["process_names"])
        need_save = True
    if need_save:
        save_json(CONFIG_PATH, cfg)
    return cfg


def load_stats() -> dict:
    st = load_json_merged(STATS_PATH, DEFAULT_STATS)
    today = datetime.date.today().isoformat()
    if not isinstance(st.get("history"), list):
        st["history"] = []
    if st.get("today_date") != today:
        st["today_date"] = today
        st["today_seconds"] = 0
    if not os.path.exists(STATS_PATH):
        save_json(STATS_PATH, st)
    return st


def get_client_id(cfg: dict, music: bool = False) -> str:
    emb = str(EMBEDDED_MUSIC_CLIENT_ID if music else EMBEDDED_CLIENT_ID).strip()
    if emb.isdigit():
        return emb
    fb = str(cfg.get("music_client_id" if music else "client_id", "")).strip()
    return fb if fb.isdigit() else ""


def format_duration(seconds: int, compact: bool = False) -> str:
    h, rem = divmod(max(0, int(seconds)), 3600)
    m, s = divmod(rem, 60)
    if compact:
        return L(f"{h} ч {m:02d} м", f"{h}h {m:02d}m") if h else L(f"{m} м {s:02d} с", f"{m}m {s:02d}s")
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def load_base_icon(size: int) -> Image.Image | None:
    for cand in ("icon.png", "icon.ico"):
        path = get_resource_path(cand)
        if path:
            try:
                with Image.open(path) as raw:
                    im = raw.convert("RGBA")
                    bbox = im.getbbox()
                    if bbox:
                        im = im.crop(bbox)
                    s = max(im.size)
                    pad = max(1, int(round(s * 0.02)))
                    canvas = Image.new("RGBA", (s + pad * 2, s + pad * 2), (0, 0, 0, 0))
                    canvas.paste(im, (pad + (s - im.width) // 2, pad + (s - im.height) // 2), im)
                    return canvas.resize((size, size), Image.Resampling.LANCZOS)
            except Exception:
                pass
    return None


_PREVIEW_IMG_CACHE: list[tuple[Image.Image, int, int, Image.Image]] = []


def prepare_preview_image(img: Image.Image, size: int = 54, radius: int = 9) -> Image.Image:
    for c_src, c_sz, c_rad, c_out in _PREVIEW_IMG_CACHE:
        if c_src is img and c_sz == size and c_rad == radius:
            return c_out
    contained = ImageOps.contain(img.convert("RGBA"), (size, size), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(contained, ((size - contained.width) // 2, (size - contained.height) // 2), contained)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size, size), radius=radius, fill=255)
    canvas.putalpha(Image.composite(canvas.getchannel("A"), Image.new("L", (size, size), 0), mask))
    # Защита от прозрачных дырок в чёрных обложках: ключ прозрачности оверлея #010101 (1,1,1) смещаем в (2,2,2)
    px = canvas.getdata()
    if any(r == 1 and g == 1 and b == 1 and a > 0 for r, g, b, a in px):
        canvas.putdata([(2, 2, 2, a) if (r == 1 and g == 1 and b == 1 and a > 0) else (r, g, b, a) for r, g, b, a in px])
    _PREVIEW_IMG_CACHE.append((img, size, radius, canvas))
    if len(_PREVIEW_IMG_CACHE) > 4:
        _PREVIEW_IMG_CACHE.pop(0)
    return canvas


def make_battery_icon(pct: int, color_hex: str, charging: bool = False, w: int = 20, h: int = 11, scale: float = 1.0) -> Image.Image:
    """Рисует чёткий векторный значок батареи в физическом разрешении под текущий DPI с уровнем заряда и молнией."""
    sc = max(1.0, float(scale))
    out_w, out_h = max(w, int(round(w * sc))), max(h, int(round(h * sc)))
    s = 4
    W, H = out_w * s, out_h * s
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    hc = color_hex.lstrip("#")
    rgb = (int(hc[0:2], 16), int(hc[2:4], 16), int(hc[4:6], 16), 255) if len(hc) == 6 else (181, 186, 193, 255)
    stroke = max(4, int(round(5 * sc)))
    pad_y = max(3, int(round(3 * sc)))
    tip_w = max(7, int(round(8 * sc)))
    bw = W - tip_w - max(2, int(round(2 * sc)))
    rad = max(6, int(round(7 * sc)))
    # Внешний корпус батареи и контакт справа
    d.rounded_rectangle((2, pad_y, bw, H - pad_y), radius=rad, outline=rgb, width=stroke)
    tip_hh = max(6, int(round(7 * sc)))
    d.rounded_rectangle((bw + max(2, int(round(2 * sc))), H // 2 - tip_hh, W - 2, H // 2 + tip_hh), radius=max(2, int(round(3 * sc))), fill=rgb)
    # Внутреннее заполнение пропорционально проценту
    p = max(0, min(100, int(pct)))
    gap = stroke + max(3, int(round(3 * sc)))
    inner_l, inner_t, inner_r, inner_b = 2 + gap, pad_y + gap, bw - gap, H - pad_y - gap
    fill_w = int(round((inner_r - inner_l) * (p / 100.0)))
    if fill_w >= max(3, int(round(3 * sc))):
        d.rounded_rectangle((inner_l, inner_t, inner_l + fill_w, inner_b), radius=max(2, int(round(3 * sc))), fill=rgb)
    if charging:
        cx, cy = (2 + bw) // 2, H // 2
        bolt_col = (255, 255, 255, 255)
        d.polygon([
            (cx + int(3 * sc), cy - int(11 * sc)), (cx - int(7 * sc), cy + int(1 * sc)), (cx - int(1 * sc), cy + int(1 * sc)),
            (cx - int(4 * sc), cy + int(11 * sc)), (cx + int(7 * sc), cy - int(1 * sc)), (cx + int(1 * sc), cy - int(1 * sc)),
        ], fill=bolt_col)
    return im.resize((out_w, out_h), Image.Resampling.LANCZOS)


def make_discord_gamepad_icon(size: int = 14) -> Image.Image:
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col, cut = (73, 185, 114, 255), (0, 0, 0, 0)
    d.rounded_rectangle((int(s * 0.14), int(s * 0.24), int(s * 0.86), int(s * 0.64)), radius=int(s * 0.18), fill=col)
    d.polygon([(int(s * 0.14), int(s * 0.44)), (int(s * 0.34), int(s * 0.44)), (int(s * 0.26), int(s * 0.82)), (int(s * 0.08), int(s * 0.78))], fill=col)
    d.polygon([(int(s * 0.66), int(s * 0.44)), (int(s * 0.86), int(s * 0.44)), (int(s * 0.92), int(s * 0.78)), (int(s * 0.74), int(s * 0.82))], fill=col)
    d.ellipse((int(s * 0.08), int(s * 0.68), int(s * 0.26), int(s * 0.86)), fill=col)
    d.ellipse((int(s * 0.74), int(s * 0.68), int(s * 0.92), int(s * 0.86)), fill=col)
    d.rectangle((int(s * 0.29), int(s * 0.35), int(s * 0.35), int(s * 0.53)), fill=cut)
    d.rectangle((int(s * 0.23), int(s * 0.41), int(s * 0.41), int(s * 0.47)), fill=cut)
    d.ellipse((int(s * 0.62), int(s * 0.35), int(s * 0.70), int(s * 0.43)), fill=cut)
    d.ellipse((int(s * 0.70), int(s * 0.44), int(s * 0.78), int(s * 0.52)), fill=cut)
    return im.resize((size, size), Image.Resampling.LANCZOS)


def make_spotify_ctrl_icon(kind: str, size: int = 22) -> Image.Image:
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind in ("play", "pause"):
        d.ellipse((2, 2, s - 3, s - 3), fill=(255, 255, 255, 255))
        dark = (17, 18, 20, 255)
        if kind == "play":
            d.polygon([(int(s * 0.39), int(s * 0.28)), (int(s * 0.39), int(s * 0.72)), (int(s * 0.72), int(s * 0.50))], fill=dark)
        else:
            d.rounded_rectangle((int(s * 0.34), int(s * 0.29), int(s * 0.45), int(s * 0.71)), radius=3, fill=dark)
            d.rounded_rectangle((int(s * 0.55), int(s * 0.29), int(s * 0.66), int(s * 0.71)), radius=3, fill=dark)
    else:
        col = (182, 186, 194, 255)
        if kind == "prev":
            d.rectangle((int(s * 0.20), int(s * 0.24), int(s * 0.30), int(s * 0.76)), fill=col)
            d.polygon([(int(s * 0.30), int(s * 0.50)), (int(s * 0.78), int(s * 0.24)), (int(s * 0.78), int(s * 0.76))], fill=col)
        else:
            d.polygon([(int(s * 0.22), int(s * 0.24)), (int(s * 0.22), int(s * 0.76)), (int(s * 0.70), int(s * 0.50))], fill=col)
            d.rectangle((int(s * 0.70), int(s * 0.24), int(s * 0.80), int(s * 0.76)), fill=col)
    return im.resize((size, size), Image.Resampling.LANCZOS)


_BROWSER_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"


def _http_get(url: str, timeout: int = 5, browser_ua: bool = False) -> bytes:
    hdrs = {"User-Agent": _BROWSER_UA, "Accept": "application/json, */*"} if browser_ua else {"User-Agent": f"VodkaGTA6RPC/{APP_VERSION}"}
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fetch_discord_assets_bundle(client_id: str) -> tuple[str | None, dict[str, Image.Image], Image.Image | None]:
    app_name, app_icon, images = None, None, {}
    if client_id.isdigit():
        try:
            info = json.loads(_http_get(f"https://discord.com/api/v10/oauth2/applications/{client_id}/rpc"))
            app_name = info.get("name") or None
            if info.get("icon"):
                with Image.open(io.BytesIO(_http_get(f"https://cdn.discordapp.com/app-icons/{client_id}/{info['icon']}.png?size=128"))) as im:
                    app_icon = _shrink_pil(im, 96)
        except Exception:
            pass
        try:
            assets = json.loads(_http_get(f"https://discord.com/api/v10/oauth2/applications/{client_id}/assets"))
            amap = {a.get("name"): a.get("id") for a in assets if a.get("name") and a.get("id")}
            for pr in ICON_PRESETS:
                if pr["key"] in amap:
                    try:
                        with Image.open(io.BytesIO(_http_get(f"https://cdn.discordapp.com/app-assets/{client_id}/{amap[pr['key']]}.png?size=128"))) as im:
                            images[pr["key"]] = _shrink_pil(im, 96)
                    except Exception:
                        pass
        except Exception:
            pass

    for pr in ICON_PRESETS:
        if pr["key"] not in images:
            loc = find_local_preset_image(pr["bases"])
            if loc is not None:
                images[pr["key"]] = loc
    return app_name, images, app_icon


def build_tray_icon_set(idle_rgba) -> dict[str, Image.Image]:
    size = 48
    base = load_base_icon(size)
    badges = {
        "idle": idle_rgba,
        "active": (46, 204, 113, 255),
        "paused": (254, 202, 87, 255),
        "hot": (242, 63, 67, 255),
    }
    out = {}
    for st, col in badges.items():
        if base is not None:
            im = base.copy()
            d = ImageDraw.Draw(im)
            d.ellipse((size - 17, size - 17, size - 1, size - 1), fill=(14, 14, 24, 255))
            d.ellipse((size - 15, size - 15, size - 3, size - 3), fill=col)
        else:
            im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((3, 3, size - 3, size - 3), radius=12, fill=col)
            d.ellipse((15, 15, size - 15, size - 15), fill=(255, 255, 255, 255))
        out[st] = im
    return out


def check_github_update() -> tuple[str, str, str, str, str, int] | None:
    repo = GITHUB_REPO.strip().strip("/")
    if not repo or "/" not in repo:
        return None
    ver = lambda s: tuple(int("".join(c for c in p if c.isdigit()) or 0) for p in s.lstrip("vV").split("."))
    try:
        data = json.loads(_http_get(f"https://api.github.com/repos/{repo}/releases/latest"))
        tag, url = str(data.get("tag_name", "")).strip(), str(data.get("html_url", "")).strip()
        body = str(data.get("body", "") or "").strip()
        dl_url, sha256, size_bytes = "", "", 0
        for asset in data.get("assets", []):
            name = str(asset.get("name", "")).lower()
            if name.endswith(".exe") and "setup" in name:
                dl_url = str(asset.get("browser_download_url", "")).strip()
                size_bytes = int(asset.get("size") or 0)
                dig = str(asset.get("digest", "") or "").strip().lower()
                if dig.startswith("sha256:") and len(dig) == 71:
                    sha256 = dig[7:]
                break
        if not sha256 and body:
            m = re.search(r"sha[-_]?256\s*[:=]\s*`?([0-9a-fA-F]{64})`?", body, re.IGNORECASE)
            if m:
                sha256 = m.group(1).lower()
        if tag and url and ver(tag) > ver(APP_VERSION):
            return tag, url, dl_url, body, sha256, size_bytes
    except Exception:
        try:
            req = urllib.request.Request(f"https://github.com/{repo}/releases/latest", headers={"User-Agent": f"VodkaGTA6RPC/{APP_VERSION}"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                final_url = resp.geturl()
            tag = final_url.rstrip("/").split("/")[-1]
            if tag and ver(tag) > ver(APP_VERSION):
                return tag, final_url, "", "", "", 0
        except Exception:
            pass
    return None


def launch_discord_client() -> str | None:
    """Находит и запускает установленный клиент Discord (Discord / PTB / Canary / Vesktop)."""
    local = os.environ.get("LOCALAPPDATA", "")
    candidates = [
        ("Discord", os.path.join(local, "Discord", "Update.exe"), ["--processStart", "Discord.exe"]),
        ("Discord PTB", os.path.join(local, "DiscordPTB", "Update.exe"), ["--processStart", "DiscordPTB.exe"]),
        ("Discord Canary", os.path.join(local, "DiscordCanary", "Update.exe"), ["--processStart", "DiscordCanary.exe"]),
        ("Vesktop", os.path.join(local, "Programs", "Vesktop", "Vesktop.exe"), []),
    ]
    for name, exe, args in candidates:
        if os.path.exists(exe):
            try:
                subprocess.Popen([exe, *args], cwd=os.path.dirname(exe), creationflags=CREATE_NO_WINDOW)
                return name
            except Exception:
                pass
    return None


def focus_pids_window(pids: set[int]) -> bool:
    """Выводит видимое окно первого подходящего PID на передний план."""
    if not pids:
        return False
    found = []

    @ENUMWINDOWSPROC
    def _cb(hwnd, _lp):
        if user32.IsWindowVisible(hwnd) and user32.GetWindowTextLengthW(hwnd) > 0:
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid.value in pids:
                found.append(hwnd)
                return False
        return True

    try:
        user32.EnumWindows(_cb, 0)
    except Exception:
        pass
    if found:
        h = found[0]
        user32.ShowWindow(h, SW_RESTORE)
        user32.SetForegroundWindow(h)
        return True
    return False


def is_discord_running() -> bool:
    try:
        return any(name.lower() in DISCORD_PROCS for _, name in iter_win32_processes())
    except Exception:
        return False


class _MONITORINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("rcMonitor", wintypes.RECT),
        ("rcWork", wintypes.RECT),
        ("dwFlags", wintypes.DWORD),
    ]


_MONITORS_CACHE: tuple[float, list[tuple[int, int, int, int]]] = (0.0, [])


def set_toolwindow_style(win) -> None:
    """Скрывает вспомогательное окно (меню трея, тултип) с панели задач Windows и из Alt+Tab."""
    try:
        win.update_idletasks()
        hw = win.winfo_id()
        parent = user32.GetParent(hw)
        for h in (hw, parent):
            if not h:
                continue
            ex = user32.GetWindowLongW(h, -20)
            new_ex = (ex | 0x00000080) & ~0x00040000  # +WS_EX_TOOLWINDOW, -WS_EX_APPWINDOW
            if new_ex != ex:
                user32.SetWindowLongW(h, -20, new_ex)
                user32.SetWindowPos(h, 0, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0004 | 0x0010 | 0x0020)
    except Exception:
        pass


def get_all_monitors(force: bool = False) -> list[tuple[int, int, int, int]]:
    """Возвращает рабочие области (left, top, right, bottom) всех подключённых мониторов (кэш 5с)."""
    global _MONITORS_CACHE
    now = time.monotonic()
    if not force and _MONITORS_CACHE[1] and (now - _MONITORS_CACHE[0]) < 5.0:
        return list(_MONITORS_CACHE[1])
    mons: list[tuple[int, int, int, int]] = []
    try:
        cb_t = ctypes.WINFUNCTYPE(ctypes.c_int, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)

        def _cb(hmon, _hdc, _lprect, _data):
            mi = _MONITORINFO()
            mi.cbSize = ctypes.sizeof(_MONITORINFO)
            if user32.GetMonitorInfoW(hmon, ctypes.byref(mi)):
                r = mi.rcWork
                mons.append((r.left, r.top, r.right, r.bottom))
            return 1

        user32.EnumDisplayMonitors(0, 0, cb_t(_cb), 0)
        mons.sort(key=lambda r: (r[0], r[1]))
    except Exception:
        pass
    if mons:
        _MONITORS_CACHE = (now, list(mons))
    return mons


_FS_IGNORE_CLASSES = frozenset({
    "Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd",
    "NotifyIconOverflowWindow", "Windows.UI.Core.CoreWindow",
})


def is_fullscreen_app_active(exclude_hwnd: int = 0) -> bool:
    """Возвращает True только при реальном полноэкранном приложении/видео (через SHQueryUserNotificationState + проверку окна)."""
    try:
        # Официальный API Windows: 2=QUNS_BUSY (YouTube/Twitch/F11/плеер), 3=QUNS_RUNNING_D3D_FULL_SCREEN, 4=QUNS_PRESENTATION_MODE
        # На рабочем столе, в обычных и развёрнутых окнах Windows всегда возвращает 5 (QUNS_ACCEPTS_NOTIFICATIONS).
        quns = ctypes.c_int(0)
        if ctypes.windll.shell32.SHQueryUserNotificationState(ctypes.byref(quns)) != 0:
            return False
        if quns.value not in (2, 3, 4):
            return False
        fg = user32.GetForegroundWindow()
        if not fg or fg == exclude_hwnd:
            return False
        if not user32.IsWindowVisible(fg) or user32.IsIconic(fg):
            return False
        if user32.GetWindowLongW(fg, -20) & 0x00000080:  # WS_EX_TOOLWINDOW
            return False
        cls_buf = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(fg, cls_buf, 64)
        if cls_buf.value in _FS_IGNORE_CLASSES:
            return False
        r = wintypes.RECT()
        if not user32.GetWindowRect(fg, ctypes.byref(r)):
            return False
        cx, cy = (r.left + r.right) // 2, (r.top + r.bottom) // 2
        for ml, mt, mr, mb in get_all_monitors():
            if ml <= cx < mr and mt <= cy < mb:
                return (
                    (mr - ml) >= 400
                    and (mb - mt) >= 300
                    and r.left <= ml + 2
                    and r.top <= mt + 2
                    and r.right >= mr - 2
                    and r.bottom >= mb - 2
                )
    except Exception:
        pass
    return False


def is_rect_on_any_monitor(x: int, y: int, w: int, h: int) -> bool:
    """Проверяет, попадает ли видимая часть окна на любой подключённый монитор."""
    try:
        pad_x = min(40, max(10, w // 4))
        rc = wintypes.RECT(x + pad_x, y + 12, x + max(pad_x + 20, w - pad_x), y + min(h, 80))
        return bool(user32.MonitorFromRect(ctypes.byref(rc), 0))
    except Exception:
        return True


def open_discord_window() -> bool:
    """Выводит окно уже запущенного Discord на передний план (в т.ч. из трея)."""
    dpids = {pid for pid, name in iter_win32_processes() if name.lower() in DISCORD_PROCS}
    if focus_pids_window(dpids):
        return True
    if launch_discord_client():
        return True
    try:
        os.startfile("discord://")
        return True
    except Exception:
        return False


def open_media_player(app_id: str, kind: str = "") -> bool:
    """Выводит окно активного музыкального плеера (Spotify, Я.Музыка, браузер и т.д.) на передний план."""
    low = (app_id or "").lower()
    hints: list[str] = []
    if low.endswith(".exe"):
        hints.append(os.path.basename(low))
    for kw, exe in (
        ("spotify", "spotify.exe"), ("yandexmusic", "yandexmusic.exe"), ("yandex.music", "yandexmusic.exe"),
        ("chrome", "chrome.exe"), ("msedge", "msedge.exe"), ("edge", "msedge.exe"),
        ("opera", "opera.exe"), ("firefox", "firefox.exe"), ("brave", "brave.exe"),
        ("vivaldi", "vivaldi.exe"), ("yandex", "browser.exe"), ("aimp", "aimp.exe"),
        ("foobar", "foobar2000.exe"), ("vlc", "vlc.exe"), ("musicbee", "musicbee.exe"),
    ):
        if kw in low and exe not in hints:
            hints.append(exe)
    if kind == "spotify" and "spotify.exe" not in hints:
        hints.insert(0, "spotify.exe")
    if not hints:
        return False
    want = set(hints)
    pids = {pid for pid, name in iter_win32_processes() if name.lower() in want}
    return focus_pids_window(pids)


# ==============================================================================
# WIN32 API: CPU, RAM, ПРОЦЕССЫ, ТРЕЙ С ТОСТАМИ, ITASKBARLIST + DWM CLOAK + WNDPROC
# ==============================================================================
TH32CS_SNAPPROCESS = 0x00000002
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value
SW_RESTORE = 9

PROCESS_TERMINATE = 0x0001
PROCESS_SET_INFORMATION = 0x0200
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
SYNCHRONIZE = 0x00100000
ABOVE_NORMAL_PRIORITY_CLASS = 0x00008000

GCLP_HBRBACKGROUND = -10
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
DWMWA_CLOAK = 13
HWND_BOTTOM = 1
SWP_NOSIZE, SWP_NOMOVE, SWP_NOZORDER, SWP_NOACTIVATE, SWP_FRAMECHANGED = 0x0001, 0x0002, 0x0004, 0x0010, 0x0020

WM_DESTROY, WM_HOTKEY, WM_USER = 0x0002, 0x0312, 0x0400
WM_TRAYICON = WM_USER + 20
WM_TRAY_SET_STATE = WM_USER + 21
WM_TRAY_HOTKEY_SET = WM_USER + 22
WM_TRAY_REBUILD_ICONS = WM_USER + 23
WM_TRAY_BALLOON = WM_USER + 24

WM_LBUTTONUP, WM_LBUTTONDBLCLK, WM_RBUTTONUP = 0x0202, 0x0203, 0x0205
NIF_MESSAGE, NIF_ICON, NIF_TIP, NIF_INFO = 1, 2, 4, 0x10
NIIF_INFO, NIIF_WARNING, NIIF_ERROR, NIIF_NOSOUND = 1, 2, 3, 0x10
NIM_ADD, NIM_MODIFY, NIM_DELETE = 0, 1, 2
IMAGE_ICON, LR_LOADFROMFILE, WM_SETICON, ICON_SMALL, ICON_BIG = 1, 0x10, 0x80, 0, 1

WNDPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t)
ENUMWINDOWSPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, ctypes.c_ssize_t)


class GUID(ctypes.Structure):
    _fields_ = [("Data1", wintypes.DWORD), ("Data2", wintypes.WORD), ("Data3", wintypes.WORD), ("Data4", ctypes.c_ubyte * 8)]


class FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]


class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD),
        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
    ]


class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
        ("th32DefaultHeapID", ctypes.c_void_p), ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
        ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", ctypes.c_long), ("dwFlags", wintypes.DWORD),
        ("szExeFile", wintypes.WCHAR * 260),
    ]


class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.UINT), ("style", wintypes.UINT), ("lpfnWndProc", WNDPROC),
                ("cbClsExtra", ctypes.c_int), ("cbWndExtra", ctypes.c_int), ("hInstance", wintypes.HINSTANCE),
                ("hIcon", wintypes.HICON), ("hCursor", wintypes.HANDLE), ("hbrBackground", wintypes.HANDLE),
                ("lpszMenuName", wintypes.LPCWSTR), ("lpszClassName", wintypes.LPCWSTR), ("hIconSm", wintypes.HICON)]


class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("hWnd", wintypes.HWND), ("uID", wintypes.UINT),
                ("uFlags", wintypes.UINT), ("uCallbackMessage", wintypes.UINT), ("hIcon", wintypes.HICON),
                ("szTip", wintypes.WCHAR * 128), ("dwState", wintypes.DWORD), ("dwStateMask", wintypes.DWORD),
                ("szInfo", wintypes.WCHAR * 256), ("uVersion", wintypes.UINT), ("szInfoTitle", wintypes.WCHAR * 64),
                ("dwInfoFlags", wintypes.DWORD), ("guidItem", ctypes.c_byte * 16), ("hBalloonIcon", wintypes.HICON)]


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]


user32 = ctypes.windll.user32
shell32 = ctypes.windll.shell32
kernel32 = ctypes.windll.kernel32
gdi32 = ctypes.windll.gdi32
dwmapi = ctypes.windll.dwmapi
psapi = ctypes.windll.psapi
ole32 = ctypes.windll.ole32

user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t]
user32.DefWindowProcW.restype = ctypes.c_ssize_t
user32.RegisterClassExW.argtypes = [ctypes.POINTER(WNDCLASSEXW)]
user32.CreateWindowExW.argtypes = [wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
                                   ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                   wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, wintypes.LPVOID]
user32.CreateWindowExW.restype = wintypes.HWND
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t]
user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t]
user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.IsIconic.argtypes = [wintypes.HWND]
user32.EnableWindow.argtypes = [wintypes.HWND, wintypes.BOOL]
user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT]
user32.LoadImageW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR, wintypes.UINT, ctypes.c_int, ctypes.c_int, wintypes.UINT]
user32.LoadImageW.restype = wintypes.HANDLE
user32.GetParent.restype = wintypes.HWND
user32.GetForegroundWindow.restype = wintypes.HWND
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
user32.EnumWindows.argtypes = [ENUMWINDOWSPROC, ctypes.c_ssize_t]
user32.GetLastInputInfo.argtypes = [ctypes.POINTER(LASTINPUTINFO)]
_set_class_long = getattr(user32, "SetClassLongPtrW", user32.SetClassLongW)
_set_class_long.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_void_p]
_set_class_long.restype = ctypes.c_void_p

ole32.CoInitializeEx.argtypes = [ctypes.c_void_p, wintypes.DWORD]
ole32.CoInitializeEx.restype = ctypes.c_long
ole32.CoCreateInstance.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
ole32.CoCreateInstance.restype = ctypes.c_long

gdi32.CreateSolidBrush.argtypes = [wintypes.DWORD]
gdi32.CreateSolidBrush.restype = ctypes.c_void_p
gdi32.DeleteObject.argtypes = [ctypes.c_void_p]

kernel32.GetTickCount.restype = wintypes.DWORD
kernel32.GetCurrentProcess.restype = ctypes.c_void_p
kernel32.GetModuleHandleW.restype = wintypes.HINSTANCE
kernel32.GetSystemTimes.argtypes = [ctypes.POINTER(FILETIME), ctypes.POINTER(FILETIME), ctypes.POINTER(FILETIME)]
kernel32.GlobalMemoryStatusEx.argtypes = [ctypes.POINTER(MEMORYSTATUSEX)]
kernel32.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
kernel32.CreateToolhelp32Snapshot.restype = ctypes.c_void_p
kernel32.Process32FirstW.argtypes = [ctypes.c_void_p, ctypes.POINTER(PROCESSENTRY32W)]
kernel32.Process32FirstW.restype = wintypes.BOOL
kernel32.Process32NextW.argtypes = [ctypes.c_void_p, ctypes.POINTER(PROCESSENTRY32W)]
kernel32.Process32NextW.restype = wintypes.BOOL
kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.OpenProcess.restype = ctypes.c_void_p
kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
kernel32.SetPriorityClass.argtypes = [ctypes.c_void_p, wintypes.DWORD]
kernel32.TerminateProcess.argtypes = [ctypes.c_void_p, wintypes.UINT]
kernel32.WaitForSingleObject.argtypes = [ctypes.c_void_p, wintypes.DWORD]
kernel32.GetProcessTimes.argtypes = [ctypes.c_void_p, ctypes.POINTER(FILETIME), ctypes.POINTER(FILETIME), ctypes.POINTER(FILETIME), ctypes.POINTER(FILETIME)]
kernel32.QueryFullProcessImageNameW.argtypes = [ctypes.c_void_p, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
psapi.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(PROCESS_MEMORY_COUNTERS), wintypes.DWORD]
psapi.EmptyWorkingSet.argtypes = [ctypes.c_void_p]

_CPU_COUNT = os.cpu_count() or 1
_BG_BRUSH_HANDLE = None


class TaskbarTabController:
    """Убирает и возвращает кнопку окна в панели задач через 64-bit COM ITaskbarList БЕЗ SW_HIDE."""

    def __init__(self):
        self._ptr = ctypes.c_void_p()
        self._add_fn = self._del_fn = None
        try:
            ole32.CoInitializeEx(None, 2)  # COINIT_APARTMENTTHREADED
            clsid = GUID(0x56FDF344, 0xFD6D, 0x11D0, (ctypes.c_ubyte * 8)(0x95, 0x8A, 0x00, 0x60, 0x97, 0xC9, 0xA0, 0x90))
            iid = GUID(0x56FDF342, 0xFD6D, 0x11D0, (ctypes.c_ubyte * 8)(0x95, 0x8A, 0x00, 0x60, 0x97, 0xC9, 0xA0, 0x90))
            for ctx in (1, 0x17):  # CLSCTX_INPROC_SERVER, CLSCTX_ALL
                hr = ole32.CoCreateInstance(ctypes.byref(clsid), None, ctx, ctypes.byref(iid), ctypes.byref(self._ptr))
                if hr >= 0 and self._ptr.value:
                    break
            if self._ptr.value:
                vtable = ctypes.cast(self._ptr, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
                hr_init = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p)(vtable[3])
                if hr_init(self._ptr) >= 0:
                    self._add_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.HWND)(vtable[4])
                    self._del_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.HWND)(vtable[5])
        except Exception:
            self._add_fn = self._del_fn = None

    def set_visible(self, hwnd: int, visible: bool) -> bool:
        fn = self._add_fn if visible else self._del_fn
        if fn and self._ptr.value:
            try:
                return fn(self._ptr, hwnd) >= 0
            except Exception:
                pass
        return False


def trim_working_set():
    try:
        gc.collect()
        psapi.EmptyWorkingSet(kernel32.GetCurrentProcess())
    except Exception:
        pass


def _ft_to_int(ft: FILETIME) -> int:
    return (ft.dwHighDateTime << 32) | ft.dwLowDateTime


class Win32CpuMeter:
    def __init__(self):
        self._prev = self._read()

    def _read(self) -> tuple[int, int, int]:
        idle, kern, usr = FILETIME(), FILETIME(), FILETIME()
        kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kern), ctypes.byref(usr))
        return _ft_to_int(idle), _ft_to_int(kern), _ft_to_int(usr)

    def percent(self) -> float:
        cur = self._read()
        di, dk, du = cur[0] - self._prev[0], cur[1] - self._prev[1], cur[2] - self._prev[2]
        self._prev = cur
        total = dk + du
        return max(0.0, min(100.0, (total - di) * 100.0 / total)) if total > 0 else 0.0


class Win32ProcMeter:
    def __init__(self):
        self._pid: int | None = None
        self._prev_time: float = 0.0
        self._prev_cpu: int = 0

    def sample(self, pid: int) -> tuple[float, float]:
        h = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not h:
            return 0.0, 0.0
        try:
            pmc = PROCESS_MEMORY_COUNTERS()
            pmc.cb = ctypes.sizeof(pmc)
            ram_mb = (pmc.WorkingSetSize / 1048576.0) if psapi.GetProcessMemoryInfo(h, ctypes.byref(pmc), pmc.cb) else 0.0
            ct, et, kt, ut = FILETIME(), FILETIME(), FILETIME(), FILETIME()
            cpu_pct = 0.0
            if kernel32.GetProcessTimes(h, ctypes.byref(ct), ctypes.byref(et), ctypes.byref(kt), ctypes.byref(ut)):
                now = time.monotonic()
                proc_100ns = _ft_to_int(kt) + _ft_to_int(ut)
                if self._pid == pid and self._prev_time > 0:
                    dt = now - self._prev_time
                    if dt > 0.05:
                        cpu_pct = max(0.0, min(100.0, ((proc_100ns - self._prev_cpu) / 1e7 / (dt * _CPU_COUNT)) * 100.0))
                self._pid, self._prev_time, self._prev_cpu = pid, now, proc_100ns
            return ram_mb, cpu_pct
        finally:
            kernel32.CloseHandle(h)

    def reset(self):
        self._pid = None
        self._prev_time = 0.0


def win32_set_above_normal(pid: int) -> bool:
    h = kernel32.OpenProcess(PROCESS_SET_INFORMATION, False, pid)
    if not h:
        return False
    try:
        return bool(kernel32.SetPriorityClass(h, ABOVE_NORMAL_PRIORITY_CLASS))
    finally:
        kernel32.CloseHandle(h)


def win32_terminate_process(pid: int, wait_ms: int = 3000) -> bool:
    h = kernel32.OpenProcess(PROCESS_TERMINATE | SYNCHRONIZE, False, pid)
    if not h:
        return False
    try:
        ok = bool(kernel32.TerminateProcess(h, 1))
        if ok:
            kernel32.WaitForSingleObject(h, wait_ms)
        return ok
    finally:
        kernel32.CloseHandle(h)


def get_win32_ram() -> tuple[float, float, float]:
    ms = MEMORYSTATUSEX()
    ms.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    if kernel32.GlobalMemoryStatusEx(ctypes.byref(ms)):
        tot = ms.ullTotalPhys / (1024 ** 3)
        used = (ms.ullTotalPhys - ms.ullAvailPhys) / (1024 ** 3)
        return used, tot, float(ms.dwMemoryLoad)
    return 0.0, 0.0, 0.0


def iter_win32_processes():
    snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    if not snap or snap == INVALID_HANDLE_VALUE:
        return
    try:
        pe = PROCESSENTRY32W()
        pe.dwSize = ctypes.sizeof(PROCESSENTRY32W)
        if kernel32.Process32FirstW(snap, ctypes.byref(pe)):
            while True:
                yield int(pe.th32ProcessID), pe.szExeFile
                if not kernel32.Process32NextW(snap, ctypes.byref(pe)):
                    break
    finally:
        kernel32.CloseHandle(snap)


def scan_processes(process_names: list[str], known_pid: int | None, launcher_pid: int | None = None, launcher_exe: str = ""):
    targets = {n.strip().lower() for n in process_names if n and n.strip()}
    g_found, g_name, g_pid, fallback_game = False, "", None, None
    d_pids, d_label, launcher_alive = set(), "", False
    l_exe = (launcher_exe or "").lower()

    for pid, pname in iter_win32_processes():
        low = pname.lower()
        if low in targets:
            if known_pid is not None and pid == known_pid:
                g_found, g_name, g_pid = True, pname, pid
            elif fallback_game is None:
                fallback_game = (pname, pid)
        if low in DISCORD_PROCS:
            d_pids.add(pid)
            if not d_label:
                d_label = DISCORD_PROCS[low]
        if (launcher_pid and pid == launcher_pid) or (l_exe and low == l_exe):
            launcher_alive = True

    if not g_found and fallback_game is not None:
        g_found, g_name, g_pid = True, fallback_game[0], fallback_game[1]
    return g_found, g_name, g_pid, frozenset(d_pids), d_label, launcher_alive


def get_idle_seconds() -> float:
    lii = LASTINPUTINFO()
    lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
    if user32.GetLastInputInfo(ctypes.byref(lii)):
        return ((kernel32.GetTickCount() - lii.dwTime) & 0xFFFFFFFF) / 1000.0
    return 0.0


def register_app_user_model_id(app_id: str, display_name: str, icon_path: str = ""):
    try:
        import winreg
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"Software\Classes\AppUserModelId\{app_id}") as k:
            winreg.SetValueEx(k, "DisplayName", 0, winreg.REG_SZ, display_name)
            if icon_path and os.path.exists(icon_path):
                winreg.SetValueEx(k, "IconUri", 0, winreg.REG_SZ, icon_path)
    except Exception:
        pass


def set_dwm_cloak(hwnd: int, cloak: bool):
    try:
        val = ctypes.c_int(1 if cloak else 0)
        dwmapi.DwmSetWindowAttribute(hwnd, DWMWA_CLOAK, ctypes.byref(val), ctypes.sizeof(val))
    except Exception:
        pass

def set_dwm_transitions_disabled(hwnd: int, disabled: bool = True):
    """Отключает системную DWM-анимацию переходов Windows 11, чтобы она не конфликтовала с нашим fade-in."""
    if not hwnd:
        return
    try:
        val = ctypes.c_int(1 if disabled else 0)
        dwmapi.DwmSetWindowAttribute(ctypes.c_void_p(hwnd), 3, ctypes.byref(val), ctypes.sizeof(val))
    except Exception:
        pass


def reveal_toplevel_cloaked(win):
    """Скрытно дорендеривает всплывающее окно под DWM cloak при alpha=0, затем снимает cloak перед плавным fade-in."""
    hwnd = 0
    try:
        win.attributes("-alpha", 0.0)
        win.update_idletasks()
        hwnd = user32.GetParent(win.winfo_id()) or win.winfo_id()
        set_dwm_transitions_disabled(hwnd, True)
        set_dwm_cloak(hwnd, True)
    except Exception:
        hwnd = 0
    win.deiconify()
    try:
        win.update()
    except Exception:
        pass
    if hwnd:
        try:
            set_dwm_cloak(hwnd, False)
        except Exception:
            pass



LWA_ALPHA = 0x00000002


def set_window_alpha(hwnd: int, alpha: float):
    """Задаёт прозрачность окна напрямую через Win32 SetLayeredWindowAttributes (минуя кэш Tkinter)."""
    try:
        _get_wl = getattr(user32, "GetWindowLongPtrW", user32.GetWindowLongW)
        _set_wl = getattr(user32, "SetWindowLongPtrW", user32.SetWindowLongW)
        ex = _get_wl(hwnd, GWL_EXSTYLE)
        if not (ex & WS_EX_LAYERED):
            _set_wl(hwnd, GWL_EXSTYLE, ex | WS_EX_LAYERED)
        a_byte = max(0, min(255, int(round(alpha * 255))))
        user32.SetLayeredWindowAttributes(hwnd, 0, a_byte, LWA_ALPHA)
    except Exception:
        pass


def strip_layered_style(hwnd: int):
    """Снимает WS_EX_LAYERED с главного окна, чтобы Windows DWM использовала нативную плавную анимацию без мигания."""
    try:
        _get_wl = getattr(user32, "GetWindowLongPtrW", user32.GetWindowLongW)
        _set_wl = getattr(user32, "SetWindowLongPtrW", user32.SetWindowLongW)
        ex = _get_wl(hwnd, GWL_EXSTYLE)
        if ex & WS_EX_LAYERED:
            _set_wl(hwnd, GWL_EXSTYLE, ex & ~WS_EX_LAYERED)
            user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED)
    except Exception:
        pass


def is_admin() -> bool:
    try:
        return bool(shell32.IsUserAnAdmin())
    except Exception:
        return False


def restart_as_admin() -> bool:
    try:
        if getattr(sys, "frozen", False):
            exe, params = sys.executable, " ".join(f'"{a}"' for a in sys.argv[1:])
        else:
            exe, params = sys.executable, " ".join(f'"{a}"' for a in sys.argv)
        res = shell32.ShellExecuteW(None, "runas", exe, params, None, 1)
        return int(res) > 32
    except Exception:
        return False


def get_foreground_pid() -> int:
    try:
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return 0
        pid = wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        return int(pid.value)
    except Exception:
        return 0


def find_presentmon_exe() -> str:
    dirs = [get_data_dir(), get_app_dir(), os.path.dirname(os.path.abspath(__file__))]
    if getattr(sys, "frozen", False):
        dirs.insert(0, os.path.dirname(sys.executable))
    seen = set()
    for d in dirs:
        if not d or d in seen or not os.path.isdir(d):
            continue
        seen.add(d)
        direct = os.path.join(d, "PresentMon.exe")
        if os.path.isfile(direct):
            return direct
        try:
            for fn in sorted(os.listdir(d), reverse=True):
                low = fn.lower()
                if low.startswith("presentmon") and low.endswith(".exe"):
                    return os.path.join(d, fn)
        except Exception:
            pass
    return ""


def auto_find_launcher_exe() -> str:
    """Быстро (за <15 мс) ищет VodkaLauncher.exe в популярных папках без полного сканирования диска."""
    target = "vodkalauncher.exe"
    home = os.path.expanduser("~")
    roots = [
        os.path.join(home, "Desktop"),
        os.path.join(home, "Downloads"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "VodkaLauncher"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "VODKA"),
        "C:\\Games", "D:\\Games", "E:\\Games",
        "C:\\VODKA", "D:\\VODKA", "E:\\VODKA",
        "C:\\Program Files", "C:\\Program Files (x86)",
        "D:\\", "E:\\",
    ]
    seen: set[str] = set()
    for base in roots:
        if not base or base in seen or not os.path.isdir(base):
            continue
        seen.add(base)
        direct = os.path.join(base, "VodkaLauncher.exe")
        if os.path.isfile(direct):
            return direct
        try:
            with os.scandir(base) as it:
                for entry in it:
                    if entry.is_file() and entry.name.lower() == target:
                        return entry.path
                    if entry.is_dir(follow_symlinks=False):
                        sub = os.path.join(entry.path, "VodkaLauncher.exe")
                        if os.path.isfile(sub):
                            return sub
        except Exception:
            pass
    return ""


def download_presentmon_exe(dest_dir: str) -> tuple[bool, str]:
    import re
    ua = f"VodkaGTA6RPC/{APP_VERSION}"
    candidate_urls: list[str] = []

    # 1. Официальный GitHub API (берём последние релизы на случай, если в крайнем патче нет .exe)
    try:
        req = urllib.request.Request(
            "https://api.github.com/repos/GameTechDev/PresentMon/releases?per_page=8",
            headers={"User-Agent": ua, "Accept": "application/vnd.github+json"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            releases = json.loads(resp.read().decode("utf-8", errors="ignore"))
        if isinstance(releases, list):
            for rel in releases:
                for asset in rel.get("assets", []):
                    name = str(asset.get("name", "")).lower()
                    if name.startswith("presentmon") and name.endswith(".exe") and "arm" not in name and "x86" not in name:
                        u = asset.get("browser_download_url", "")
                        if u and u not in candidate_urls:
                            candidate_urls.append(u)
                if candidate_urls:
                    break
    except Exception:
        pass

    # 2. Обход лимита GitHub API (60 req/h): парсим тег напрямую через web-редирект GitHub
    if not candidate_urls:
        try:
            req = urllib.request.Request("https://github.com/GameTechDev/PresentMon/releases/latest", headers={"User-Agent": ua})
            with urllib.request.urlopen(req, timeout=10) as resp:
                final_url = resp.geturl()
            tag = final_url.rstrip("/").split("/")[-1]
            if tag and tag.lower().startswith("v"):
                ea_req = urllib.request.Request(
                    f"https://github.com/GameTechDev/PresentMon/releases/expanded_assets/{tag}",
                    headers={"User-Agent": ua},
                )
                with urllib.request.urlopen(ea_req, timeout=10) as r2:
                    html = r2.read().decode("utf-8", errors="ignore")
                for m in re.findall(r'href="(/GameTechDev/PresentMon/releases/download/[^"]+\.exe)"', html, re.IGNORECASE):
                    low = m.lower()
                    if "presentmon" in low and "arm" not in low and "x86" not in low:
                        u = "https://github.com" + m
                        if u not in candidate_urls:
                            candidate_urls.append(u)
        except Exception:
            pass

    # 3. Проверенные прямые ссылки официальных релизов Intel на GitHub
    for fallback_u in (
        "https://github.com/GameTechDev/PresentMon/releases/download/v2.6.0/PresentMon-2.6.0-x64.exe",
        "https://github.com/GameTechDev/PresentMon/releases/download/v2.4.1/PresentMon-2.4.1-x64.exe",
    ):
        if fallback_u not in candidate_urls:
            candidate_urls.append(fallback_u)

    os.makedirs(dest_dir, exist_ok=True)
    tmp = os.path.join(dest_dir, "PresentMon.exe.tmp")
    dst = os.path.join(dest_dir, "PresentMon.exe")
    last_err = L("Не удалось скачать PresentMon", 'Failed to download PresentMon')
    for dl_url in candidate_urls:
        try:
            req2 = urllib.request.Request(dl_url, headers={"User-Agent": ua})
            with urllib.request.urlopen(req2, timeout=35) as r, open(tmp, "wb") as out:
                shutil.copyfileobj(r, out)
            if os.path.getsize(tmp) > 100_000:
                os.replace(tmp, dst)
                return True, dst
        except Exception as e:
            last_err = str(e)
            try:
                if os.path.exists(tmp):
                    os.remove(tmp)
            except Exception:
                pass
    return False, last_err


def _get_game_window_bbox(pid: int | None) -> tuple[int, int, int, int] | None:
    if not pid:
        return None
    found_hwnd = 0

    def _cb(hwnd, _lp):
        nonlocal found_hwnd
        if not user32.IsWindowVisible(hwnd) or user32.IsIconic(hwnd):
            return True
        p = wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
        if p.value == pid:
            r = wintypes.RECT()
            if user32.GetWindowRect(hwnd, ctypes.byref(r)) and (r.right - r.left) >= 200 and (r.bottom - r.top) >= 150:
                found_hwnd = hwnd
                return False
        return True

    try:
        user32.EnumWindows(ENUMWINDOWSPROC(_cb), 0)
        if not found_hwnd:
            return None
        r = wintypes.RECT()
        if dwmapi.DwmGetWindowAttribute(found_hwnd, 9, ctypes.byref(r), ctypes.sizeof(r)) != 0:
            user32.GetWindowRect(found_hwnd, ctypes.byref(r))
        if (r.right - r.left) >= 200 and (r.bottom - r.top) >= 150:
            return (int(r.left), int(r.top), int(r.right), int(r.bottom))
    except Exception:
        pass
    return None


def copy_pil_image_to_clipboard(img: Image.Image) -> bool:
    """Копирует PIL Image в системный буфер обмена Windows (CF_DIB) без сторонних библиотек."""
    CF_DIB, GMEM_MOVEABLE = 8, 0x0002
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="BMP")
    dib = buf.getvalue()[14:]
    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = ctypes.c_void_p
    kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
    kernel32.GlobalFree.argtypes = [ctypes.c_void_p]
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.SetClipboardData.argtypes = [wintypes.UINT, ctypes.c_void_p]
    user32.SetClipboardData.restype = ctypes.c_void_p
    hmem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(dib))
    if not hmem:
        return False
    ptr = kernel32.GlobalLock(hmem)
    if not ptr:
        kernel32.GlobalFree(hmem)
        return False
    ctypes.memmove(ptr, dib, len(dib))
    kernel32.GlobalUnlock(hmem)
    opened = False
    try:
        for _ in range(5):
            if user32.OpenClipboard(0):
                opened = True
                break
            time.sleep(0.02)
        if not opened:
            kernel32.GlobalFree(hmem)
            return False
        user32.EmptyClipboard()
        if not user32.SetClipboardData(CF_DIB, hmem):
            kernel32.GlobalFree(hmem)
            return False
        return True
    finally:
        if opened:
            user32.CloseClipboard()


def take_game_screenshot(pid: int | None, save_dir: str, fmt: str = "png") -> tuple[bool, str]:
    try:
        from PIL import ImageGrab
        bbox = _get_game_window_bbox(pid)
        img = ImageGrab.grab(bbox=bbox, all_screens=True) if bbox else ImageGrab.grab()
        os.makedirs(save_dir, exist_ok=True)
        use_jpg = str(fmt).lower() in ("jpg", "jpeg")
        ext = "jpg" if use_jpg else "png"
        fn = f"VODKA_{datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.{ext}"
        out_path = os.path.join(save_dir, fn)
        if use_jpg:
            img.convert("RGB").save(out_path, format="JPEG", quality=92, optimize=True)
        else:
            img.save(out_path, format="PNG")
        copied = copy_pil_image_to_clipboard(img)
        return True, out_path + ("|clip" if copied else "")
    except Exception as e:
        return False, str(e)


def play_screenshot_sound():
    """Тихий системный щелчок затвора при скриншоте (встроенный winsound, без сторонних файлов)."""
    try:
        import winsound
        winsound.Beep(1420, 32)
        winsound.Beep(1920, 24)
    except Exception:
        try:
            import winsound
            winsound.MessageBeep(0)
        except Exception:
            pass


def apply_dwm_style(window, bg_hex: str = "#0d0d16"):
    global _BG_BRUSH_HANDLE
    try:
        hwnd = user32.GetParent(window.winfo_id()) or window.winfo_id()
        val = ctypes.c_int(1)
        if dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(val), ctypes.sizeof(val)) != 0:
            dwmapi.DwmSetWindowAttribute(hwnd, 19, ctypes.byref(val), ctypes.sizeof(val))
        s = bg_hex.lstrip("#")
        colorref = int(s[0:2], 16) | (int(s[2:4], 16) << 8) | (int(s[4:6], 16) << 16)
        brush = gdi32.CreateSolidBrush(colorref)
        if brush:
            _set_class_long(hwnd, GCLP_HBRBACKGROUND, brush)
            if _BG_BRUSH_HANDLE:
                gdi32.DeleteObject(_BG_BRUSH_HANDLE)
            _BG_BRUSH_HANDLE = brush
    except Exception:
        pass


def get_foreground_process_info() -> tuple[int, str, str] | None:
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return None
    pid = wintypes.DWORD(0)
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if not pid.value:
        return None
    h = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
    if not h:
        return None
    try:
        buf = ctypes.create_unicode_buffer(1024)
        sz = wintypes.DWORD(1024)
        if kernel32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(sz)):
            return int(pid.value), os.path.basename(buf.value), buf.value
    finally:
        kernel32.CloseHandle(h)
    return None


def pil_to_hicon(img: Image.Image, size: int = 32) -> int:
    tmp = os.path.join(tempfile.gettempdir(), f"vodka_tray_{os.getpid()}_{time.time_ns()}.ico")
    try:
        img.convert("RGBA").resize((size, size), Image.Resampling.LANCZOS).save(tmp, format="ICO", sizes=[(size, size)])
        return user32.LoadImageW(None, tmp, IMAGE_ICON, size, size, LR_LOADFROMFILE) or 0
    except Exception:
        return 0
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


class NativeTrayIcon:
    def __init__(self, icon_set, tooltip, hotkeys: dict[int, tuple[int, int]], on_left, on_right, on_hotkey):
        self._icon_images, self._hicons, self._state, self._tip = icon_set, {}, "idle", tooltip
        self._hks = dict(hotkeys)
        self._on_left, self._on_right, self._on_hk = on_left, on_right, on_hotkey
        self._hwnd = None
        self._lock = threading.Lock()
        self._p_state = self._p_tip = self._p_icons = self._p_balloon = None
        self._p_hks: dict[int, tuple[int, int]] = {}
        self._tb_msg = user32.RegisterWindowMessageW("TaskbarCreated")
        self._wndproc = WNDPROC(self._proc)
        self._thread = threading.Thread(target=self._loop, daemon=True)

    def start(self):
        self._thread.start()

    def set_state(self, state: str, tip: str):
        with self._lock:
            self._p_state, self._p_tip = state, tip
        if self._hwnd:
            user32.PostMessageW(self._hwnd, WM_TRAY_SET_STATE, 0, 0)

    def update_icon_set(self, icon_set):
        with self._lock:
            self._p_icons = icon_set
        if self._hwnd:
            user32.PostMessageW(self._hwnd, WM_TRAY_REBUILD_ICONS, 0, 0)

    def set_hotkey(self, hk_id: int, mods: int, vk: int):
        with self._lock:
            self._p_hks[hk_id] = (mods, vk)
        if self._hwnd:
            user32.PostMessageW(self._hwnd, WM_TRAY_HOTKEY_SET, 0, 0)

    def show_balloon(self, title: str, text: str, flags: int = NIIF_INFO):
        with self._lock:
            self._p_balloon = (title[:63], text[:255], flags)
        if self._hwnd:
            user32.PostMessageW(self._hwnd, WM_TRAY_BALLOON, 0, 0)

    def stop(self):
        if self._hwnd:
            user32.PostMessageW(self._hwnd, WM_DESTROY, 0, 0)

    def _build_cache(self, icon_set):
        old = list(self._hicons.values())
        self._hicons = {st: pil_to_hicon(im, 32) for st, im in icon_set.items()}
        for h in old:
            if h:
                user32.DestroyIcon(h)

    def _nid(self, extra_flags: int = 0) -> NOTIFYICONDATAW:
        n = NOTIFYICONDATAW(cbSize=ctypes.sizeof(NOTIFYICONDATAW), hWnd=self._hwnd, uID=1,
                            uFlags=NIF_MESSAGE | NIF_ICON | NIF_TIP | extra_flags, uCallbackMessage=WM_TRAYICON,
                            hIcon=self._hicons.get(self._state) or self._hicons.get("idle") or 0)
        n.szTip = self._tip[:127]
        return n

    def _apply_hk(self, hk_id: int, mods: int, vk: int):
        if self._hwnd:
            user32.UnregisterHotKey(self._hwnd, hk_id)
            self._hks[hk_id] = (mods, vk)
            if vk:
                user32.RegisterHotKey(self._hwnd, hk_id, mods, vk)

    def _loop(self):
        hinst = kernel32.GetModuleHandleW(None)
        cls = f"VodkaRPCTray_{os.getpid()}"
        wc = WNDCLASSEXW(cbSize=ctypes.sizeof(WNDCLASSEXW), lpfnWndProc=self._wndproc, hInstance=hinst, lpszClassName=cls)
        user32.RegisterClassExW(ctypes.byref(wc))
        self._hwnd = user32.CreateWindowExW(0, cls, "VodkaTray", 0, 0, 0, 0, 0, None, None, hinst, None)
        self._build_cache(self._icon_images)
        self._icon_images = {}
        nid = self._nid()
        shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(nid))
        for hid, (m, v) in list(self._hks.items()):
            self._apply_hk(hid, m, v)
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
        if self._hwnd:
            for hid in list(self._hks):
                user32.UnregisterHotKey(self._hwnd, hid)
            n = NOTIFYICONDATAW(cbSize=ctypes.sizeof(NOTIFYICONDATAW), hWnd=self._hwnd, uID=1)
            shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(n))
            user32.DestroyWindow(self._hwnd)
            self._hwnd = None
        for h in self._hicons.values():
            if h:
                user32.DestroyIcon(h)

    def _proc(self, hwnd, msg, wp, lp):
        if msg == WM_TRAYICON:
            if lp == WM_RBUTTONUP:
                pt = wintypes.POINT()
                user32.GetCursorPos(ctypes.byref(pt))
                self._on_right(pt.x, pt.y)
            elif lp in (WM_LBUTTONUP, WM_LBUTTONDBLCLK):
                self._on_left()
            return 0
        if msg == WM_HOTKEY:
            self._on_hk(int(wp))
            return 0
        if msg == WM_TRAY_SET_STATE:
            with self._lock:
                if self._p_state:
                    self._state = self._p_state
                if self._p_tip:
                    self._tip = self._p_tip
                self._p_state = self._p_tip = None
            n = self._nid()
            shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(n))
            return 0
        if msg == WM_TRAY_REBUILD_ICONS:
            with self._lock:
                ic, self._p_icons = self._p_icons, None
            if ic:
                self._build_cache(ic)
                n = self._nid()
                shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(n))
            return 0
        if msg == WM_TRAY_HOTKEY_SET:
            with self._lock:
                hks, self._p_hks = dict(self._p_hks), {}
            for hid, (m, v) in hks.items():
                self._apply_hk(hid, m, v)
            return 0
        if msg == WM_TRAY_BALLOON:
            with self._lock:
                bl, self._p_balloon = self._p_balloon, None
            if bl:
                n = self._nid(NIF_INFO)
                n.szInfoTitle, n.szInfo, n.dwInfoFlags = bl
                shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(n))
            return 0
        if msg == self._tb_msg:
            n = self._nid()
            shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(n))
            return 0
        if msg == WM_DESTROY:
            user32.PostQuitMessage(0)
            return 0
        return user32.DefWindowProcW(hwnd, msg, wp, lp)


# ==============================================================================
# СИСТЕМНЫЙ ПЛЕЕР (SMTC) + ПОИСК ОБЛОЖЕК
# ==============================================================================
def _classify_media_source(app_id: str) -> tuple[str, str, str]:
    low = (app_id or "").lower()
    if "spotify" in low:
        return "spotify", L("Слушает Spotify", 'Listening to Spotify'), "#1db954"
    if "yandex" in low:
        return "yandex", L("Слушает Я.Музыку", 'Listening to Yandex Music'), "#ffcc00"
    if "soundcloud" in low:
        return "soundcloud", L("Слушает SoundCloud", 'Listening to SoundCloud'), "#ff5500"
    if any(b in low for b in ("chrome", "firefox", "msedge", "opera", "brave", "vivaldi", "browser")):
        return "browser", L("Слушает в браузере", 'Listening in browser'), "#00aff4"
    if "applemusic" in low or "itunes" in low:
        return "other", L("Слушает Apple Music", 'Listening to Apple Music'), "#fa243c"
    if "vk" in low:
        return "other", L("Слушает VK Музыку", 'Listening to VK Music'), "#0077ff"
    return "other", L("Слушает музыку", 'Listening to music'), "#b5bac1"


class CoverArtResolver:
    def __init__(self):
        self._cache: dict[tuple[str, str], str] = {}
        self._fail_ts: dict[tuple[str, str], float] = {}

    @staticmethod
    def _clean_text(s: str) -> str:
        s = re.sub(
            r"\s*[\(\[\{][^)\]\}]*(?:official|video|audio|lyric|clip|hd|hq|remaster|prod\.?|feat\.?|ft\.?)[^)\]\}]*[\)\]\}]",
            "",
            s,
            flags=re.IGNORECASE,
        )
        s = re.sub(r"\s*-\s*topic\s*$", "", s, flags=re.IGNORECASE)
        return " ".join(s.split()).strip()

    @staticmethod
    def _search_itunes(query: str) -> str:
        q = urllib.parse.quote(query)
        try:
            data = json.loads(_http_get(f"https://itunes.apple.com/search?term={q}&entity=song&limit=3", timeout=6, browser_ua=True))
            for item in data.get("results", []):
                art = item.get("artworkUrl100", "")
                if art:
                    return art.replace("100x100bb", "512x512bb")
        except Exception:
            pass
        return ""

    @staticmethod
    def _search_deezer(query: str) -> str:
        q = urllib.parse.quote(query)
        try:
            data = json.loads(_http_get(f"https://api.deezer.com/search?q={q}&limit=3", timeout=6, browser_ua=True))
            for item in data.get("data", []):
                alb = item.get("album") or {}
                u = alb.get("cover_big") or alb.get("cover_medium") or ""
                if u:
                    return u
        except Exception:
            pass
        return ""

    def get_url(self, artist: str, title: str) -> str:
        key = (artist.strip().lower(), title.strip().lower())
        if not key[1]:
            return ""
        if key in self._cache:
            return self._cache[key]
        now = time.monotonic()
        if now - self._fail_ts.get(key, 0.0) < 20.0:
            return ""

        raw_q = f"{artist} {title}".strip()
        clean_q = f"{self._clean_text(artist)} {self._clean_text(title)}".strip()

        url = self._search_itunes(raw_q)
        if not url:
            url = self._search_deezer(raw_q)
        if not url and clean_q and clean_q.lower() != raw_q.lower():
            url = self._search_itunes(clean_q) or self._search_deezer(clean_q)

        if url:
            if len(self._cache) > 64:
                self._cache.clear()
            self._cache[key] = url
            self._fail_ts.pop(key, None)
        else:
            if len(self._fail_ts) > 64:
                self._fail_ts.clear()
            self._fail_ts[key] = now
        return url


class SystemMediaMonitor:
    def __init__(self):
        self.available = HAS_SMTC
        self._mgr = None
        self._last_sig = None
        self._cached_thumb: Image.Image | None = None

    async def _get_mgr(self):
        if self._mgr is None:
            self._mgr = await MediaManager.request_async()
        return self._mgr

    async def poll(self, need_timeline: bool = True) -> dict:
        empty = {
            "active": False, "playing": False, "kind": "", "source": "", "color": "#b5bac1",
            "title": "", "artist": "", "pos_sec": 0.0, "dur_sec": 0.0, "fetched_at": time.time(), "thumb": None,
        }
        if not self.available:
            return empty
        try:
            mgr = await self._get_mgr()
            session = mgr.get_current_session()
            if session is not None and any(b in str(session.source_app_user_model_id or "").lower() for b in SMTC_BLOCK_APPS):
                session = None
                try:
                    fallback = None
                    for s in mgr.get_sessions():
                        aid = str(s.source_app_user_model_id or "").lower()
                        if any(b in aid for b in SMTC_BLOCK_APPS):
                            continue
                        pi = s.get_playback_info()
                        st = int(pi.playback_status) if pi else 0
                        if st == 4:
                            session = s
                            break
                        if st == 5 and fallback is None:
                            fallback = s
                    if session is None:
                        session = fallback
                except Exception:
                    session = None
            if session is None:
                self._last_sig = self._cached_thumb = None
                return empty

            pinfo = session.get_playback_info()
            status = int(pinfo.playback_status) if pinfo else 0
            if status not in (4, 5):
                self._last_sig = self._cached_thumb = None
                return empty

            props = await session.try_get_media_properties_async()
            title = (props.title or "").strip() if props else ""
            artist = (props.artist or "").strip() if props else ""
            if not title:
                return empty

            app_id = str(session.source_app_user_model_id or "")
            if any(b in app_id.lower() for b in SMTC_BLOCK_APPS):
                self._last_sig = self._cached_thumb = None
                return empty
            kind, source_lbl, color = _classify_media_source(app_id)

            pos_sec, dur_sec = 0.0, 0.0
            if need_timeline or kind == "browser":
                tl = session.get_timeline_properties()
                if tl is not None:
                    try:
                        pos_sec = max(0.0, float(tl.position.total_seconds()))
                        dur_sec = max(0.0, float(tl.end_time.total_seconds()))
                        if need_timeline and status == 4 and dur_sec > 0 and tl.last_updated_time is not None:
                            lut = tl.last_updated_time
                            if lut.tzinfo is None:
                                lut = lut.replace(tzinfo=datetime.timezone.utc)
                            extra = (datetime.datetime.now(datetime.timezone.utc) - lut).total_seconds()
                            if 0 < extra <= max(dur_sec + 5.0, 1800.0):
                                pos_sec = min(dur_sec, pos_sec + extra)
                    except Exception:
                        pass

            if kind == "browser":
                joined = f"{title} {artist}".lower()
                if (dur_sec > BROWSER_MAX_TRACK_SEC) or any(kw in joined for kw in BROWSER_BLOCK_KEYWORDS):
                    return empty

            sig = (title, artist, app_id)
            if sig != self._last_sig:
                self._last_sig = sig
                self._cached_thumb = await self._read_thumb(props)

            return {
                "active": True, "playing": (status == 4), "kind": kind, "source": source_lbl,
                "app_id": app_id, "color": color, "title": title, "artist": artist, "pos_sec": pos_sec,
                "dur_sec": dur_sec, "fetched_at": time.time(), "thumb": self._cached_thumb,
            }
        except Exception:
            self._mgr = None
            return empty

    async def _read_thumb(self, props) -> Image.Image | None:
        if not props or not props.thumbnail:
            return None
        try:
            stream = await props.thumbnail.open_read_async()
            sz = int(stream.size)
            if sz <= 0 or sz > 6 * 1024 * 1024:
                return None
            buf = Buffer(sz)
            await stream.read_async(buf, sz, InputStreamOptions.READ_AHEAD)
            raw = bytearray(sz)
            DataReader.from_buffer(buf).read_bytes(raw)
            hkey = (sz, zlib.crc32(raw))
            if hkey == getattr(self, "_cached_thumb_hash", None) and self._cached_thumb is not None:
                return self._cached_thumb
            with Image.open(io.BytesIO(raw)) as im:
                out = _shrink_pil(im, 64)
            self._cached_thumb_hash = hkey
            return out
        except Exception:
            return None

    async def send_command(self, cmd: str):
        if not self.available:
            return
        try:
            session = (await self._get_mgr()).get_current_session()
            if session:
                if cmd == "prev":
                    await session.try_skip_previous_async()
                elif cmd == "toggle":
                    await session.try_toggle_play_pause_async()
                elif cmd == "next":
                    await session.try_skip_next_async()
        except Exception:
            self._mgr = None


# ==============================================================================
# ГРОМКОСТЬ ИГРЫ (ЛЕНИВЫЙ PYCAW) + МОНИТОР GPU (nvml.dll)
# ==============================================================================
class PresentMonFPSMonitor:
    """Лёгкий мониторинг FPS и 1% Low FPS через официальный Intel PresentMon (ETW, без инъекции в игру)."""

    def __init__(self):
        self._lock = threading.Lock()
        self._proc: subprocess.Popen | None = None
        self._pid: int | None = None
        self._frames: deque[tuple[float, float]] = deque(maxlen=600)
        self._stop_ev = threading.Event()
        self._reader: threading.Thread | None = None
        self.exe_path = find_presentmon_exe()

    def refresh_exe(self) -> str:
        self.exe_path = find_presentmon_exe()
        return self.exe_path

    def sync(self, pid: int | None, enabled: bool):
        if not enabled or not pid or not is_admin():
            if self._proc is not None:
                self.stop()
            self._restart_pid = None
            self._restart_cnt = 0
            return
        if not self.exe_path or not os.path.isfile(self.exe_path):
            self.exe_path = find_presentmon_exe()
        if not self.exe_path:
            return
        if self._pid == pid and self._proc is not None:
            if self._proc.poll() is None:
                return
            # PresentMon неожиданно завершился во время активной игры — тихо перезапускаем (до 3 раз с паузой 10с)
            now_m = time.monotonic()
            if getattr(self, "_restart_pid", None) != pid:
                self._restart_pid = pid
                self._restart_cnt = 0
                self._restart_ts = 0.0
            if self._restart_cnt >= 3 or (now_m - getattr(self, "_restart_ts", 0.0)) < 10.0:
                return
            self._restart_cnt += 1
            self._restart_ts = now_m
        else:
            self._restart_pid = pid
            self._restart_cnt = 0
            self._restart_ts = 0.0
        self.stop()
        self._start(pid)

    def _start(self, pid: int):
        self._stop_ev.clear()
        with self._lock:
            self._frames.clear()
        try:
            cmd = [
                self.exe_path,
                "--process_id", str(pid),
                "--output_stdout",
                "--no_console_stats",
                "--terminate_on_proc_exit",
                "--stop_existing_session",
            ]
            self._proc = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                text=True, encoding="utf-8", errors="ignore", bufsize=1,
                creationflags=CREATE_NO_WINDOW,
            )
            self._pid = pid
            self._reader = threading.Thread(target=self._read_loop, args=(self._proc,), daemon=True)
            self._reader.start()
        except Exception:
            self._proc = None
            self._pid = None

    def _read_loop(self, proc: subprocess.Popen):
        ms_idx = -1
        disp_idx = -1
        try:
            assert proc.stdout is not None
            for raw in proc.stdout:
                if self._stop_ev.is_set():
                    break
                line = raw.strip()
                if not line:
                    continue
                if ms_idx < 0:
                    cols = [c.strip().lower() for c in line.split(",")]
                    if "msbetweenpresents" in cols or "msbetweendisplaychange" in cols:
                        disp_idx = cols.index("msbetweendisplaychange") if "msbetweendisplaychange" in cols else -1
                        ms_idx = cols.index("msbetweenpresents") if "msbetweenpresents" in cols else disp_idx
                    continue
                parts = line.split(",")
                idx = disp_idx if (disp_idx >= 0 and disp_idx < len(parts) and parts[disp_idx] not in ("", "0", "0.0", "NA")) else ms_idx
                if idx < 0 or idx >= len(parts):
                    continue
                try:
                    ms = float(parts[idx])
                    if 0.5 <= ms <= 2000.0:
                        with self._lock:
                            self._frames.append((time.monotonic(), ms))
                except ValueError:
                    pass
        except Exception:
            pass

    def get_metrics(self) -> tuple[int | None, int | None]:
        if self._proc is None or self._proc.poll() is not None:
            return None, None
        now = time.monotonic()
        cutoff = now - 1.5
        with self._lock:
            while self._frames and self._frames[0][0] < cutoff:
                self._frames.popleft()
            vals = [ms for _, ms in self._frames]
        n = len(vals)
        if n < 5:
            return None, None
        avg_ms = sum(vals) / n
        if avg_ms <= 0.1:
            return None, None
        fps = int(round(1000.0 / avg_ms))
        vals.sort()
        p99_ms = vals[min(n - 1, int(n * 0.99))]
        low1 = int(round(1000.0 / p99_ms)) if p99_ms > 0.1 else None
        return fps, low1

    def stop(self):
        self._stop_ev.set()
        proc = self._proc
        self._proc = None
        self._pid = None
        if proc is not None:
            try:
                proc.terminate()
                proc.wait(timeout=1.0)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass
        with self._lock:
            self._frames.clear()


class GameAudioController:
    def __init__(self):
        self._loaded, self.available = False, True
        self._comtypes = self._audio_utils = self._vol_iface = None

    def _ensure_loaded(self) -> bool:
        if self._loaded:
            return self.available
        self._loaded = True
        try:
            import comtypes
            from pycaw.pycaw import AudioUtilities, ISimpleAudioVolume
            self._comtypes, self._audio_utils, self._vol_iface = comtypes, AudioUtilities, ISimpleAudioVolume
            self.available = True
        except Exception:
            self.available = False
        return self.available

    def _iface(self, pid: int, name: str):
        if not pid or not self._ensure_loaded():
            return None
        try:
            self._comtypes.CoInitialize()
        except Exception:
            pass
        try:
            tname = (name or "").lower()
            for s in self._audio_utils.GetAllSessions():
                proc = getattr(s, "Process", None)
                if proc and (proc.pid == pid or (tname and proc.name().lower() == tname)):
                    return s._ctl.QueryInterface(self._vol_iface)
        except Exception:
            pass
        return None

    def get_state(self, pid: int, name: str) -> tuple[float, bool] | None:
        v = self._iface(pid, name)
        try:
            return (float(v.GetMasterVolume()), bool(v.GetMute())) if v else None
        except Exception:
            return None

    def set_volume(self, pid: int, name: str, level: float):
        v = self._iface(pid, name)
        if v:
            try:
                v.SetMasterVolume(max(0.0, min(1.0, float(level))), None)
            except Exception:
                pass

    def set_mute(self, pid: int, name: str, muted: bool):
        v = self._iface(pid, name)
        if v:
            try:
                v.SetMute(1 if muted else 0, None)
            except Exception:
                pass

    def adjust_media_volume(self, app_id: str, kind: str, delta: float, exclude_pid: int = 0) -> int | None:
        """Регулирует громкость аудио-сессии активного музыкального плеера / браузера."""
        if not self._ensure_loaded():
            return None
        try:
            self._comtypes.CoInitialize()
        except Exception:
            pass
        low = (app_id or "").lower()
        knd = (kind or "").lower()
        targets: list[str] = []
        m_exe = re.search(r"([a-z0-9_.-]+\.exe)", low)
        if m_exe:
            targets.append(os.path.basename(m_exe.group(1)))
        kind_map = {
            "spotify": ("spotify.exe",),
            "yandex": ("yandexmusic.exe", "яндекс музыка.exe", "browser.exe", "chrome.exe", "msedge.exe", "opera.exe", "firefox.exe"),
            "vk": ("browser.exe", "chrome.exe", "msedge.exe", "opera.exe", "firefox.exe", "brave.exe", "vivaldi.exe"),
            "soundcloud": ("browser.exe", "chrome.exe", "msedge.exe", "opera.exe", "firefox.exe", "brave.exe", "vivaldi.exe"),
            "youtube": ("browser.exe", "chrome.exe", "msedge.exe", "opera.exe", "firefox.exe", "brave.exe", "vivaldi.exe"),
            "browser": ("chrome.exe", "msedge.exe", "browser.exe", "opera.exe", "firefox.exe", "brave.exe", "vivaldi.exe"),
        }
        for nm in kind_map.get(knd, ()):
            if nm not in targets:
                targets.append(nm)
        keywords = ("spotify", "yandex", "chrome", "msedge", "browser", "firefox", "opera", "brave", "vivaldi", "aimp", "vlc", "foobar", "applemusic", "music")
        try:
            sessions = self._audio_utils.GetAllSessions()
            matched = []
            fallback = []
            for s in sessions:
                proc = getattr(s, "Process", None)
                if not proc:
                    continue
                if exclude_pid and proc.pid == exclude_pid:
                    continue
                pnm = (proc.name() or "").lower()
                if not pnm:
                    continue
                if pnm in targets:
                    matched.append(s)
                elif any(kw in low and kw in pnm for kw in keywords):
                    matched.append(s)
                elif any(kw in pnm for kw in keywords):
                    fallback.append(s)
            chosen = matched or fallback
            if not chosen:
                return None
            first_v = chosen[0]._ctl.QueryInterface(self._vol_iface)
            cur = float(first_v.GetMasterVolume())
            nv = round(max(0.0, min(1.0, cur + float(delta))), 2)
            for s in chosen:
                try:
                    vi = s._ctl.QueryInterface(self._vol_iface)
                    vi.SetMasterVolume(nv, None)
                    if nv > 0:
                        vi.SetMute(0, None)
                except Exception:
                    pass
            return int(round(nv * 100))
        except Exception:
            return None


    def adjust_system_volume(self, delta: float) -> int | None:
        """Регулирует общую системную громкость Windows (IAudioEndpointVolume + Win32 fallback)."""
        if self._ensure_loaded():
            try:
                self._comtypes.CoInitialize()
            except Exception:
                pass
            try:
                from pycaw.pycaw import IAudioEndpointVolume
                devices = self._audio_utils.GetSpeakers()
                vol = getattr(devices, "EndpointVolume", None)
                if vol is None:
                    iface = devices.Activate(IAudioEndpointVolume._iid_, self._comtypes.CLSCTX_ALL, None)
                    vol = ctypes.cast(iface, ctypes.POINTER(IAudioEndpointVolume))
                cur = float(vol.GetMasterVolumeLevelScalar())
                nv = round(max(0.0, min(1.0, cur + float(delta))), 2)
                vol.SetMasterVolumeLevelScalar(nv, None)
                if nv > 0:
                    vol.SetMute(0, None)
                return int(round(nv * 100))
            except Exception:
                pass
        # Fallback через системные клавиши громкости Windows, если pycaw недоступен
        try:
            vk = 0xAF if delta > 0 else 0xAE  # VK_VOLUME_UP / VK_VOLUME_DOWN
            steps = max(1, int(round(abs(delta) * 100 / 2)))
            for _ in range(min(steps, 3)):
                ctypes.windll.user32.keybd_event(vk, 0, 0, 0)
                ctypes.windll.user32.keybd_event(vk, 0, 2, 0)
            return -1
        except Exception:
            return None


class _SYSTEM_POWER_STATUS(ctypes.Structure):
    _fields_ = [
        ("ACLineStatus", ctypes.c_ubyte),
        ("BatteryFlag", ctypes.c_ubyte),
        ("BatteryLifePercent", ctypes.c_ubyte),
        ("SystemStatusFlag", ctypes.c_ubyte),
        ("BatteryLifeTime", ctypes.c_ulong),
        ("BatteryFullLifeTime", ctypes.c_ulong),
    ]


def get_win32_battery() -> tuple[int, bool] | None:
    """Возвращает (процент_заряда, на_зарядке) для ноутбуков или None для стационарных ПК."""
    try:
        st = _SYSTEM_POWER_STATUS()
        if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(st)):
            return None
        if st.BatteryFlag == 128 or st.BatteryLifePercent > 100:
            return None
        return (int(st.BatteryLifePercent), bool(st.ACLineStatus == 1))
    except Exception:
        return None


class CPUTempMonitor:
    """Безопасное чтение температуры CPU без драйверов ядра (LibreHardwareMonitor / OpenHardwareMonitor / ACPI WMI)."""

    def __init__(self):
        self._last_ts = 0.0
        self._cached: int | None = None
        self._acpi_ok: bool | None = None

    def _query_ps(self, cmd: str) -> int | None:
        try:
            out = subprocess.check_output(
                ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", cmd],
                creationflags=CREATE_NO_WINDOW, timeout=2.0, stderr=subprocess.DEVNULL,
            ).decode("utf-8", errors="ignore").strip()
            if out:
                val = int(round(float(out.replace(",", "."))))
                if 15 <= val <= 115:
                    return val
        except Exception:
            pass
        return None

    def sample(self) -> int | None:
        now = time.time()
        if now - self._last_ts < 5.0:
            return self._cached
        self._last_ts = now
        procs = {n.lower() for _, n in iter_win32_processes()}
        for exe, ns in (("librehardwaremonitor.exe", "root/LibreHardwareMonitor"), ("openhardwaremonitor.exe", "root/OpenHardwareMonitor")):
            if exe in procs:
                q = f"(Get-CimInstance -Namespace {ns} -ClassName Sensor -ErrorAction SilentlyContinue | Where-Object {{$_.SensorType -eq 'Temperature' -and $_.Name -match 'Package|Core|Tctl|Tdie|CPU'}} | Select-Object -First 1).Value"
                v = self._query_ps(q)
                if v is not None:
                    self._cached = v
                    return v
        if self._acpi_ok is not False:
            q = "$t=(Get-CimInstance -Namespace root/WMI -ClassName MSAcpi_ThermalZoneTemperature -ErrorAction SilentlyContinue | Select-Object -First 1).CurrentTemperature; if($t){[math]::Round($t/10 - 273.15)}"
            v = self._query_ps(q)
            self._acpi_ok = v is not None
            self._cached = v
            return v
        self._cached = None
        return None


class _NvmlUtil(ctypes.Structure):
    _fields_ = [("gpu", ctypes.c_uint), ("memory", ctypes.c_uint)]


class _NvmlMem(ctypes.Structure):
    _fields_ = [("total", ctypes.c_ulonglong), ("free", ctypes.c_ulonglong), ("used", ctypes.c_ulonglong)]


class GPUMonitor:
    def __init__(self):
        self._nvml = self._handle = self._smi = None
        self._last_ps = 0.0
        self._cached = {"available": False, "util": 0.0, "vram_used_mb": 0.0, "vram_total_mb": 0.0, "temp": None}
        self._init_nvml()
        if not self._nvml:
            self._smi = shutil.which("nvidia-smi") or os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "nvidia-smi.exe")
            if not os.path.exists(self._smi):
                self._smi = None

    def _init_nvml(self):
        for p in ("nvml.dll", os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "nvml.dll"),
                  os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "NVIDIA Corporation", "NVSMI", "nvml.dll")):
            try:
                lib = ctypes.CDLL(p)
                init = getattr(lib, "nvmlInit_v2", None) or getattr(lib, "nvmlInit", None)
                get_h = getattr(lib, "nvmlDeviceGetHandleByIndex_v2", None) or getattr(lib, "nvmlDeviceGetHandleByIndex", None)
                if not init or not get_h or init() != 0:
                    continue
                get_h.argtypes = [ctypes.c_uint, ctypes.POINTER(ctypes.c_void_p)]
                h = ctypes.c_void_p()
                if get_h(0, ctypes.byref(h)) != 0:
                    continue
                lib.nvmlDeviceGetUtilizationRates.argtypes = [ctypes.c_void_p, ctypes.POINTER(_NvmlUtil)]
                lib.nvmlDeviceGetMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(_NvmlMem)]
                lib.nvmlDeviceGetTemperature.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.POINTER(ctypes.c_uint)]
                self._nvml, self._handle = lib, h
                return
            except Exception:
                continue

    def close(self):
        if self._nvml:
            try:
                self._nvml.nvmlShutdown()
            except Exception:
                pass
            self._nvml = self._handle = None

    def sample(self) -> dict:
        if self._nvml and self._handle:
            try:
                u, m, t = _NvmlUtil(), _NvmlMem(), ctypes.c_uint(0)
                uo = self._nvml.nvmlDeviceGetUtilizationRates(self._handle, ctypes.byref(u)) == 0
                mo = self._nvml.nvmlDeviceGetMemoryInfo(self._handle, ctypes.byref(m)) == 0
                to = self._nvml.nvmlDeviceGetTemperature(self._handle, 0, ctypes.byref(t)) == 0
                if uo or mo:
                    self._cached = {
                        "available": True, "util": float(min(100, u.gpu)) if uo else 0.0,
                        "vram_used_mb": m.used / 1048576 if mo else 0.0,
                        "vram_total_mb": m.total / 1048576 if mo else 0.0,
                        "temp": int(t.value) if to else None,
                    }
                    return self._cached
            except Exception:
                pass
        if self._smi:
            try:
                out = subprocess.check_output(
                    [self._smi, "--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu", "--format=csv,noheader,nounits"],
                    creationflags=CREATE_NO_WINDOW, timeout=2.0, stderr=subprocess.DEVNULL
                ).decode("utf-8", errors="ignore").strip().splitlines()[0].split(",")
                self._cached = {
                    "available": True, "util": max(0.0, min(100.0, float(out[0]))),
                    "vram_used_mb": float(out[1]), "vram_total_mb": float(out[2]),
                    "temp": int(float(out[3])) if out[3].strip().replace(".", "", 1).isdigit() else None,
                }
                return self._cached
            except Exception:
                pass
        now = time.time()
        if now - self._last_ps >= 6.0:
            self._last_ps = now
            ps = ("$u=0;$m=0;"
                  "try{$u=[math]::Min(100,[math]::Round(((Get-Counter '\\GPU Engine(*engtype_3D)\\Utilization Percentage' -EA Stop).CounterSamples|Measure -Prop CookedValue -Sum).Sum,1))}catch{};"
                  "try{$m=[math]::Round((((Get-Counter '\\GPU Adapter Memory(*)\\Dedicated Usage' -EA Stop).CounterSamples|Measure -Prop CookedValue -Sum).Sum/1MB),0)}catch{};"
                  "Write-Output \"$u,$m\"")
            try:
                p = subprocess.check_output(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                                            creationflags=CREATE_NO_WINDOW, timeout=4.0, stderr=subprocess.DEVNULL).decode().splitlines()[-1].split(",")
                self._cached = {"available": True, "util": float(p[0].replace(",", ".")), "vram_used_mb": float(p[1].replace(",", ".")), "vram_total_mb": 0.0, "temp": None}
            except Exception:
                pass
        return self._cached


# ==============================================================================
# ПОДСКАЗКА + ДАШБОРД
# ==============================================================================
class HoverTooltip:
    def __init__(self, widget, text_getter, delay_ms: int = 240):
        self.widget, self.text_getter, self.delay_ms = widget, text_getter, delay_ms
        self.tip_win = self._show_job = self._leave_job = None
        for tgt in [t for t in ([widget] + [getattr(widget, a, None) for a in ("_canvas", "_text_label", "_image_label")]) if t is not None]:
            tgt.bind("<Enter>", self._on_enter, add="+")
            tgt.bind("<Leave>", self._on_leave, add="+")
            tgt.bind("<ButtonPress>", self._hide, add="+")

    def _on_enter(self, _=None):
        if self._leave_job:
            self.widget.after_cancel(self._leave_job)
            self._leave_job = None
        if not self.tip_win and not self._show_job:
            self._show_job = self.widget.after(self.delay_ms, self._show)

    def _on_leave(self, _=None):
        if self._show_job:
            self.widget.after_cancel(self._show_job)
            self._show_job = None
        self._leave_job = self.widget.after(60, self._check_left)

    def _check_left(self):
        self._leave_job = None
        try:
            px, py = self.widget.winfo_pointerx(), self.widget.winfo_pointery()
            wx, wy = self.widget.winfo_rootx(), self.widget.winfo_rooty()
            if wx <= px <= wx + self.widget.winfo_width() and wy <= py <= wy + self.widget.winfo_height():
                return
        except Exception:
            pass
        self._hide()

    def _show(self):
        self._show_job = None
        txt = (self.text_getter() or "").strip()
        if not txt:
            return
        self._hide()
        try:
            tw = ctk.CTkToplevel(self.widget)
            tw.withdraw()
            tw.overrideredirect(True)
            tw.attributes("-topmost", True)
            tw.configure(fg_color="#4a4d57")
            inner = ctk.CTkFrame(tw, fg_color="#111214", corner_radius=7)
            inner.pack(padx=1, pady=1)
            ctk.CTkLabel(inner, text=txt, font=ui_font(11), text_color="#eceef2", wraplength=290, justify="left", padx=9, pady=5).pack()
            tw.update_idletasks()
            x = min(self.widget.winfo_rootx() + 4, max(8, self.widget.winfo_screenwidth() - tw.winfo_reqwidth() - 12))
            y = self.widget.winfo_rooty() - tw.winfo_reqheight() - 6
            if y < 8:
                y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
            tw.geometry(f"+{x}+{y}")
            tw.deiconify()
            self.tip_win = tw
        except Exception:
            self.tip_win = None

    def _hide(self, _=None):
        for attr in ("_show_job", "_leave_job"):
            job = getattr(self, attr)
            if job:
                try:
                    self.widget.after_cancel(job)
                except Exception:
                    pass
                setattr(self, attr, None)
        if self.tip_win:
            try:
                self.tip_win.destroy()
            except Exception:
                pass
            self.tip_win = None


class DashboardPanel(ctk.CTkFrame):
    def __init__(self, parent, app: "VodkaRPCApp"):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self._cache: dict = {}
        self._tooltips: list[HoverTooltip] = []
        self._prev_img = self._music_img = None
        self._music_shown = self._vol_shown = self._vol_drag = False
        self._music_anim_job = None
        t, icons = app.t, app.shared_icons

        ctk.CTkLabel(self, text=L("Предпросмотр статуса", 'Status Preview'), font=ui_font(12, True), text_color=t["text_muted"]).pack(side="top", anchor="w", padx=4, pady=(0, 4))

        # 1. Карточка превью Discord («Играет в»)
        p_card = ctk.CTkFrame(self, fg_color="#111214", corner_radius=13, border_width=1, border_color="#232428")
        p_card.pack(side="top", fill="x", pady=(0, 6))

        p_head = ctk.CTkFrame(p_card, fg_color="transparent")
        p_head.pack(fill="x", padx=12, pady=(7, 4))
        ctk.CTkLabel(p_head, text=L("Играет в", 'Playing'), font=ui_font(12, True), text_color="#dbdee1").pack(side="left")
        ctk.CTkLabel(p_head, text="•••", font=ui_font(11, True), text_color="#80848e").pack(side="right")

        body = ctk.CTkFrame(p_card, fg_color="transparent")
        body.pack(fill="x", padx=12, pady=(0, 8))

        self.prev_icon_box = ctk.CTkFrame(body, width=54, height=54, fg_color="#1e1f22", corner_radius=9)
        self.prev_icon_box.pack_propagate(False)
        self.prev_icon_box.pack(side="left", padx=(0, 12))
        self.prev_icon_lbl = ctk.CTkLabel(self.prev_icon_box, text="VI", font=ui_font(18, True), text_color=t["accent"])
        self.prev_icon_lbl.pack(expand=True)

        info = ctk.CTkFrame(body, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True)
        self.prev_title = ctk.CTkLabel(info, text=FIXED_LARGE_TEXT, font=ui_font(13, True), text_color="#f2f3f5")
        self.prev_title.pack(anchor="w")
        self.prev_details = ctk.CTkLabel(info, text="", font=ui_font(11), text_color="#dbdee1")
        self.prev_state = ctk.CTkLabel(info, text="", font=ui_font(11), text_color="#dbdee1")

        self.prev_timer_row = ctk.CTkFrame(info, fg_color="transparent")
        ctk.CTkLabel(self.prev_timer_row, text="", image=icons["gamepad"]).pack(side="left", padx=(0, 5))
        self.prev_timer = ctk.CTkLabel(self.prev_timer_row, text="00:00", font=ctk.CTkFont(family="Consolas", size=11, weight="bold"), text_color="#49b972")
        self.prev_timer.pack(side="left")

        self.prev_btns_box = ctk.CTkFrame(p_card, fg_color="transparent")
        self.prev_btn1 = self._make_preview_btn(self.prev_btns_box, 1)
        self.prev_btn2 = self._make_preview_btn(self.prev_btns_box, 2)

        # 2. Слот музыкальной карточки
        self.music_slot = ctk.CTkFrame(self, fg_color="transparent")
        self.music_card = ctk.CTkFrame(self.music_slot, fg_color="#111214", corner_radius=13, border_width=1, border_color="#232428")
        self.music_card.pack(fill="x", pady=(0, 6))

        m_head = ctk.CTkFrame(self.music_card, fg_color="transparent")
        m_head.pack(fill="x", padx=12, pady=(6, 2))
        self.music_dot = ctk.CTkLabel(m_head, text="●", font=ui_font(10), text_color="#1db954")
        self.music_dot.pack(side="left", padx=(0, 5))
        self.music_src_lbl = ctk.CTkLabel(m_head, text=L("Слушает музыку", 'Listening to music'), font=ui_font(11, True), text_color="#dbdee1")
        self.music_src_lbl.pack(side="left")

        m_body = ctk.CTkFrame(self.music_card, fg_color="transparent")
        m_body.pack(fill="x", padx=12, pady=(0, 8))

        self.music_art_box = ctk.CTkFrame(m_body, width=48, height=48, fg_color="#1e1f22", corner_radius=8, border_width=1, border_color="#2b2d31", cursor="hand2")
        self.music_art_box.pack_propagate(False)
        self.music_art_box.pack(side="left", padx=(0, 10))
        self.music_art_lbl = ctk.CTkLabel(self.music_art_box, text="♪", font=ui_font(18, True), text_color="#b5bac1", cursor="hand2")
        self.music_art_lbl.pack(expand=True)
        for w in (self.music_art_box, self.music_art_lbl):
            w.bind("<Button-1>", lambda _e: app._open_media_player())
        self._tooltips.append(HoverTooltip(self.music_art_box, lambda: L("Нажми на обложку, чтобы открыть плеер", 'Click cover art to focus player')))

        m_info = ctk.CTkFrame(m_body, fg_color="transparent")
        m_info.pack(side="left", fill="both", expand=True)

        m_top = ctk.CTkFrame(m_info, fg_color="transparent")
        m_top.pack(fill="x")
        # Сначала упаковываем кнопки справа, чтобы длинный текст на HiDPI никогда не выдавливал «Следующий трек»
        m_ctrls = ctk.CTkFrame(m_top, fg_color="transparent")
        m_ctrls.pack(side="right", anchor="center")
        ctk.CTkButton(m_ctrls, text="", image=icons["prev"], width=22, height=22, corner_radius=11, fg_color="transparent",
                      hover_color="#232428", command=lambda: app._send_media_cmd("prev")).pack(side="left", padx=1)
        self.music_play_btn = ctk.CTkButton(m_ctrls, text="", image=icons["play"], width=26, height=26, corner_radius=13,
                                            fg_color="transparent", hover_color="#232428",
                                            command=lambda: app._send_media_cmd("toggle"))
        self.music_play_btn.pack(side="left", padx=2)
        ctk.CTkButton(m_ctrls, text="", image=icons["next"], width=22, height=22, corner_radius=11, fg_color="transparent",
                      hover_color="#232428", command=lambda: app._send_media_cmd("next")).pack(side="left", padx=1)

        m_txt = ctk.CTkFrame(m_top, fg_color="transparent")
        m_txt.pack(side="left", fill="both", expand=True, padx=(0, 6))
        self._m_txt_box = m_txt
        self.music_title_lbl = ctk.CTkLabel(m_txt, text="", font=ui_font(12, True), text_color="#f2f3f5", anchor="w")
        self.music_title_lbl.pack(fill="x")
        self.music_artist_lbl = ctk.CTkLabel(m_txt, text="", font=ui_font(11), text_color="#b5bac1", anchor="w")
        self.music_artist_lbl.pack(fill="x")

        m_prog = ctk.CTkFrame(m_info, fg_color="transparent")
        m_prog.pack(fill="x", pady=(4, 0))
        self.music_pos_lbl = ctk.CTkLabel(m_prog, text="00:00", font=ctk.CTkFont(family="Consolas", size=10), text_color="#b5bac1")
        self.music_pos_lbl.pack(side="left", padx=(0, 6))
        self.music_bar = ctk.CTkProgressBar(m_prog, height=4, corner_radius=2, fg_color="#383a40", progress_color="#f2f3f5")
        self.music_bar.pack(side="left", fill="x", expand=True)
        self.music_bar.set(0)
        self.music_dur_lbl = ctk.CTkLabel(m_prog, text="00:00", font=ctk.CTkFont(family="Consolas", size=10), text_color="#b5bac1")
        self.music_dur_lbl.pack(side="left", padx=(6, 0))

        # 3. Три плашки статистики времени
        self.stats_grid = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_grid.pack(side="top", fill="x", pady=(0, 6))
        for i in range(3):
            self.stats_grid.columnconfigure(i, weight=1, uniform="st")
        self.stat_sess = self._make_tile(self.stats_grid, 0, L("Сессия", 'Session'), "00:00", t["green"])
        self.stat_today = self._make_tile(self.stats_grid, 1, L("Сегодня", 'Today'), L("0 м 00 с", '0m 00s'), t["accent_alt"])
        self.stat_total = self._make_tile(self.stats_grid, 2, L("Всего", 'Total'), L("0 м 00 с", '0m 00s'), t["accent"])

        # 4. Диагностика Discord (прибита к низу)
        diag = ctk.CTkFrame(self, fg_color=t["bg_card"], corner_radius=13, border_width=1, border_color=t["border"])
        diag.pack(side="bottom", fill="x", pady=(6, 0))
        d_row = ctk.CTkFrame(diag, fg_color="transparent")
        d_row.pack(fill="x", padx=12, pady=7)
        self.diag_lbl = ctk.CTkLabel(d_row, text=L("Discord: поиск...", 'Discord: searching...'), font=ui_font(11), text_color=t["text_main"])
        self.diag_lbl.pack(side="left")
        self.diag_btn = ctk.CTkButton(d_row, text=L("Открыть Discord", 'Open Discord'), width=122, height=24, font=ui_font(11, True),
                                      fg_color=t["bg_input"], hover_color=t["bg_hover"], text_color=t["text_main"],
                                      command=app._open_discord)
        self.diag_btn.pack(side="right")

        # 5. Нагрузка системы CPU / RAM / GPU + громкость игры
        hw = ctk.CTkFrame(self, fg_color=t["bg_card"], corner_radius=13, border_width=1, border_color=t["border"])
        hw.pack(side="top", fill="both", expand=True)

        hw_h = ctk.CTkFrame(hw, fg_color="transparent")
        hw_h.pack(fill="x", padx=12, pady=(8, 2))
        ctk.CTkLabel(hw_h, text=L("Нагрузка системы", 'System Load'), font=ui_font(12, True), text_color=t["accent_alt"]).pack(side="left")
        self.mon_peaks = ctk.CTkLabel(hw_h, text=L("Пики: –", 'Peaks: –'), font=ui_font(10), text_color=t["text_muted"], cursor="hand2")
        self.mon_peaks.pack(side="right")
        self.mon_peaks.bind("<Button-1>", lambda e: app._manual_reset_peaks())
        self._tooltips.append(HoverTooltip(self.mon_peaks, lambda: L("Нажми, чтобы сбросить пиковые значения за сессию", 'Click to reset session peak values')))

        self.cpu_lbl, self.cpu_bar = self._make_bar(hw, "CPU", t["accent_alt"])
        self.ram_lbl, self.ram_bar = self._make_bar(hw, "RAM", t["accent_sec"])
        self.gpu_lbl, self.gpu_bar = self._make_bar(hw, "GPU", t["accent"])

        self.game_res_lbl = ctk.CTkLabel(hw, text=L("Процесс игры: ожидание запуска", 'Game process: waiting...'), font=ui_font(11), text_color=t["text_muted"], anchor="w")
        self.game_res_lbl.pack(fill="x", padx=12, pady=(5, 3))

        self.vol_row = ctk.CTkFrame(hw, fg_color=t["bg_input"], corner_radius=8)
        self.vol_btn = ctk.CTkButton(self.vol_row, text="🔊", width=26, height=22, corner_radius=6, fg_color=t["bg_main"],
                                     hover_color=t["bg_hover"], text_color=t["text_main"], font=ui_font(11),
                                     command=app._toggle_game_mute)
        self.vol_btn.pack(side="left", padx=6, pady=3)
        ctk.CTkLabel(self.vol_row, text=L("Звук игры", 'Game audio'), font=ui_font(10, True), text_color=t["text_muted"]).pack(side="left", padx=(0, 6))
        self.vol_slider = ctk.CTkSlider(self.vol_row, from_=0.0, to=1.0, number_of_steps=50, progress_color=t["accent_alt"],
                                        button_color=t["accent"], button_hover_color=t["accent_hover"], command=self._on_vol)
        self.vol_slider.set(1.0)
        self.vol_slider.pack(side="left", fill="x", expand=True, padx=(0, 6), pady=3)
        self.vol_slider.bind("<ButtonPress-1>", lambda e: setattr(self, "_vol_drag", True), add="+")
        self.vol_slider.bind("<ButtonRelease-1>", lambda e: setattr(self, "_vol_drag", False), add="+")
        self.vol_pct = ctk.CTkLabel(self.vol_row, text="100%", width=34, font=ui_font(10, True), text_color=t["text_main"])
        self.vol_pct.pack(side="right", padx=(0, 8))

    def _make_preview_btn(self, parent, idx: int):
        b = ctk.CTkButton(parent, text=L(f"Кнопка {idx}", f"Button {idx}"), height=24, corner_radius=6, fg_color="#2b2d31",
                          hover_color="#383a40", text_color="#f2f3f5", font=ui_font(11, True),
                          command=lambda: self.app._open_preview_url(idx))
        self._tooltips.append(HoverTooltip(b, lambda: self.app._get_preview_tooltip(idx)))
        return b

    def _make_tile(self, parent, col, title, initial, accent):
        t = self.app.t
        tile = ctk.CTkFrame(parent, fg_color=t["bg_card"], corner_radius=11, border_width=1, border_color=t["border"])
        tile.grid(row=0, column=col, sticky="ew", padx=(0, 4) if col == 0 else ((4, 0) if col == 2 else (2, 2)))
        ctk.CTkLabel(tile, text=title, font=ui_font(10), text_color=t["text_muted"]).pack(anchor="w", padx=9, pady=(5, 0))
        v = ctk.CTkLabel(tile, text=initial, font=ui_font(13, True), text_color=accent)
        v.pack(anchor="w", padx=9, pady=(0, 5))
        return v

    def _make_bar(self, parent, label, color):
        t = self.app.t
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=2)
        top = ctk.CTkFrame(row, fg_color="transparent")
        top.pack(fill="x")
        ctk.CTkLabel(top, text=label, font=ui_font(11, True), text_color=t["text_muted"]).pack(side="left")
        val = ctk.CTkLabel(top, text="–", font=ui_font(11), text_color=t["text_main"])
        val.pack(side="right")
        bar = ctk.CTkProgressBar(row, height=6, fg_color=t["bg_main"], progress_color=color)
        bar.pack(fill="x", pady=(2, 0))
        bar.set(0)
        return val, bar

    def _on_vol(self, v):
        self.vol_pct.configure(text=f"{int(round(float(v) * 100))}%")
        self.app._set_game_volume(float(v))

    def _chg(self, key, val) -> bool:
        if self._cache.get(key) == val:
            return False
        self._cache[key] = val
        return True

    def cleanup_tooltips(self):
        for tip in self._tooltips:
            tip._hide()

    def apply_icon(self, pil_img: Image.Image | None):
        if not self._chg("icon", id(pil_img) if pil_img else None):
            return
        if pil_img:
            p = prepare_preview_image(pil_img, 54, 9)
            self._prev_img = ctk.CTkImage(light_image=p, dark_image=p, size=(54, 54))
            self.prev_icon_box.configure(fg_color="transparent")
            self.prev_icon_lbl.configure(text="", image=self._prev_img)
        else:
            self.prev_icon_box.configure(fg_color="#1e1f22")
            self.prev_icon_lbl.configure(text="VI", image=None)

    def update_preview(self, title, details, state, show_timer, b1_on, b1_lbl, b2_on, b2_lbl):
        if not self._chg("prev", (title, details, state, show_timer, b1_on, b1_lbl, b2_on, b2_lbl)):
            return
        self.prev_title.configure(text=title[:38])
        for w in (self.prev_details, self.prev_state, self.prev_timer_row):
            w.pack_forget()
        if details:
            self.prev_details.configure(text=details[:42])
            self.prev_details.pack(anchor="w")
        if state:
            self.prev_state.configure(text=state[:42])
            self.prev_state.pack(anchor="w")
        if show_timer:
            self.prev_timer_row.pack(anchor="w", pady=(1, 0))

        self.prev_btns_box.pack_forget()
        self.prev_btn1.pack_forget()
        self.prev_btn2.pack_forget()
        if b1_on:
            self.prev_btn1.configure(text=(b1_lbl or L("Кнопка 1", 'Button 1'))[:32])
            self.prev_btn1.pack(fill="x", pady=(0, 3 if b2_on else 0))
            if b2_on:
                self.prev_btn2.configure(text=(b2_lbl or L("Кнопка 2", 'Button 2'))[:32])
                self.prev_btn2.pack(fill="x")
            self.prev_btns_box.pack(fill="x", padx=12, pady=(0, 8))

    def update_timer(self, txt: str):
        if self._chg("tmr", txt):
            self.prev_timer.configure(text=txt)

    def _animate_music_slot(self, show: bool):
        if self._music_anim_job:
            try:
                self.after_cancel(self._music_anim_job)
            except Exception:
                pass
            self._music_anim_job = None

        steps = 12
        if show:
            self.music_card.update_idletasks()
            target = max(100, self.music_card.winfo_reqheight() + 6)
            self.music_card.pack_forget()
            self.music_slot.pack_propagate(False)
            if not self.music_slot.winfo_ismapped():
                self.music_slot.configure(height=1)
                self.music_slot.pack(side="top", fill="x", before=self.stats_grid)
            start = max(1, int(self.music_slot.cget("height"))) if self.music_slot.winfo_ismapped() else 1
        else:
            if not self.music_slot.winfo_ismapped():
                return
            start = max(1, self.music_slot.winfo_height())
            target = 0
            self.music_slot.pack_propagate(False)
            self.music_slot.configure(height=start)
            self.music_card.pack_forget()

        def _step(i: int):
            e = 1.0 - (1.0 - i / steps) ** 4
            h = max(0, int(round(start + (target - start) * e)))
            try:
                if i >= steps:
                    if show:
                        self.music_card.pack(fill="x", pady=(0, 6))
                        self.music_slot.pack_propagate(True)
                    else:
                        self.music_slot.pack_forget()
                        self.music_card.pack(fill="x", pady=(0, 6))
                    self._music_anim_job = None
                    return
                self.music_slot.configure(height=max(1, h))
            except Exception:
                self._music_anim_job = None
                return
            self._music_anim_job = self.after(10, lambda: _step(i + 1))

        _step(1)

    def update_music(self, media: dict, rpc_enabled: bool):
        active = bool(media.get("active") and (rpc_enabled or media.get("kind") == "spotify"))
        if active != self._music_shown:
            self._music_shown = active
            self._animate_music_slot(active)
        if not active:
            return

        src, col, title, artist, playing = (
            media.get("source", L("Слушает музыку", 'Listening to music')), media.get("color", "#b5bac1"),
            media.get("title", ""), media.get("artist", ""), bool(media.get("playing")),
        )
        def _fit_txt(s: str, px_sz: int, bold: bool, max_logical_w: int) -> str:
            if not s:
                return s
            try:
                sc = self.app._ov_scale()
                f_key = (px_sz, bold, round(sc, 2))
                fcache = getattr(self, "_m_fcache", None)
                if fcache is None:
                    fcache = self._m_fcache = {}
                ft = fcache.get(f_key)
                if ft is None:
                    ft = tkfont.Font(family=UI_FONT, size=-max(9, int(round(px_sz * sc))), weight="bold" if bold else "normal")
                    fcache[f_key] = ft
                lim = max(80, int(round(max_logical_w * sc)))
                if ft.measure(s) <= lim:
                    return s
                lo, hi = 1, len(s)
                while lo < hi:
                    mid = (lo + hi + 1) // 2
                    if ft.measure(s[:mid].rstrip() + "…") <= lim:
                        lo = mid
                    else:
                        hi = mid - 1
                return s[:lo].rstrip() + "…"
            except Exception:
                lim_ch = 26 if bold else 30
                return (s[:lim_ch] + "…") if len(s) > lim_ch else s

        try:
            sc_cur = self.app._ov_scale()
            box_w = int(round(self._m_txt_box.winfo_width() / sc_cur)) if self._m_txt_box.winfo_width() > 40 else 210
        except Exception:
            box_w = 210
        avail_w = max(120, box_w - 8)
        if self._chg("m_meta", (src, col, title, artist, playing, avail_w // 12)):
            self.music_dot.configure(text_color=col)
            self.music_src_lbl.configure(text=src)
            self.music_title_lbl.configure(text=_fit_txt(title, 12, True, avail_w))
            art_txt = artist if artist else L("Неизвестный исполнитель", 'Unknown artist')
            self.music_artist_lbl.configure(text=_fit_txt(art_txt, 11, False, avail_w))
            self.music_play_btn.configure(image=self.app.shared_icons["pause" if playing else "play"])

        thumb = media.get("thumb")
        if self._chg("m_art", id(thumb) if thumb else None):
            if thumb:
                p = prepare_preview_image(thumb, 48, 8)
                self._music_img = ctk.CTkImage(light_image=p, dark_image=p, size=(48, 48))
                self.music_art_box.configure(fg_color="transparent")
                self.music_art_lbl.configure(text="", image=self._music_img)
            else:
                self.music_art_box.configure(fg_color="#1e1f22")
                self.music_art_lbl.configure(text="♪", image=None, text_color=col)

        dur, pos = float(media.get("dur_sec", 0.0)), float(media.get("pos_sec", 0.0))
        if playing and dur > 0:
            pos = min(dur, pos + max(0.0, time.time() - float(media.get("fetched_at", time.time()))))
        if self._chg("m_time", (int(pos), int(dur))):
            self.music_pos_lbl.configure(text=format_duration(int(pos)))
            self.music_dur_lbl.configure(text=format_duration(int(dur)) if dur > 0 else "–:–")
            self.music_bar.set((pos / dur) if dur > 0 else 0.0)

    def update_stats(self, sess, today, total):
        if self._chg("st_s", sess):
            self.stat_sess.configure(text=sess)
        if self._chg("st_d", today):
            self.stat_today.configure(text=today)
        if self._chg("st_t", total):
            self.stat_total.configure(text=total)

    def _dyn_col(self, pct, default, temp=None):
        t = self.app.t
        if (temp is not None and temp >= 82) or pct >= 92:
            return t["red"]
        if (temp is not None and temp >= 74) or pct >= 80:
            return t["yellow"]
        return default

    def update_hw(self, m: dict, peaks: dict, vol: tuple[float, bool] | None):
        hw_sig = (
            int(round(m["cpu_pct"])), m.get("cpu_temp"),
            round(m["ram_used_gb"], 1), int(round(m["ram_pct"])),
            m["gpu_available"], int(round(m["gpu_pct"])), int(m["gpu_vram_used_mb"] // 64), m["gpu_temp"],
            m["game_pid"], m["game_name"], int(round(m["game_ram_mb"])), round(m["game_cpu_pct"], 1), m["game_boosted"],
            peaks.get("temp"), round(peaks.get("vram_gb", 0.0), 1), int(round(peaks.get("gpu", 0.0))),
            (int(round(vol[0] * 100)), bool(vol[1])) if vol is not None else None,
        )
        if not self._chg("hw_all", hw_sig):
            return
        t = self.app.t
        ct = m.get("cpu_temp")
        c_col = self._dyn_col(m["cpu_pct"], t["accent_alt"], ct)
        c_txt = f"{m['cpu_pct']:.0f}%  •  {ct}°C" if ct is not None else f"{m['cpu_pct']:.0f}%"
        if self._chg("cpu", (c_txt, c_col)):
            self.cpu_lbl.configure(text=c_txt, text_color=c_col if c_col != t["accent_alt"] else t["text_main"])
            self.cpu_bar.configure(progress_color=c_col)
            self.cpu_bar.set(max(0.0, min(1.0, m["cpu_pct"] / 100.0)))

        r_col = self._dyn_col(m["ram_pct"], t["accent_sec"])
        r_txt = L(f"{m['ram_used_gb']:.1f} / {m['ram_total_gb']:.1f} ГБ ({m['ram_pct']:.0f}%)", f"{m['ram_used_gb']:.1f} / {m['ram_total_gb']:.1f} GB ({m['ram_pct']:.0f}%)")
        if self._chg("ram", (r_txt, r_col)):
            self.ram_lbl.configure(text=r_txt, text_color=r_col if r_col != t["accent_sec"] else t["text_main"])
            self.ram_bar.configure(progress_color=r_col)
            self.ram_bar.set(max(0.0, min(1.0, m["ram_pct"] / 100.0)))

        if m["gpu_available"]:
            pts = [f"{m['gpu_pct']:.0f}%"]
            if m["gpu_vram_total_mb"] > 0:
                pts.append(L(f"VRAM {m['gpu_vram_used_mb'] / 1024:.1f}/{m['gpu_vram_total_mb'] / 1024:.1f} ГБ", f"VRAM {m['gpu_vram_used_mb'] / 1024:.1f}/{m['gpu_vram_total_mb'] / 1024:.1f} GB"))
            elif m["gpu_vram_used_mb"] > 0:
                pts.append(L(f"VRAM {m['gpu_vram_used_mb'] / 1024:.1f} ГБ", f"VRAM {m['gpu_vram_used_mb'] / 1024:.1f} GB"))
            if m["gpu_temp"] is not None:
                pts.append(f"{m['gpu_temp']}°C")
            g_txt, g_col, g_val = "  •  ".join(pts), self._dyn_col(m["gpu_pct"], t["accent"], m["gpu_temp"]), max(0.0, min(1.0, m["gpu_pct"] / 100.0))
        else:
            g_txt, g_col, g_val = L("нет данных", 'no data'), t["accent"], 0.0
        if self._chg("gpu", (g_txt, g_col)):
            self.gpu_lbl.configure(text=g_txt, text_color=g_col if g_col != t["accent"] else t["text_main"])
            self.gpu_bar.configure(progress_color=g_col)
            self.gpu_bar.set(g_val)

        if m["game_pid"] and m["game_name"]:
            bst = " • Boost" if m["game_boosted"] else ""
            gr_txt, gr_col = L(f"{m['game_name']} – RAM {m['game_ram_mb']:.0f} МБ • CPU {m['game_cpu_pct']:.1f}%{bst}", f"{m['game_name']} – RAM {m['game_ram_mb']:.0f} MB • CPU {m['game_cpu_pct']:.1f}%{bst}"), t["green"]
            pk = ([L(f"VRAM {peaks['vram_gb']:.1f} ГБ", f"VRAM {peaks['vram_gb']:.1f} GB")] if peaks["vram_gb"] > 0 else []) + (
                [f"{peaks['temp']}°C"] if peaks["temp"] is not None else ([f"GPU {peaks['gpu']:.0f}%"] if peaks["gpu"] > 0 else [])
            )
            pk_txt = L(f"Пики: {' • '.join(pk)}", f"Peaks: {' • '.join(pk)}") if pk else L("Пики: сбор...", "Peaks: collecting...")
        else:
            gr_txt, gr_col, pk_txt = L("Процесс игры: ожидание запуска", 'Game process: waiting...'), t["text_muted"], L("Пики: –", 'Peaks: –')
        if self._chg("gr", (gr_txt, gr_col)):
            self.game_res_lbl.configure(text=gr_txt, text_color=gr_col)
        if self._chg("pk", pk_txt):
            self.mon_peaks.configure(text=pk_txt)

        show_v = bool(m["game_pid"] and vol is not None)
        if show_v != self._vol_shown:
            self._vol_shown = show_v
            self.vol_row.pack(fill="x", padx=12, pady=(2, 6)) if show_v else self.vol_row.pack_forget()
        if show_v and vol is not None:
            lvl, muted = vol
            pct = int(round(lvl * 100))
            if self._chg("vol", (pct, muted)):
                self.vol_btn.configure(text="🔇" if muted or pct == 0 else "🔊")
                self.vol_pct.configure(text="Mute" if muted else f"{pct}%")
                if not self._vol_drag:
                    self.vol_slider.set(lvl)

    def update_diag(self, client_name: str, ipc_ok: bool, music_ipc: bool):
        if self._chg("diag", (client_name, ipc_ok, music_ipc)):
            t = self.app.t
            if client_name == "Не запущен":
                txt = L("Discord: не запущен", 'Discord: not running')
            else:
                st = L("Статус активен", 'Status active') if ipc_ok else L("Ожидание", 'Waiting')
                m_tag = L(" • Музыка", ' • Music') if music_ipc else ""
                txt = f"{client_name}: {L('запущен', 'running')}  •  {st}{m_tag}"
            self.diag_lbl.configure(text=txt)
            if client_name == "Не запущен":
                self.diag_btn.configure(text=L("Запустить Discord", 'Launch Discord'), fg_color=t["accent_sec"],
                                        hover_color=t["accent_sec_hover"], text_color="#ffffff",
                                        command=self.app._launch_discord)
            else:
                self.diag_btn.configure(text=L("Открыть Discord", 'Open Discord'), fg_color=t["bg_input"],
                                        hover_color=t["bg_hover"], text_color=t["text_main"],
                                        command=self.app._open_discord)


# ==============================================================================
# ТЁМНОЕ КОНТЕКСТНОЕ МЕНЮ В ТРЕЕ + ОКНО ПЕРВОГО ЗАПУСКА (С ВЫБОРОМ ТЕМЫ)
# ==============================================================================
class TrayPopupMenu(ctk.CTkToplevel):
    def __init__(self, master: "VodkaRPCApp"):
        super().__init__(master)
        self.app, self.is_open, self._anim_job = master, False, None
        t = master.t
        self.withdraw()
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        set_toolwindow_style(self)
        self.configure(fg_color=TRANSP_KEY)
        try:
            self.attributes("-transparentcolor", TRANSP_KEY)
        except Exception:
            pass

        box = ctk.CTkFrame(self, fg_color=t["bg_card"], bg_color=TRANSP_KEY, corner_radius=14, border_width=1, border_color=t["border"])
        box.pack(fill="both", expand=True, padx=0, pady=0)

        head = ctk.CTkFrame(box, fg_color=t["bg_input"], corner_radius=10)
        head.pack(fill="x", padx=8, pady=(8, 6))
        top = ctk.CTkFrame(head, fg_color="transparent")
        top.pack(fill="x", padx=10, pady=(7, 2))
        ctk.CTkLabel(top, text="VODKA GTA RPC", font=ui_font(12, True), text_color=t["text_main"]).pack(side="left")
        self.st_lbl = ctk.CTkLabel(top, text=L("● Ожидание", '● Waiting'), font=ui_font(11, True), text_color=t["accent"])
        self.st_lbl.pack(side="right")
        self.tm_lbl = ctk.CTkLabel(head, text=L("Сессия: 00:00  •  Сегодня: 0 м", 'Session: 00:00  •  Today: 0m'), font=ui_font(11), text_color=t["text_muted"])
        self.tm_lbl.pack(anchor="w", padx=10, pady=(0, 7))

        self._btn(box, L("Открыть окно", "Open Window"), lambda: self._run(lambda: master.show_window(True)), bold=True)
        self._btn(box, L("Режим оверлея", "Overlay Mode"), lambda: self._run(master.open_overlay_from_tray))
        self.launch_b = self._btn(box, L("▶  Запустить лаунчер", "▶  Launch Game"), lambda: self._run(master._launch_game))
        self.restart_b = self._btn(box, L("↻  Перезапустить игру", "↻  Restart Game"), lambda: self._run(master._restart_game))
        self.kill_b = self._btn(box, L("✕  Завершить игру", "✕  Close Game"), lambda: self._run(master._kill_game), t["red"])
        self.pause_b = self._btn(box, L("Скрыть активность", "Hide Activity"), lambda: self._run(master._toggle_pause_anywhere))
        self._btn(box, L("Папка скриншотов", "Screenshots Folder"), lambda: self._run(master._open_screenshots_dir))
        self._btn(box, L("↻  Переподключить Discord", "↻  Reconnect Discord"), lambda: self._run(master._force_reconnect))
        ctk.CTkFrame(box, height=1, fg_color=t["border"]).pack(fill="x", padx=10, pady=5)
        self._btn(box, L("Выход", "Exit"), lambda: self._run(master._quit_app), t["text_muted"])

        self.bind("<FocusOut>", lambda e: self.after(45, self._check_hide))
        self.bind("<Escape>", lambda e: self.hide_menu())

    def _btn(self, p, txt, cmd, col=None, bold=False):
        t = self.app.t
        b = ctk.CTkButton(p, text=txt, anchor="w", height=28, corner_radius=8, fg_color="transparent",
                          hover_color=t["bg_hover"], text_color=col or t["text_main"],
                          font=ui_font(12, bold), command=cmd)
        b.pack(fill="x", padx=8, pady=1)
        return b

    def _run(self, fn):
        self.hide_menu()
        fn()

    def show_at(self, x: int, y: int):
        if self._anim_job:
            try:
                self.after_cancel(self._anim_job)
            except Exception:
                pass
            self._anim_job = None
        self.is_open = True
        self.refresh()
        self.update_idletasks()
        sc = self.app._ov_scale()
        w_px = max(220, int(round(276 * sc)))
        h_px = max(120, int(self.winfo_reqheight()) + int(round(8 * sc)))
        mons = get_all_monitors()
        wl, wt, wr, wb = 0, 0, self.winfo_screenwidth(), self.winfo_screenheight()
        for ml, mt, mr, mb in mons:
            if ml <= x <= mr and mt <= y <= mb:
                wl, wt, wr, wb = ml, mt, mr, mb
                break
        else:
            if mons:
                best = min(mons, key=lambda r: (max(r[0] - x, 0, x - r[2]) ** 2 + max(r[1] - y, 0, y - r[3]) ** 2))
                wl, wt, wr, wb = best
        margin = max(8, int(round(8 * sc)))
        px = min(max(wl + margin, x - w_px // 2), wr - w_px - margin)
        if y - h_px - margin >= wt + margin:
            py = min(y - h_px - margin, wb - h_px - margin)
        else:
            py = min(max(wt + margin, y + margin), wb - h_px - margin)
        slide_dy = max(4, int(round(6 * sc)))
        try:
            self.attributes("-alpha", 0.0)
        except Exception:
            pass
        set_toolwindow_style(self)
        tk.Toplevel.geometry(self, f"{w_px}x{h_px}+{px}+{py + slide_dy}")
        self.deiconify()
        set_toolwindow_style(self)
        self.lift()
        try:
            user32.SetForegroundWindow(user32.GetParent(self.winfo_id()) or self.winfo_id())
        except Exception:
            pass
        self.focus_force()

        steps = 8

        def _step(i: int):
            if not self.is_open:
                self._anim_job = None
                return
            k = min(1.0, i / float(steps))
            e = 1.0 - (1.0 - k) ** 3
            try:
                cy = int(round(py + slide_dy * (1.0 - e)))
                tk.Toplevel.geometry(self, f"{w_px}x{h_px}+{px}+{cy}")
                self.attributes("-alpha", max(0.05, min(1.0, e)))
            except Exception:
                self._anim_job = None
                return
            if i < steps:
                self._anim_job = self.after(14, lambda: _step(i + 1))
            else:
                self._anim_job = None
                try:
                    tk.Toplevel.geometry(self, f"{w_px}x{h_px}+{px}+{py}")
                    self.attributes("-alpha", 1.0)
                except Exception:
                    pass

        _step(1)

    def refresh(self):
        b_txt, b_col = self.app.current_badge
        self.st_lbl.configure(text=f"● {b_txt}", text_color=b_col)
        sess = int(time.time() - self.app._game_session_start) if self.app._game_session_start else 0
        self.tm_lbl.configure(text=L(f"Сессия: {format_duration(sess)}  •  Сегодня: {format_duration(self.app.stats_data.get('today_seconds', 0), True)}", f"Session: {format_duration(sess)}  •  Today: {format_duration(self.app.stats_data.get('today_seconds', 0), True)}"))
        exe_ok = bool(self.app.config_data.get("game_exe_path")) and os.path.exists(self.app.config_data.get("game_exe_path", ""))
        running = bool(self.app._tracked_pid)
        self.launch_b.configure(state="normal" if exe_ok else "disabled")
        self.restart_b.configure(state="normal" if (exe_ok and running) else "disabled")
        self.kill_b.configure(state="normal" if running else "disabled")
        self.pause_b.configure(text=(L("Вернуть активность", "Show Activity") if self.app.paused_mode else L("Скрыть активность", "Hide Activity")))

    def _check_hide(self):
        try:
            f = self.focus_get()
            if f is None or f.winfo_toplevel() != self:
                self.hide_menu()
        except Exception:
            self.hide_menu()

    def hide_menu(self, immediate: bool = False):
        was_open = self.is_open
        self.is_open = False
        if self._anim_job:
            try:
                self.after_cancel(self._anim_job)
            except Exception:
                pass
            self._anim_job = None
        if immediate or not was_open:
            self.withdraw()
            return
        try:
            start_a = float(self.attributes("-alpha"))
        except Exception:
            self.withdraw()
            return
        if start_a <= 0.08:
            self.withdraw()
            return
        steps = 6

        def _fade_out(i: int):
            if self.is_open:
                self._anim_job = None
                return
            k = min(1.0, i / float(steps))
            a = max(0.0, start_a * (1.0 - k * k))
            try:
                if i >= steps or a <= 0.04:
                    self._anim_job = None
                    self.withdraw()
                else:
                    self.attributes("-alpha", a)
                    self._anim_job = self.after(15, lambda: _fade_out(i + 1))
            except Exception:
                self._anim_job = None
                try:
                    self.withdraw()
                except Exception:
                    pass

        _fade_out(1)


class FirstRunDialog(ctk.CTkToplevel):
    def __init__(self, master: "VodkaRPCApp", from_settings: bool = False):
        super().__init__(master)
        self._from_settings = from_settings
        self.withdraw()
        try:
            self.attributes("-alpha", 0.0)
        except Exception:
            pass
        self.app = master
        self._selected_theme = master.config_data.get("theme", "vice_pink")
        self.title(L("Быстрая настройка – VODKA GTA RPC", "Quick Setup – VODKA GTA RPC"))
        self.resizable(False, False)
        self.transient(master)
        self.protocol("WM_DELETE_WINDOW", self._skip)
        self.auto_var = ctk.BooleanVar(value=bool(master.config_data.get("auto_launch_on_start", False)))
        self.fps_var = ctk.BooleanVar(value=bool(master.config_data.get("fps_monitor_enabled", False)))
        self._th_btns: dict[str, ctk.CTkButton] = {}
        cur_cfg_exe = str(master.config_data.get("game_exe_path", "")).strip()
        self._has_existing_launcher = bool(cur_cfg_exe and os.path.exists(cur_cfg_exe))
        self._found_launcher = cur_cfg_exe if self._has_existing_launcher else auto_find_launcher_exe()
        self._picked_launcher = cur_cfg_exe if self._has_existing_launcher else ""
        self._build()
        self._recolor()
        self.bind("<Escape>", lambda _e: self._skip())

        self.update_idletasks()
        try:
            sc = max(0.5, float(self._get_window_scaling()))
        except Exception:
            sc = 1.0
        req_h = int(round(self.winfo_reqheight() / sc))
        self._dw, self._dh = 504, max(448, min(680, req_h + 18))
        self._center_on_master()
        self._follow_bind = master.bind("<Configure>", self._center_on_master, add="+")
        self._apply_window_chrome()
        reveal_toplevel_cloaked(self)
        self.lift()
        try:
            self.grab_set()
        except Exception:
            pass
        self.focus_force()
        self.after(220, self._apply_window_chrome)
        master._fade_in_toplevel(self)

    def _center_on_master(self, _=None):
        try:
            sc = max(0.5, float(self._get_window_scaling()))
            dw_px, dh_px = int(round(self._dw * sc)), int(round(self._dh * sc))
            mx, my = self.app.winfo_x(), self.app.winfo_y()
            mw, mh = self.app.winfo_width(), self.app.winfo_height()
            if mw < 100 or mh < 100:
                mw, mh = int(round(MAIN_W * sc)), int(round(MAIN_H * sc))
            sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
            cx = max(8, min(mx + (mw - dw_px) // 2, sw - dw_px - 8))
            cy = max(8, min(my + (mh - dh_px) // 2, sh - dh_px - 8))
            self.geometry(f"{self._dw}x{self._dh}+{cx}+{cy}")
        except Exception:
            pass

    def destroy(self):
        if getattr(self, "_follow_bind", None):
            try:
                self.app.unbind("<Configure>", self._follow_bind)
            except Exception:
                pass
            self._follow_bind = None
        super().destroy()

    def _apply_window_chrome(self):
        try:
            apply_dwm_style(self, THEMES[self._selected_theme]["bg_main"])
            hwnd = user32.GetParent(self.winfo_id()) or self.winfo_id()
            if self.app._hicon_small:
                user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, self.app._hicon_small)
            if self.app._hicon_big:
                user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, self.app._hicon_big)
        except Exception:
            pass

    def _build(self):
        self._card = ctk.CTkFrame(self, corner_radius=14, border_width=1)
        self._card.pack(fill="both", expand=True, padx=14, pady=14)

        self._title_lbl = ctk.CTkLabel(self._card, text=L("Добро пожаловать в VODKA RPC", 'Welcome to VODKA RPC'), font=ui_font(16, True))
        self._title_lbl.pack(anchor="w", padx=18, pady=(14, 4))
        self._desc_lbl = ctk.CTkLabel(
            self._card,
            text=L("Выбери тему оформления и укажи путь к .exe файлу лаунчера (например, VodkaLauncher.exe) – тогда заработает кнопка «Играть» в шапке и трее. Сама игра отслеживается автоматически по VODKA.exe.", 'Choose a theme and select your launcher .exe (e.g. VodkaLauncher.exe) to enable the Play button in header and tray. The game itself is tracked automatically via VODKA.exe.'),
            font=ui_font(12), wraplength=415, justify="left",
        )
        self._desc_lbl.pack(anchor="w", padx=18, pady=(0, 10))

        self._th_box = ctk.CTkFrame(self._card, corner_radius=10)
        self._th_box.pack(fill="x", padx=18, pady=(0, 10))
        self._th_lbl = ctk.CTkLabel(self._th_box, text=L("Тема оформления", 'Appearance Theme'), font=ui_font(11, True))
        self._th_lbl.pack(anchor="w", padx=12, pady=(8, 4))
        th_row = ctk.CTkFrame(self._th_box, fg_color="transparent")
        th_row.pack(fill="x", padx=10, pady=(0, 6))
        for i, (k, meta) in enumerate(THEMES.items()):
            th_row.columnconfigure(i, weight=1, uniform="ft")
            b = ctk.CTkButton(th_row, text=meta["label"], height=30, corner_radius=8, font=ui_font(11, True),
                              command=lambda key=k: self._pick_theme(key))
            b.grid(row=0, column=i, sticky="ew", padx=3)
            self._th_btns[k] = b
        self._th_note = ctk.CTkLabel(
            self._th_box,
            text=L("При применении новой темы главное окно ненадолго погаснет и вернётся уже в выбранном стиле.", 'When applying a new theme, the main window will briefly fade out and return in the selected style.'),
            font=ui_font(10), wraplength=400, justify="left",
        )
        self._th_note.pack(anchor="w", padx=12, pady=(0, 8))

        self._opt_box = ctk.CTkFrame(self._card, corner_radius=10)
        self._opt_box.pack(fill="x", padx=18, pady=(0, 12))
        self._auto_sw = ctk.CTkSwitch(self._opt_box, text=L("Запускать лаунчер при старте программы", 'Launch game launcher on startup'), variable=self.auto_var, font=ui_font(12, True))
        self._auto_sw.pack(anchor="w", padx=12, pady=(9, 2))
        self._opt_lbl = ctk.CTkLabel(
            self._opt_box,
            text=L("Лаунчер откроется сам вместе с VODKA RPC, а после старта игры окно перейдёт в оверлей или трей.", 'The launcher opens alongside VODKA RPC, and switches to overlay or tray once the game starts.'),
            font=ui_font(10), wraplength=410, justify="left",
        )
        self._opt_lbl.pack(anchor="w", padx=12, pady=(0, 6))

        self._fps_sw = ctk.CTkSwitch(
            self._opt_box, text=L("Показывать FPS и 1% Low в оверлее", 'Show FPS & 1% Low in overlay'), variable=self.fps_var,
            command=self._on_fps_sw, font=ui_font(12, True),
        )
        self._fps_sw.pack(anchor="w", padx=12, pady=(2, 4))

        # Фиксированный контейнер под блок FPS: окно больше никогда не скачет и не рвёт текст
        self._fps_wrap = ctk.CTkFrame(self._opt_box, fg_color="transparent", height=96)
        self._fps_wrap.pack_propagate(False)
        self._fps_wrap.pack(fill="x", padx=12, pady=(0, 8))

        self._fps_off_lbl = ctk.CTkLabel(
            self._fps_wrap,
            text=L("Выключено – нулевая нагрузка на ПК. Включи выше, чтобы видеть FPS и 1% Low через Intel PresentMon.", 'Off – zero PC overhead. Enable above to view FPS & 1% Low via Intel PresentMon.'),
            font=ui_font(10), wraplength=410, justify="left",
        )
        self._fps_extra = ctk.CTkFrame(self._fps_wrap, fg_color="transparent")
        self._fps_lbl = ctk.CTkLabel(
            self._fps_extra,
            text=L("Работает через Intel PresentMon (безопасно для античитов, нужен запуск от админа).", 'Powered by Intel PresentMon (anti-cheat safe, requires Administrator rights).'),
            font=ui_font(10), wraplength=410, justify="left",
        )
        self._fps_lbl.pack(anchor="w", pady=(0, 1))
        self._fps_src_lbl = ctk.CTkLabel(
            self._fps_extra, text=L("Источник (Intel): github.com/GameTechDev/PresentMon", 'Official source (Intel): github.com/GameTechDev/PresentMon'),
            font=ui_font(10), cursor="hand2",
        )
        self._fps_src_lbl.pack(anchor="w", pady=(0, 5))
        self._fps_src_lbl.bind("<Button-1>", lambda _e: webbrowser.open("https://github.com/GameTechDev/PresentMon"))
        fps_act = ctk.CTkFrame(self._fps_extra, fg_color="transparent")
        fps_act.pack(fill="x")
        self._fps_act_btn = ctk.CTkButton(fps_act, text=L("Скачать PresentMon", 'Download PresentMon'), width=164, height=30, corner_radius=8, font=ui_font(11, True), command=self._on_fps_action)
        self._fps_act_btn.pack(side="left", padx=(0, 8))
        self._fps_st_lbl = ctk.CTkLabel(fps_act, text="", font=ui_font(10, True))
        self._fps_st_lbl.pack(side="left")
        self._fps_ready_badge = ctk.CTkLabel(
            self._fps_wrap, text=L("✓ FPS и 1% Low готовы к работе (PresentMon • от админа)", '✓ FPS & 1% Low ready (PresentMon • Admin)'), font=ui_font(11, True),
        )

        self._found_box = None
        if self._found_launcher:
            self._found_box = ctk.CTkFrame(self._card, corner_radius=10)
            self._found_box.pack(fill="x", padx=18, pady=(0, 10))
            short_p = self._fmt_short_path(self._found_launcher)
            lbl_txt = (
                L(f"✓ Лаунчер: {short_p}", f"✓ Launcher: {short_p}")
                if self._has_existing_launcher
                else L(f"✓ Найден: {short_p}", f"✓ Found: {short_p}")
            )
            self._found_lbl = ctk.CTkLabel(self._found_box, text=lbl_txt, font=ui_font(11, True), anchor="w")
            self._found_lbl.pack(side="left", fill="x", expand=True, padx=(12, 8), pady=8)
            self._found_btn = ctk.CTkButton(
                self._found_box,
                text=L("Изменить", "Change") if self._has_existing_launcher else L("Подставить", "Use"),
                width=96, height=26, corner_radius=7, border_width=1 if self._has_existing_launcher else 0,
                font=ui_font(11, True),
                command=self._change_launcher_inline if self._has_existing_launcher else self._use_found_launcher,
            )
            self._found_btn.pack(side="right", padx=(0, 10), pady=6)

        row = ctk.CTkFrame(self._card, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=(0, 14))
        apply_txt = (
            L("Сохранить", "Save") if self._from_settings
            else (L("Применить настройки", "Apply Settings") if self._has_existing_launcher else L("Выбрать .exe и применить", "Pick .exe & Apply"))
        )
        self._choose_btn = ctk.CTkButton(row, text=apply_txt, height=36, font=ui_font(12, True), command=self._choose)
        self._choose_btn.pack(side="left", fill="x", expand=True, padx=(0, 0 if self._from_settings else 8))
        self._skip_btn = None
        if not self._from_settings:
            self._skip_btn = ctk.CTkButton(row, text=L("Применить позже", "Later"), height=36, width=132, border_width=1, font=ui_font(12), command=self._skip)
            self._skip_btn.pack(side="left")
        self._sync_fps_extra(initial=True)

    def _recolor(self):
        t = THEMES[self._selected_theme]
        self.configure(fg_color=t["bg_main"])
        self._card.configure(fg_color=t["bg_card"], border_color=t["border"])
        self._title_lbl.configure(text_color=t["text_main"])
        self._desc_lbl.configure(text_color=t["text_muted"])
        self._th_box.configure(fg_color=t["bg_input"])
        self._th_lbl.configure(text_color=t["text_muted"])
        self._th_note.configure(text_color=t["text_muted"])
        for k, b in self._th_btns.items():
            meta = THEMES[k]
            sel = (k == self._selected_theme)
            b.configure(
                fg_color=meta["accent"] if sel else t["bg_main"],
                hover_color=meta["accent_hover"] if sel else t["bg_hover"],
                border_width=2 if sel else 1, border_color=meta["accent"] if sel else t["border"],
                text_color=meta["accent_text"] if sel else t["text_main"],
            )
        self._opt_box.configure(fg_color=t["bg_input"])
        self._auto_sw.configure(progress_color=t["accent_alt"], text_color=t["text_main"])
        self._opt_lbl.configure(text_color=t["text_muted"])
        self._fps_off_lbl.configure(text_color=t["text_muted"])
        self._fps_lbl.configure(text_color=t["text_muted"])
        self._fps_src_lbl.configure(text_color=t["accent_alt"])
        self._fps_act_btn.configure(fg_color=t["accent_sec"], hover_color=t["accent_sec_hover"], text_color="#ffffff")
        self._fps_ready_badge.configure(text_color=t["green"])
        if self._found_box is not None:
            self._found_box.configure(fg_color=t["bg_input"])
            self._found_lbl.configure(text_color=t["green"])
            if self._has_existing_launcher:
                self._found_btn.configure(fg_color=t["bg_main"], hover_color=t["bg_hover"], border_color=t["border"], text_color=t["text_main"])
            else:
                self._found_btn.configure(fg_color=t["green"], hover_color="#27ae60", text_color="#0b1510")
        self._sync_fps_extra()
        self._choose_btn.configure(fg_color=t["accent"], hover_color=t["accent_hover"], text_color=t["accent_text"])
        if self._skip_btn is not None:
            self._skip_btn.configure(fg_color=t["bg_input"], hover_color=t["bg_hover"], border_color=t["border"], text_color=t["text_main"])

    @staticmethod
    def _fmt_short_path(path: str) -> str:
        norm = path.replace("\\", "/")
        if len(norm) <= 30:
            return norm
        parts = norm.split("/")
        tail = "/".join(parts[-2:]) if len(parts) >= 2 else parts[-1]
        return ("…/" + tail) if len(tail) <= 28 else ("…" + tail[-27:])

    def _change_launcher_inline(self):
        p = filedialog.askopenfilename(
            parent=self,
            title=L("Выбери .exe файл лаунчера", "Select launcher .exe"),
            filetypes=[(L("Исполняемые файлы", "Executables"), "*.exe"), (L("Все", "All files"), "*.*")],
        )
        if p:
            self._picked_launcher = p
            self._found_launcher = p
            self._has_existing_launcher = True
            self._found_lbl.configure(text=L(f"✓ Лаунчер: {self._fmt_short_path(p)}", f"✓ Launcher: {self._fmt_short_path(p)}"))

    def _use_found_launcher(self):
        if not self._found_launcher:
            return
        self._picked_launcher = self._found_launcher
        self._has_existing_launcher = True
        self._found_lbl.configure(text=L(f"✓ Лаунчер: {self._fmt_short_path(self._found_launcher)}", f"✓ Launcher: {self._fmt_short_path(self._found_launcher)}"))
        t = THEMES[self._selected_theme]
        self._found_btn.configure(
            text=L("Изменить", "Change"), border_width=1,
            fg_color=t["bg_main"], hover_color=t["bg_hover"], border_color=t["border"], text_color=t["text_main"],
            command=self._change_launcher_inline,
        )
        self._choose_btn.configure(text=L("Сохранить", "Save") if self._from_settings else L("Применить настройки", "Apply Settings"))

    def _on_fps_sw(self):
        self._sync_fps_extra()
        try:
            self.update_idletasks()
            sc = max(0.5, float(self._get_window_scaling()))
            req_h = int(round(self.winfo_reqheight() / sc))
            self._dh = max(448, min(680, req_h + 18))
            self._center_on_master()
        except Exception:
            pass

    def _sync_fps_extra(self, initial: bool = False):
        t = THEMES[self._selected_theme]
        exe = self.app._fps_mon.refresh_exe()
        adm = is_admin()
        on = bool(self.fps_var.get())
        ready = bool(on and exe and adm)
        self._fps_sw.configure(
            progress_color=t["green"] if ready else t["accent"],
            text_color=t["green"] if ready else t["text_main"],
        )
        for w in (self._fps_off_lbl, self._fps_extra, self._fps_ready_badge):
            if w.winfo_ismapped():
                w.pack_forget()
        if not on:
            self._fps_off_lbl.pack(anchor="w", pady=(4, 0))
            return
        if ready:
            self._fps_ready_badge.pack(anchor="w", pady=(8, 0))
            return
        if not exe:
            self._fps_act_btn.configure(text=L("Скачать PresentMon", 'Download PresentMon'), state="normal")
            if not self._fps_act_btn.winfo_ismapped():
                self._fps_act_btn.pack(side="left", padx=(0, 8))
            self._fps_st_lbl.configure(text=L("Нужен для счётчика FPS", 'Required for FPS counter'), text_color=t["text_muted"])
        elif not adm:
            self._fps_act_btn.configure(text=L("Перезапустить от админа", 'Restart as Admin'), state="normal")
            if not self._fps_act_btn.winfo_ismapped():
                self._fps_act_btn.pack(side="left", padx=(0, 8))
            self._fps_st_lbl.configure(text=L("✓ PresentMon установлен", '✓ PresentMon installed'), text_color=t["green"])
        self._fps_extra.pack(fill="both", expand=True)

    def _on_fps_action(self):
        exe = self.app._fps_mon.refresh_exe()
        if not exe:
            self._fps_act_btn.configure(state="disabled", text=L("Скачиваю...", 'Downloading...'))
            self._fps_st_lbl.configure(text=L("Загрузка с GitHub Intel...", 'Downloading from Intel GitHub...'), text_color=THEMES[self._selected_theme]["text_muted"])

            def _worker():
                ok, info = download_presentmon_exe(get_data_dir())

                def _done():
                    if ok:
                        self.app._log(L("Intel PresentMon скачан при быстрой настройке", 'Intel PresentMon downloaded during quick setup'))
                        self.app._fps_mon.refresh_exe()
                    else:
                        self.app._log(L(f"Ошибка загрузки PresentMon: {info}", f"PresentMon download error: {info}"))
                        webbrowser.open("https://github.com/GameTechDev/PresentMon/releases/latest")
                    if self.winfo_exists():
                        self._sync_fps_extra()
                    self.app._update_fps_status_ui()

                self.app.after(0, _done)

            threading.Thread(target=_worker, daemon=True).start()
        elif not is_admin():
            # Сохраняем выбор, но оставляем first_run_prompted=False, чтобы визард открылся снова после рестарта
            self._save_choice(mark_prompted=False)
            self.destroy()
            self.app._restart_as_admin()

    def _pick_theme(self, key: str):
        if key == self._selected_theme or key not in THEMES:
            return
        self._selected_theme = key
        self._recolor()
        apply_dwm_style(self, THEMES[key]["bg_main"])

    def _save_choice(self, mark_prompted: bool = True):
        val = bool(self.auto_var.get())
        fps_v = bool(self.fps_var.get())
        if mark_prompted:
            self.app.config_data["first_run_prompted"] = True
        self.app.config_data["auto_launch_on_start"] = val
        self.app.config_data["fps_monitor_enabled"] = fps_v
        if self._picked_launcher:
            self.app.config_data["game_exe_path"] = self._picked_launcher
            self.app._set_entry(self.app.game_exe_entry, self._picked_launcher)
            self.app._sync_launch_btns()
        self.app.auto_launch_var.set(val)
        self.app.fps_mon_var.set(fps_v)
        self.app._update_fps_status_ui()
        save_json(CONFIG_PATH, self.app.config_data)
        if self._selected_theme != self.app.config_data.get("theme"):
            self.app._on_theme_chg(self._selected_theme)

    def _choose(self):
        self._save_choice(mark_prompted=True)
        picked = self._picked_launcher
        self.destroy()
        if not picked:
            self.app._browse_game_exe()

    def _skip(self):
        if not self._from_settings:
            self._save_choice()
        self.destroy()


# ==============================================================================
# ГЛАВНОЕ ОКНО ПРИЛОЖЕНИЯ (VODKA RPC v2.15)
# ==============================================================================
class VodkaRPCApp(ctk.CTk):
    def __init__(self):
        global UI_FONT
        super().__init__()
        ctk.set_appearance_mode("dark")
        self._iconbitmap_method_called = True
        UI_FONT = detect_ui_font()

        self.config_data = load_config()
        set_lang(self.config_data.get("lang", "ru"))
        self.stats_data = load_stats()
        self.t = THEMES.get(self.config_data.get("theme", "vice_pink"), THEMES["vice_pink"])

        gp = make_discord_gamepad_icon(14)
        self.shared_icons = {
            "gamepad": ctk.CTkImage(light_image=gp, dark_image=gp, size=(14, 14)),
            "prev": ctk.CTkImage(light_image=make_spotify_ctrl_icon("prev", 14), dark_image=make_spotify_ctrl_icon("prev", 14), size=(14, 14)),
            "next": ctk.CTkImage(light_image=make_spotify_ctrl_icon("next", 14), dark_image=make_spotify_ctrl_icon("next", 14), size=(14, 14)),
            "play": ctk.CTkImage(light_image=make_spotify_ctrl_icon("play", 22), dark_image=make_spotify_ctrl_icon("play", 22), size=(22, 22)),
            "pause": ctk.CTkImage(light_image=make_spotify_ctrl_icon("pause", 22), dark_image=make_spotify_ctrl_icon("pause", 22), size=(22, 22)),
            "ov_prev": ctk.CTkImage(light_image=make_spotify_ctrl_icon("prev", 11), dark_image=make_spotify_ctrl_icon("prev", 11), size=(11, 11)),
            "ov_next": ctk.CTkImage(light_image=make_spotify_ctrl_icon("next", 11), dark_image=make_spotify_ctrl_icon("next", 11), size=(11, 11)),
            "ov_play": ctk.CTkImage(light_image=make_spotify_ctrl_icon("play", 16), dark_image=make_spotify_ctrl_icon("play", 16), size=(16, 16)),
            "ov_pause": ctk.CTkImage(light_image=make_spotify_ctrl_icon("pause", 16), dark_image=make_spotify_ctrl_icon("pause", 16), size=(16, 16)),
        }

        self.stop_event, self.wakeup_event = threading.Event(), threading.Event()
        self.hw_wakeup, self.media_wakeup = threading.Event(), threading.Event()
        self.config_dirty = self.force_reconnect_flag = self.force_test_mode = self.paused_mode = False
        self._gpu_overheat = self._cpu_overheat = self._ram_high_alert = False
        self._bat_alert_level = 0
        self._ov_bat_icon_cache: dict[tuple[int, str, bool], ctk.CTkImage] = {}

        self.status_text = L("Ожидание запуска игры", 'Waiting for game')
        self.current_badge = (L("Ожидание", 'Waiting'), self.t["accent"])
        self._base_status_args = ("idle", L("Ожидание", 'Waiting'), "accent", L("Ожидание запуска игры", 'Waiting for game'))
        self.discord_app_name = None
        self.preset_pil_images: dict[str, Image.Image] = {}
        self.discord_app_icon: Image.Image | None = None
        self.selected_icon_key = self.config_data.get("icon_key", "gta6_vi")

        self.log_entries: list[str] = []
        self.update_info = None
        self._pending_update_tag: str | None = None
        self._window_visible, self._overlay_mode, self._overlay_by_game = True, False, False
        self._saved_full_geom = f"{MAIN_W}x{MAIN_H}"
        self._active_tab_idx, self._tab_relx = 0, 0.0
        self._tab_anim = self._mode_anim = self._ov_size_anim = self._alpha_anim = self._b2_anim_job = self._autosave_job = self._saved_job = self._ui_tick_job = self._mini_dim_job = None
        self._ov_has_music = False
        self._ov_target_size = (OVERLAY_COMPACT_W, OVERLAY_COMPACT_H)
        self._mini_hovered = self._is_iconic = False
        self._vol_applied_pid: int | None = None
        self._alttab_muted = self._alttab_prev_muted = False
        self._ov_vol_until = 0.0
        self._ov_vol_pct: int | None = None
        self._ov_vol_kind: str = "game"
        self._ov_vol_save_job = self._cfg_save_job = None
        self._ov_fs_hidden = False
        self._ov_fs_anim = None
        self._ov_fs_base_pos: tuple[int, int] | None = None
        self._bat_ts = 0.0
        self._bat_cache = None
        self._ov_track_txt = ""
        self._ov_track_raw = ""
        self._ov_track_px = 0
        self._ov_size_sig = None
        self._ov_cached_hw_px = 0
        self._ov_art_img = self._ov_art_id = None
        self._recording_hk: str | None = None
        self._catching_game = self._loading_fields = False
        self._drag_off = (0, 0)
        self._tooltips: list[HoverTooltip] = []
        self._ui_cache: dict = {}

        self._tracked_pid: int | None = None
        self._tracked_name = ""
        self._boosted_pid = self._auto_act_pid = None
        self._launcher_pid: int | None = None
        self._launcher_exe_name = ""
        self._launcher_gone_since: float | None = None
        self._game_session_start = self._rpc_active_start = self._last_stats_tick = None
        self._hicon_big = self._hicon_small = 0
        self._discord_client_name = L("Поиск...", 'Searching...')
        self._discord_ipc_ok = self._music_ipc_ok = False

        self._taskbar = TaskbarTabController()
        self._cpu_meter = Win32CpuMeter()
        self._cpu_temp_mon = CPUTempMonitor()
        self._proc_meter = Win32ProcMeter()
        self._gpu_mon = GPUMonitor()
        self._fps_mon = PresentMonFPSMonitor()
        self._media_mon = SystemMediaMonitor()
        self._cover_resolver = CoverArtResolver()
        self._audio_ctrl = GameAudioController()
        self._media_cmds: list[str] = []
        self._media_lock = threading.Lock()
        self.media_state = {"active": False}
        self.game_vol_state = None
        self._vol_poll_counter = 0
        self.session_peaks = {"cpu": 0.0, "gpu": 0.0, "vram_gb": 0.0, "temp": None, "game_ram_mb": 0.0, "fps_sum": 0, "fps_cnt": 0}
        self.hw_metrics = {
            "cpu_pct": 0.0, "cpu_temp": None, "ram_used_gb": 0.0, "ram_total_gb": 0.0, "ram_pct": 0.0,
            "gpu_available": False, "gpu_pct": 0.0, "gpu_vram_used_mb": 0.0, "gpu_vram_total_mb": 0.0,
            "gpu_temp": None, "fps": None, "fps_1low": None, "game_name": "", "game_pid": None, "game_ram_mb": 0.0, "game_cpu_pct": 0.0, "game_boosted": False, "battery": None,
        }
        self.root_container = self.overlay_container = self.overlay_strip = self.full_dash = self.tray_popup = None

        self.title("VODKA GTA RPC")
        self._restore_main_geometry()
        self.resizable(False, False)
        self.configure(fg_color=self.t["bg_main"])
        self.protocol("WM_DELETE_WINDOW", self.on_window_close)
        self.bind("<Unmap>", self._on_tk_unmap, add="+")
        self.bind("<Map>", self._on_tk_map, add="+")

        self._sync_autostart_path()
        self._build_ui()
        self._load_fields_from_config()
        self._refresh_process_list()
        self._sync_all_dashboards()
        self._render_history_ui()

        hks = {
            2: (int(self.config_data.get("overlay_hotkey_mods", 0)), int(self.config_data.get("overlay_hotkey_vk", 0))),
            3: (int(self.config_data.get("screenshot_hotkey_mods", 0)), int(self.config_data.get("screenshot_hotkey_vk", 0))),
        }
        self.tray_icon = NativeTrayIcon(
            build_tray_icon_set(self.t["tray_idle"]), L("VODKA GTA RPC – Ожидание", "VODKA GTA RPC – Waiting"), hks,
            on_left=lambda: self.after(0, self.show_window),
            on_right=lambda x, y: self.after(0, lambda: self._show_tray_popup(x, y)),
            on_hotkey=lambda hid: self.after(0, lambda: self._on_global_hotkey(hid)),
        )
        self.tray_icon.start()

        workers = [self._rpc_worker, self._hw_worker, self._load_assets_worker, self._cleanup_temp_installers]
        if GITHUB_REPO.strip() and self.config_data.get("auto_check_updates", True):
            workers.append(self._check_update_worker)
        if HAS_SMTC:
            workers.append(self._media_worker)
        for fn in workers:
            threading.Thread(target=fn, daemon=True).start()

        self._log(L(f"VODKA RPC v{APP_VERSION} запущен", f"VODKA RPC v{APP_VERSION} started"))
        if not HAS_SMTC:
            self._log(L(f"SMTC (музыка) недоступен: {_SMTC_ERR or 'winrt не установлен'}", f"SMTC (music) unavailable: {_SMTC_ERR or 'winrt not installed'}"))
        self._schedule_ui_tick(1000)
        self.update_idletasks()
        apply_dwm_style(self, self.t["bg_main"])
        self._apply_sharp_icon()
        self.after(280, self._apply_sharp_icon)
        self.after(3000, trim_working_set)

        if self.config_data.get("start_minimized") or "--minimized" in sys.argv:
            # Даём Tk отрендерить первый тёмный кадр, затем прячем через cloak без SW_HIDE
            self.update()
            self.hide_to_tray()
        elif not self.config_data.get("first_run_prompted") and not self.config_data.get("game_exe_path"):
            self.after(350, lambda: FirstRunDialog(self) if (self._window_visible and not self._overlay_mode) else None)

        if self.config_data.get("auto_launch_on_start") and self.config_data.get("game_exe_path"):
            self.after(650, self._auto_launch_launcher_if_needed)

    def _auto_launch_launcher_if_needed(self):
        if self._tracked_pid is None:
            self._launch_game(from_auto=True)

    def _restore_main_geometry(self):
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        wx, wy = self.config_data.get("win_x"), self.config_data.get("win_y")
        try:
            _sc = max(0.5, float(self._get_window_scaling()))
        except Exception:
            _sc = 1.0
        _mw_px, _mh_px = int(round(MAIN_W * _sc)), int(round(MAIN_H * _sc))
        if isinstance(wx, int) and isinstance(wy, int) and is_rect_on_any_monitor(wx, wy, _mw_px, _mh_px):
            self.geometry(f"{MAIN_W}x{MAIN_H}+{wx}+{wy}")
        else:
            cx = max(0, (sw - _mw_px) // 2)
            cy = max(0, (sh - _mh_px) // 2 - 16)
            self.geometry(f"{MAIN_W}x{MAIN_H}+{cx}+{cy}")

    def _schedule_save_config(self, delay_ms: int = 350):
        if self._cfg_save_job:
            try:
                self.after_cancel(self._cfg_save_job)
            except Exception:
                pass
        self._cfg_save_job = self.after(delay_ms, self._flush_save_config)

    def _flush_save_config(self):
        if self._cfg_save_job:
            try:
                self.after_cancel(self._cfg_save_job)
            except Exception:
                pass
            self._cfg_save_job = None
        save_json(CONFIG_PATH, self.config_data)

    def _ov_idle_alpha(self) -> float:
        try:
            pct = int(self.config_data.get("overlay_opacity", 75))
        except Exception:
            pct = 75
        return max(0.35, min(1.0, pct / 100.0))

    def _save_main_position(self):
        if not self._overlay_mode and self._window_visible:
            try:
                self.config_data["win_x"], self.config_data["win_y"] = int(self.winfo_x()), int(self.winfo_y())
                self._schedule_save_config(250)
            except Exception:
                pass

    def _show_tray_popup(self, x, y):
        if self.tray_popup is None:
            self.tray_popup = TrayPopupMenu(self)
        self.tray_popup.show_at(x, y)

    def _ensure_hicons(self):
        if self._hicon_big:
            return
        ico, png = get_resource_path("icon.ico"), get_resource_path("icon.png")
        try:
            if ico:
                self._hicon_big = user32.LoadImageW(None, ico, IMAGE_ICON, 64, 64, LR_LOADFROMFILE)
                self._hicon_small = user32.LoadImageW(None, ico, IMAGE_ICON, 24, 24, LR_LOADFROMFILE)
            elif png:
                with Image.open(png) as raw:
                    im = raw.convert("RGBA")
                    self._hicon_big, self._hicon_small = pil_to_hicon(im, 64), pil_to_hicon(im, 24)
        except Exception:
            pass

    def _apply_window_icon(self, win):
        self._ensure_hicons()
        try:
            ico = get_resource_path("icon.ico")
            if ico:
                try:
                    win.iconbitmap(ico)
                except Exception:
                    pass
            hwnd = user32.GetParent(win.winfo_id()) or win.winfo_id()
            if self._hicon_big:
                user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, self._hicon_big)
            if self._hicon_small:
                user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, self._hicon_small)
        except Exception:
            pass

    def _apply_sharp_icon(self):
        self._apply_window_icon(self)

    def _active_dashes(self) -> list[DashboardPanel]:
        return [self.full_dash] if (not self._overlay_mode and self.full_dash) else []

    def _ui_chg(self, k, v) -> bool:
        if self._ui_cache.get(k) == v:
            return False
        self._ui_cache[k] = v
        return True

    def _clear_tooltips(self):
        for tip in self._tooltips:
            tip._hide()
        self._tooltips.clear()
        if self.full_dash:
            self.full_dash.cleanup_tooltips()

    # ==================== ПОСТРОЕНИЕ UI ====================
    def _build_ui(self):
        t = self.t
        if self._tab_anim:
            self.after_cancel(self._tab_anim)
            self._tab_anim = None
        if getattr(self, "_settings_sub_anim", None):
            try:
                self.after_cancel(self._settings_sub_anim)
            except Exception:
                pass
            self._settings_sub_anim = None
        self._clear_tooltips()
        self._ui_cache.clear()
        for w in (self.root_container, self.overlay_container):
            if w:
                w.destroy()
        self.root_container = self.overlay_container = self.overlay_strip = self.full_dash = None

        self.configure(fg_color=t["bg_main"])
        self.root_container = ctk.CTkFrame(self, fg_color=t["bg_main"], corner_radius=0)
        if not self._overlay_mode:
            self.root_container.pack(fill="both", expand=True)

        # Шапка
        head = ctk.CTkFrame(self.root_container, fg_color=t["bg_card"], corner_radius=13, border_width=1, border_color=t["border"])
        head.pack(side="top", fill="x", padx=14, pady=(10, 6))
        lh = ctk.CTkFrame(head, fg_color="transparent")
        lh.pack(side="left", padx=12, pady=8)
        ic = load_base_icon(36)
        if ic:
            self._head_img = ctk.CTkImage(light_image=ic, dark_image=ic, size=(36, 36))
            ctk.CTkLabel(lh, text="", image=self._head_img).pack(side="left", padx=(0, 10))
        tb = ctk.CTkFrame(lh, fg_color="transparent")
        tb.pack(side="left")
        ctk.CTkLabel(tb, text="VODKA GTA RPC", font=ui_font(16, True), text_color=t["text_main"]).pack(anchor="w")
        ver_lbl = ctk.CTkLabel(tb, text=f"Discord Rich Presence & Monitor  •  v{APP_VERSION}", font=ui_font(11), text_color=t["text_muted"], cursor="hand2")
        ver_lbl.pack(anchor="w")
        ver_lbl.bind("<Button-1>", lambda _e: self._show_changelog_dialog())
        self._tooltips.append(HoverTooltip(ver_lbl, lambda: L(f"v{APP_VERSION} ({APP_BUILD_DATE}) – нажми, чтобы открыть список изменений", f"v{APP_VERSION} ({APP_BUILD_DATE}) – click to view changelog")))

        self.right_head = ctk.CTkFrame(head, fg_color="transparent")
        self.right_head.pack(side="right", padx=12, pady=8)
        if self.update_info:
            self._add_update_btn(*self.update_info)

        self.launch_btn = ctk.CTkButton(self.right_head, text=L("▶ Играть", "▶ Play"), width=92, height=29, font=ui_font(12, True),
                                        fg_color=t["accent_sec"], hover_color=t["accent_sec_hover"], text_color="#ffffff", command=self._on_header_launch_click)
        self.launch_btn.pack(side="left", padx=(0, 6))
        self._tooltips.append(HoverTooltip(self.launch_btn, self._get_launch_tip))

        ov_btn = ctk.CTkButton(self.right_head, text=L("Оверлей", "Overlay"), width=74, height=29, font=ui_font(11, True),
                               fg_color=t["bg_input"], hover_color=t["bg_hover"], border_width=1, border_color=t["border"],
                               text_color=t["text_main"], command=self._enter_overlay)
        ov_btn.pack(side="left", padx=(0, 6))
        self._tooltips.append(HoverTooltip(ov_btn, lambda: L("Компактный дашборд-оверлей со статусом, музыкой и CPU/RAM/GPU", "Compact in-game overlay with status, music & CPU/RAM/GPU")))

        tr_btn = ctk.CTkButton(self.right_head, text=L("В трей", "Tray"), width=64, height=29, font=ui_font(11, True),
                               fg_color=t["bg_input"], hover_color=t["bg_hover"], border_width=1, border_color=t["border"],
                               text_color=t["text_main"], command=self.hide_to_tray)
        tr_btn.pack(side="left", padx=(0, 8))
        self._tooltips.append(HoverTooltip(tr_btn, lambda: L("Свернуть в трей – программа продолжит работать в фоне", "Minimize to tray – continues running in background")))

        bt, bc = self.current_badge
        self.status_badge = ctk.CTkLabel(self.right_head, text=f"● {bt}", font=ui_font(12, True),
                                         fg_color=t["bg_input"], text_color=bc, corner_radius=20, padx=12, pady=4)
        self.status_badge.pack(side="left")
        self.reconnect_rpc_btn = ctk.CTkButton(
            self.right_head, text="↻", width=28, height=28, corner_radius=14,
            fg_color="#331922", hover_color=t["accent"], border_width=1, border_color=t["red"],
            text_color="#ff8a84", font=ui_font(13, True), command=self._reconnect_rpc_now,
        )
        self._tooltips.append(HoverTooltip(self.reconnect_rpc_btn, lambda: L("Переподключить Discord RPC без перезапуска программы", "Reconnect Discord RPC without restarting the app")))
        base_st = getattr(self, "_base_status_args", None)
        if base_st and base_st[2] == "red" and base_st[1] in ("Нет Discord", "No Discord", "Ошибка RPC", "RPC Error"):
            self.reconnect_rpc_btn.pack(side="left", padx=(4, 0))

        # Нижняя панель
        foot = ctk.CTkFrame(self.root_container, fg_color="transparent")
        foot.pack(side="bottom", fill="x", padx=14, pady=(4, 8))
        self.test_var = ctk.BooleanVar(value=self.force_test_mode)
        ctk.CTkSwitch(foot, text=L("Тест RPC", 'Test RPC'), variable=self.test_var, command=self._on_toggle_test,
                      progress_color=t["accent_alt"], button_color=t["text_main"], text_color=t["text_main"],
                      font=ui_font(12, True), width=96).pack(side="left", padx=(2, 14))
        self.pause_var = ctk.BooleanVar(value=self.paused_mode)
        self.pause_sw = ctk.CTkSwitch(foot, text=L("Скрыть активность", 'Hide Activity'), variable=self.pause_var, command=self._on_toggle_pause,
                                      progress_color=t["yellow"], button_color=t["text_main"], text_color=t["text_main"],
                                      font=ui_font(12, True))
        self.pause_sw.pack(side="left", padx=(0, 12))
        self.saved_badge = ctk.CTkLabel(foot, text="", font=ui_font(11, True), text_color=t["green"])
        self.saved_badge.pack(side="right", padx=(0, 4))

        # Двухколоночное тело
        body = ctk.CTkFrame(self.root_container, fg_color="transparent")
        body.pack(side="top", fill="both", expand=True, padx=14, pady=(0, 2))
        body.columnconfigure(0, weight=55, uniform="cols")
        body.columnconfigure(1, weight=45, uniform="cols")
        body.rowconfigure(0, weight=1)

        left = ctk.CTkFrame(body, fg_color=t["bg_card"], corner_radius=13, border_width=1, border_color=t["border"])
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        self._build_tabs(left)

        self.full_dash = DashboardPanel(body, self)
        self.full_dash.grid(row=0, column=1, sticky="nsew", padx=(7, 0))

    def _build_tabs(self, parent):
        t = self.t
        titles = [L("Статус RPC", "RPC Status"), L("Игра", "Game"), L("Настройки", "Settings"), L("Инфо и логи", "Info & Logs")]
        wrap = ctk.CTkFrame(parent, fg_color="transparent")
        wrap.pack(fill="x", padx=10, pady=(8, 4))
        row = ctk.CTkFrame(wrap, fg_color=t["bg_input"], corner_radius=10)
        row.pack(fill="x")
        for i in range(4):
            row.columnconfigure(i, weight=1, uniform="tb")

        self.tab_btns = []
        for i, title in enumerate(titles):
            b = ctk.CTkButton(row, text=title, height=30, corner_radius=8, fg_color="transparent",
                              hover_color=t["bg_hover"], text_color=t["text_muted"], font=ui_font(12, True),
                              command=lambda idx=i: self._select_tab(idx, True))
            b.grid(row=0, column=i, sticky="ew", padx=3, pady=3)
            self.tab_btns.append(b)

        track = ctk.CTkFrame(wrap, height=3, fg_color=t["border"], corner_radius=2)
        track.pack(fill="x", pady=(4, 0))
        track.pack_propagate(False)
        self.tab_ind = ctk.CTkFrame(track, height=3, fg_color=t["accent"], corner_radius=2)
        self._tab_relx = self._active_tab_idx * 0.25
        self.tab_ind.place(relx=self._tab_relx, rely=0.0, relwidth=0.25, relheight=1.0)

        host = ctk.CTkFrame(parent, fg_color="transparent")
        host.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        self.tab_frames = [ctk.CTkFrame(host, fg_color=t["bg_card"], corner_radius=0) for _ in titles]
        for i, f in enumerate(self.tab_frames):
            f.place(relx=0.0 if i == self._active_tab_idx else 1.5, rely=0.0, relwidth=1.0, relheight=1.0)

        self._build_rpc_tab(self.tab_frames[0])
        self._build_game_tab(self.tab_frames[1])
        self._build_settings_tab(self.tab_frames[2])
        self._build_history_tab(self.tab_frames[3])
        self._select_tab(self._active_tab_idx, False)

    def _select_tab(self, idx: int, animate: bool = True):
        t = self.t
        if self._recording_hk:
            self._cancel_hk_rec()
        prev_idx = self._active_tab_idx
        self._active_tab_idx = idx
        for i, b in enumerate(self.tab_btns):
            b.configure(fg_color=t["accent"] if i == idx else "transparent",
                        hover_color=t["accent_hover"] if i == idx else t["bg_hover"],
                        text_color=t["accent_text"] if i == idx else t["text_muted"])
        target = idx * 0.25
        if self._tab_anim:
            self.after_cancel(self._tab_anim)
            self._tab_anim = None
        if not animate or prev_idx == idx:
            self._tab_relx = target
            self.tab_ind.place(relx=target, rely=0.0, relwidth=0.25, relheight=1.0)
            for i, f in enumerate(self.tab_frames):
                f.place(relx=0.0 if i == idx else 1.5, rely=0.0, relwidth=1.0, relheight=1.0)
            self.tab_frames[idx].tkraise()
            return

        if idx == 0:
            self._update_music_status_label()
        skip_slide = False
        in_frame = self.tab_frames[idx]
        if skip_slide:
            in_frame.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
            in_frame.tkraise()
            for j, f in enumerate(self.tab_frames):
                if j != idx:
                    f.place(relx=1.5, rely=0.0, relwidth=1.0, relheight=1.0)
            slide_offset = 0.0
        else:
            direction = 1.0 if idx > prev_idx else -1.0
            slide_offset = 0.055 * direction
            in_frame.place(relx=slide_offset, rely=0.0, relwidth=1.0, relheight=1.0)
            in_frame.tkraise()
        start, steps = self._tab_relx, 10 if skip_slide else 12

        def _step(i):
            e = 1.0 - (1.0 - i / steps) ** 4
            cur = start + (target - start) * e
            self._tab_relx = cur
            try:
                self.tab_ind.place(relx=cur, rely=0.0, relwidth=0.25, relheight=1.0)
                if not skip_slide:
                    in_frame.place(relx=slide_offset * (1.0 - e), rely=0.0, relwidth=1.0, relheight=1.0)
                if i >= steps:
                    if not skip_slide:
                        for j, f in enumerate(self.tab_frames):
                            if j != idx:
                                f.place(relx=1.5, rely=0.0, relwidth=1.0, relheight=1.0)
                    self._tab_anim = None
                    return
            except Exception:
                self._tab_anim = None
                return
            self._tab_anim = self.after(10, lambda: _step(i + 1))

        _step(1)

    def _make_entry(self, parent, ph: str) -> ctk.CTkEntry:
        t = self.t
        return ctk.CTkEntry(parent, placeholder_text=ph, height=30, fg_color=t["bg_input"],
                            border_color=t["border"], text_color=t["text_main"],
                            placeholder_text_color=t["placeholder"], font=ui_font(12))

    @staticmethod
    def _set_entry(entry: ctk.CTkEntry, val: str):
        if not val:
            if entry.get():
                entry.delete(0, "end")
                try:
                    entry._activate_placeholder()
                except Exception:
                    pass
            return
        entry.delete(0, "end")
        entry.insert(0, val)

    def _make_pill_selector(self, parent, options: dict, current: str, on_pick, btn_w: int = 84) -> dict[str, ctk.CTkButton]:
        t = self.t
        pill = ctk.CTkFrame(parent, fg_color=t["bg_main"], corner_radius=8)
        pill.pack(side="right")
        btns = {}
        for k, lbl in options.items():
            cur = k == current
            b = ctk.CTkButton(pill, text=lbl, width=btn_w, height=24, corner_radius=6,
                              fg_color=t["accent"] if cur else "transparent",
                              hover_color=t["accent_hover"] if cur else t["bg_hover"],
                              text_color=t["accent_text"] if cur else t["text_main"],
                              font=ui_font(10, True), command=lambda key=k: on_pick(key))
            b.pack(side="left", padx=2, pady=2)
            btns[k] = b
        return btns

    def _update_pill_styles(self, btns: dict[str, ctk.CTkButton], active_key: str):
        t = self.t
        for k, b in btns.items():
            cur = k == active_key
            b.configure(fg_color=t["accent"] if cur else "transparent",
                        hover_color=t["accent_hover"] if cur else t["bg_hover"],
                        text_color=t["accent_text"] if cur else t["text_main"])

    # --- Вкладка 1: Статус RPC ---
    def _build_rpc_tab(self, parent):
        t = self.t
        ctk.CTkLabel(parent, text=L("Иконка в Discord", 'Discord Icon'), font=ui_font(12, True)).pack(anchor="w", padx=8, pady=(2, 3))
        prow = ctk.CTkFrame(parent, fg_color="transparent")
        prow.pack(fill="x", padx=8, pady=(0, 6))
        for i in range(len(ICON_PRESETS)):
            prow.columnconfigure(i, weight=1, uniform="ic")

        self.icon_cards, self._preset_imgs = {}, {}
        for i, pr in enumerate(ICON_PRESETS):
            b = ctk.CTkButton(prow, text=_icon_title(pr), compound="top", height=66, corner_radius=11,
                              fg_color=t["bg_input"], hover_color=t["bg_hover"], border_width=2, border_color=t["border"],
                              text_color=t["text_main"], font=ui_font(11, True),
                              command=lambda k=pr["key"]: self._select_icon(k))
            b.grid(row=0, column=i, sticky="ew", padx=(0, 4) if i == 0 else ((4, 0) if i == 2 else (2, 2)))
            self.icon_cards[pr["key"]] = b

        ctk.CTkLabel(parent, text=L("Верхняя строка (опционально)", 'Top line (optional)'), font=ui_font(12, True)).pack(anchor="w", padx=8)
        self.details_entry = self._make_entry(parent, L("Например: Сюжетная кампания или Свободный режим", 'e.g., Story Mode or Free Roam'))
        self.details_entry.pack(fill="x", padx=8, pady=(2, 5))
        self.details_entry.bind("<KeyRelease>", self._on_text_edit)

        ctk.CTkLabel(parent, text=L("Нижняя строка (опционально)", 'Bottom line (optional)'), font=ui_font(12, True)).pack(anchor="w", padx=8)
        self.state_entry = self._make_entry(parent, L("Например: Играет на геймпаде или 1440p • Ultra", 'e.g., Playing on controller or 1440p • Ultra'))
        self.state_entry.pack(fill="x", padx=8, pady=(2, 6))
        self.state_entry.bind("<KeyRelease>", self._on_text_edit)

        bc = ctk.CTkFrame(parent, fg_color=t["bg_input"], corner_radius=10)
        bc.pack(fill="x", padx=8, pady=(0, 5))
        self.btn_en_var = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(bc, text=L("Кнопка в профиле", 'Profile button'), variable=self.btn_en_var, command=self._on_btn_toggle,
                      progress_color=t["accent_alt"], font=ui_font(12, True)).pack(side="left", padx=(10, 4), pady=6)
        self.btn2_toggle = ctk.CTkButton(bc, text=L("+ 2-я", '+ 2nd'), width=48, height=22, corner_radius=6, fg_color=t["bg_main"],
                                         hover_color=t["bg_hover"], text_color=t["text_muted"], font=ui_font(10, True),
                                         command=self._toggle_btn2)
        self.btn2_toggle.pack(side="right", padx=(0, 8))

        bg1 = ctk.CTkFrame(parent, fg_color="transparent")
        bg1.pack(fill="x", padx=8, pady=(0, 4))
        bg1.columnconfigure(0, weight=1)
        bg1.columnconfigure(1, weight=2)
        ctk.CTkLabel(bg1, text=L("Текст кнопки", 'Button text'), font=ui_font(11, True)).grid(row=0, column=0, sticky="w", padx=(0, 6))
        ctk.CTkLabel(bg1, text=L("Ссылка (https://...)", 'Link (https://...)'), font=ui_font(11, True)).grid(row=0, column=1, sticky="w", padx=(6, 0))
        self.btn1_lbl = self._make_entry(bg1, L("Например: Смотреть стрим", 'e.g., Watch Stream'))
        self.btn1_lbl.grid(row=1, column=0, sticky="ew", padx=(0, 6), pady=(2, 0))
        self.btn1_lbl.bind("<KeyRelease>", self._on_text_edit)
        self.btn1_lbl.bind("<FocusOut>", self._on_text_edit)
        self.btn1_lbl.bind("<<Paste>>", lambda _e: self.after(1, self._on_text_edit))
        self.btn1_url = self._make_entry(bg1, "https://twitch.tv/...")
        self.btn1_url.grid(row=1, column=1, sticky="ew", padx=(6, 0), pady=(2, 0))
        self.btn1_url.bind("<KeyRelease>", self._on_text_edit)
        self.btn1_url.bind("<FocusOut>", self._on_text_edit)
        self.btn1_url.bind("<<Paste>>", lambda _e: self.after(1, self._on_text_edit))

        self.btn2_wrap = tk.Frame(parent, bg=t["bg_card"], highlightthickness=0, bd=0, height=0)
        self.btn2_wrap.pack_propagate(False)
        self.btn2_frame = ctk.CTkFrame(self.btn2_wrap, fg_color=t["bg_card"], corner_radius=0)
        self.btn2_frame.pack(fill="x", expand=False, pady=(2, 0))
        self.btn2_frame.columnconfigure(0, weight=1)
        self.btn2_frame.columnconfigure(1, weight=2)
        self.btn2_lbl = self._make_entry(self.btn2_frame, L("2-я кнопка (напр. Telegram)", '2nd button (e.g., Telegram)'))
        self.btn2_lbl.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.btn2_lbl.bind("<KeyRelease>", self._on_text_edit)
        self.btn2_lbl.bind("<FocusOut>", self._on_text_edit)
        self.btn2_lbl.bind("<<Paste>>", lambda _e: self.after(1, self._on_text_edit))
        self.btn2_url = self._make_entry(self.btn2_frame, "https://t.me/...")
        self.btn2_url.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        self.btn2_url.bind("<KeyRelease>", self._on_text_edit)
        self.btn2_url.bind("<FocusOut>", self._on_text_edit)
        self.btn2_url.bind("<<Paste>>", lambda _e: self.after(1, self._on_text_edit))

        # Растягивается ровно до низа вкладки, статус прибит к низу карточки
        self.music_rpc_card = ctk.CTkFrame(parent, fg_color=t["bg_input"], corner_radius=11)
        self.music_rpc_card.pack(fill="both", expand=True, padx=8, pady=(6, 4))

        mr_top = ctk.CTkFrame(self.music_rpc_card, fg_color="transparent")
        mr_top.pack(side="top", fill="x", padx=12, pady=(10, 4))
        self.music_rpc_var = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(mr_top, text=L("Музыка в Discord RPC", 'Music in Discord RPC'), variable=self.music_rpc_var,
                      command=self._on_music_rpc_toggle, progress_color=t["accent_alt"],
                      font=ui_font(12, True)).pack(side="left")

        ctk.CTkLabel(
            self.music_rpc_card,
            text=L("Я.Музыка, SoundCloud, VK, YouTube Music, браузеры и локальные плееры – уходят в Discord во время игры или Теста RPC. Spotify показывается в программе автоматически.", 'Yandex Music, SoundCloud, VK, YouTube Music, browsers & local players are sent to Discord while playing or in Test RPC. Overlay always shows music even when this is off.'),
            font=ui_font(11), text_color="#cfd4df", wraplength=445, justify="left",
        ).pack(side="top", anchor="w", padx=12, pady=(2, 6))

        st_bar = ctk.CTkFrame(self.music_rpc_card, fg_color=t["bg_main"], corner_radius=8)
        st_bar.pack(side="bottom", fill="x", padx=12, pady=(4, 10))
        self.music_rpc_status_lbl = ctk.CTkLabel(
            st_bar, text=L("Статус: выключено", 'Status: off'), font=ui_font(11), text_color=t["text_muted"], anchor="w"
        )
        self.music_rpc_status_lbl.pack(fill="x", padx=10, pady=6)

    # --- Вкладка 2: Игра ---
    def _build_game_tab(self, parent):
        t = self.t
        ctk.CTkLabel(parent, text=L("Путь к .exe лаунчера (для кнопки «Играть» в шапке и трее)", 'Launcher .exe path (for Play button in header & tray)'),
                     font=ui_font(12, True)).pack(anchor="w", padx=8, pady=(6, 2))
        er = ctk.CTkFrame(parent, fg_color="transparent")
        er.pack(fill="x", padx=8, pady=(0, 10))
        self.game_exe_entry = self._make_entry(er, L("Например: D:\\Games\\VODKA\\VodkaLauncher.exe", 'e.g., D:\\Games\\VODKA\\VodkaLauncher.exe'))
        self.game_exe_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.game_exe_entry.bind("<KeyRelease>", self._on_text_edit)
        ctk.CTkButton(er, text=L("Обзор...", 'Browse...'), width=72, height=30, fg_color=t["bg_input"], hover_color=t["bg_hover"],
                      border_width=1, border_color=t["border"], text_color=t["text_main"], font=ui_font(11), command=self._browse_game_exe).pack(side="left", padx=(0, 6))
        self.open_dir_btn = ctk.CTkButton(er, text=L("Папка", 'Folder'), width=60, height=30, fg_color=t["bg_input"], hover_color=t["bg_hover"],
                                          border_width=1, border_color=t["border"], text_color=t["text_main"], font=ui_font(11), command=self._open_game_folder)
        self.open_dir_btn.pack(side="left")
        self._tooltips.append(HoverTooltip(self.open_dir_btn, lambda: L("Открыть папку с выбранным .exe в Проводнике", "Open the folder of the selected .exe in Explorer")))

        pr_hdr = ctk.CTkFrame(parent, fg_color="transparent")
        pr_hdr.pack(fill="x", padx=8, pady=(2, 2))
        ctk.CTkLabel(pr_hdr, text=L("Отслеживаемые процессы игры (.exe через запятую)", 'Tracked game processes (.exe comma-separated)'), font=ui_font(12, True)).pack(side="left")

        self.procs_entry = self._make_entry(parent, "VODKA.exe, GTA6.exe, LarpCity.exe")
        self.procs_entry.pack(fill="x", padx=8, pady=(0, 10))
        self.procs_entry.bind("<KeyRelease>", self._on_text_edit)

        pc = ctk.CTkFrame(parent, fg_color=t["bg_input"], corner_radius=12)
        pc.pack(fill="x", padx=8, pady=(2, 12))
        ph = ctk.CTkFrame(pc, fg_color="transparent")
        ph.pack(fill="x", padx=14, pady=(12, 4))
        ctk.CTkLabel(ph, text=L("Автоопределение процесса", 'Auto-detect process'), font=ui_font(13, True), text_color=t["accent_alt"]).pack(side="left")
        self.catch_btn = ctk.CTkButton(ph, text=L("Поймать игру (5 сек)", 'Catch Game (5s)'), width=164, height=28, font=ui_font(11, True),
                                       fg_color=t["accent_sec"], hover_color=t["accent_sec_hover"], text_color="#ffffff", command=self._start_catch)
        self.catch_btn.pack(side="right")
        self._tooltips.append(HoverTooltip(self.catch_btn, lambda: L("Нажми и разверни игру – через 5 секунд программа сама подхватит её процесс", 'Click and focus the game – after 5 seconds its process will be added automatically')))
        ctk.CTkLabel(
            pc,
            text=L("Если игра не подхватилась сама, нажми «Поймать игру» и разверни окно игры — или выбери процесс из списка ниже.", "If the game isn't detected automatically, click Catch Game and focus the game window, or pick it from the list below."),
            font=ui_font(10), text_color=t["text_muted"], wraplength=430, justify="left", anchor="w",
        ).pack(anchor="w", padx=14, pady=(0, 8))

        pr = ctk.CTkFrame(pc, fg_color="transparent")
        pr.pack(fill="x", padx=14, pady=(0, 14))
        self.proc_combo = ctk.CTkComboBox(pr, height=32, values=[L("Нажми «Обновить»", 'Click Refresh')], fg_color=t["bg_main"], border_color=t["border"],
                                          button_color=t["accent_sec"], dropdown_fg_color=t["bg_card"], font=ui_font(11))
        self.proc_combo.pack(side="left", fill="x", expand=True, padx=(0, 6))
        ctk.CTkButton(pr, text=L("+ Добавить", '+ Add'), width=96, height=32, fg_color=t["accent"], hover_color=t["accent_hover"],
                      text_color=t["accent_text"], font=ui_font(11, True), command=self._add_proc).pack(side="left", padx=(0, 6))
        ctk.CTkButton(pr, text="↻", width=36, height=32, fg_color=t["bg_card"], hover_color=t["bg_hover"],
                      text_color=t["text_main"], command=self._refresh_process_list).pack(side="left")

        cc = ctk.CTkFrame(parent, fg_color=t["bg_input"], corner_radius=12)
        cc.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.boost_var = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(cc, text=L("Game Boost: авто-приоритет игры (Выше среднего)", 'Game Boost: auto Above Normal game priority'), variable=self.boost_var,
                      command=self._on_instant_chg, progress_color=t["accent_alt"], font=ui_font(13, True)).pack(anchor="w", padx=14, pady=(14, 4))
        ctk.CTkLabel(
            cc,
            text=L("Автоматически повышает приоритет процесса игры в Windows для более ровного времени кадра и меньших микрофризов.", "Automatically elevates the game process priority in Windows for steadier frametimes and fewer micro-stutters."),
            font=ui_font(10), text_color=t["text_muted"], wraplength=430, justify="left", anchor="w",
        ).pack(anchor="w", padx=14, pady=(0, 10))
        self.game_state_lbl = ctk.CTkLabel(cc, text=L("Статус процесса: не запущен", 'Process status: not running'), font=ui_font(12, True), text_color=t["text_muted"])
        self.game_state_lbl.pack(anchor="w", padx=14, pady=(0, 14))
        cb = ctk.CTkFrame(cc, fg_color="transparent")
        cb.pack(side="bottom", fill="x", padx=14, pady=(0, 14))
        self.restart_btn = ctk.CTkButton(cb, text=L("↻ Перезапуск", '↻ Restart'), height=38, fg_color=t["bg_card"], hover_color=t["bg_hover"],
                                         text_color=t["text_main"], font=ui_font(12, True), state="disabled", command=self._restart_game)
        self.restart_btn.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self._tooltips.append(HoverTooltip(self.restart_btn, lambda: L("Принудительно закрывает зависшую игру и сразу запускает лаунчер заново", 'Force-closes a frozen game and immediately relaunches the launcher')))

        self.kill_btn = ctk.CTkButton(cb, text=L("✕ Завершить", '✕ Kill'), height=38, fg_color="#3b1d26", hover_color=t["red"],
                                      text_color="#ff8a84", font=ui_font(12, True), state="disabled", command=self._kill_game)
        self.kill_btn.pack(side="left", fill="x", expand=True, padx=(6, 0))

    # --- Вкладка 3: Настройки (2 компактные подвкладки без прокрутки с плавной анимацией) ---
    def _select_settings_subtab(self, idx: int, animate: bool = True):
        t = self.t
        prev_idx = getattr(self, "_settings_sub_idx", 0)
        self._settings_sub_idx = idx
        for i, b in enumerate(self.settings_sub_btns):
            sel = (i == idx)
            b.configure(
                fg_color=t["accent"] if sel else "transparent",
                hover_color=t["accent_hover"] if sel else t["bg_hover"],
                text_color=t["accent_text"] if sel else t["text_muted"],
            )
        target = idx * 0.5
        if getattr(self, "_settings_sub_anim", None):
            try:
                self.after_cancel(self._settings_sub_anim)
            except Exception:
                pass
            self._settings_sub_anim = None

        if not animate or prev_idx == idx:
            self._settings_sub_relx = target
            self.settings_sub_ind.place(relx=target, rely=0.0, relwidth=0.5, relheight=1.0)
            for i, f in enumerate(self.settings_sub_frames):
                f.place(relx=0.0 if i == idx else 1.5, rely=0.0, relwidth=1.0, relheight=1.0)
            self.settings_sub_frames[idx].tkraise()
            return

        direction = 1.0 if idx > prev_idx else -1.0
        slide_offset = 0.055 * direction
        in_frame = self.settings_sub_frames[idx]
        in_frame.place(relx=slide_offset, rely=0.0, relwidth=1.0, relheight=1.0)
        in_frame.tkraise()
        start = getattr(self, "_settings_sub_relx", prev_idx * 0.5)
        steps = 10

        def _step(i: int):
            e = 1.0 - (1.0 - i / steps) ** 4
            cur = start + (target - start) * e
            self._settings_sub_relx = cur
            try:
                self.settings_sub_ind.place(relx=cur, rely=0.0, relwidth=0.5, relheight=1.0)
                in_frame.place(relx=slide_offset * (1.0 - e), rely=0.0, relwidth=1.0, relheight=1.0)
                if i >= steps:
                    for j, f in enumerate(self.settings_sub_frames):
                        if j != idx:
                            f.place(relx=1.5, rely=0.0, relwidth=1.0, relheight=1.0)
                    self._settings_sub_anim = None
                    return
            except Exception:
                self._settings_sub_anim = None
                return
            self._settings_sub_anim = self.after(10, lambda: _step(i + 1))

        _step(1)

    def _build_settings_tab(self, parent):
        t = self.t
        sub_wrap = ctk.CTkFrame(parent, fg_color="transparent")
        sub_wrap.pack(fill="x", padx=8, pady=(4, 5))
        sub_bar = ctk.CTkFrame(sub_wrap, fg_color=t["bg_main"], corner_radius=9, height=32, border_width=1, border_color=t["border"])
        sub_bar.pack(fill="x")
        sub_bar.pack_propagate(False)
        self.settings_sub_btns: list[ctk.CTkButton] = []
        for i, lbl in enumerate((L("Общие", "General"), L("Оверлей и система", "Overlay & System"))):
            sb_btn = ctk.CTkButton(
                sub_bar, text=lbl, height=24, corner_radius=6, font=ui_font(11, True),
                fg_color="transparent", hover_color=t["bg_hover"], text_color=t["text_muted"],
                command=lambda idx=i: self._select_settings_subtab(idx, animate=True),
            )
            sb_btn.pack(side="left", fill="both", expand=True, padx=3, pady=3)
            self.settings_sub_btns.append(sb_btn)
        ind_track = ctk.CTkFrame(sub_wrap, fg_color=t["bg_main"], height=2, corner_radius=1)
        ind_track.pack(fill="x", pady=(2, 0))
        ind_track.pack_propagate(False)
        self.settings_sub_ind = ctk.CTkFrame(ind_track, fg_color=t["accent"], corner_radius=1)

        sub_host = ctk.CTkFrame(parent, fg_color="transparent")
        sub_host.pack(fill="both", expand=True, padx=2, pady=(0, 2))
        tab_gen = ctk.CTkFrame(sub_host, fg_color=t["bg_card"])
        tab_ov = ctk.CTkFrame(sub_host, fg_color=t["bg_card"])
        self.settings_sub_frames = [tab_gen, tab_ov]

        # ===== Подвкладка 1: Общие =====
        btns = ctk.CTkFrame(tab_gen, fg_color="transparent")
        btns.pack(side="bottom", fill="x", padx=6, pady=(0, 4))
        btns.grid_columnconfigure(0, weight=1, uniform="s_btns")
        btns.grid_columnconfigure(1, weight=1, uniform="s_btns")
        b_data = ctk.CTkButton(btns, text=L("Папка данных", "Data Folder"), height=34, fg_color=t["bg_input"], hover_color=t["bg_hover"],
                               text_color=t["text_main"], font=ui_font(12), command=lambda: os.startfile(get_data_dir()))
        b_data.grid(row=0, column=0, sticky="ew", padx=(0, 5), pady=(0, 6))
        self._tooltips.append(HoverTooltip(b_data, lambda: L("Открыть папку с настройками, статистикой и файлами программы", "Open folder with settings, stats, and app data")))

        b_scr = ctk.CTkButton(btns, text=L("Скриншоты", "Screenshots"), height=34, fg_color=t["bg_input"], hover_color=t["bg_hover"],
                              text_color=t["text_main"], font=ui_font(12), command=self._open_screenshots_dir)
        b_scr.grid(row=0, column=1, sticky="ew", padx=(5, 0), pady=(0, 6))
        self._tooltips.append(HoverTooltip(b_scr, lambda: L("Открыть папку с сохранёнными скриншотами игры", "Open folder with saved game screenshots")))

        b_wiz = ctk.CTkButton(btns, text=L("Мастер настройки", "Quick Setup"), height=34, fg_color=t["bg_input"], hover_color=t["bg_hover"],
                              text_color=t["accent_alt"], font=ui_font(12, True), command=lambda: FirstRunDialog(self, from_settings=True))
        b_wiz.grid(row=1, column=0, sticky="ew", padx=(0, 5))
        self._tooltips.append(HoverTooltip(b_wiz, lambda: L("Открыть окно быстрой настройки (тема, лаунчер, счётчик FPS)", "Open Quick Setup window (theme, launcher, FPS counter)")))

        b_rst = ctk.CTkButton(btns, text=L("Сброс настроек", "Reset Settings"), height=34, fg_color="#331922", hover_color=t["red"],
                              text_color="#ff8a84", font=ui_font(12), command=self._reset_config)
        b_rst.grid(row=1, column=1, sticky="ew", padx=(5, 0))
        self._tooltips.append(HoverTooltip(b_rst, lambda: L("Вернуть все настройки к стандартным (статистика времени сохранится)", "Restore all settings to defaults (playtime stats are kept)")))

        tc = ctk.CTkFrame(tab_gen, fg_color=t["bg_input"], corner_radius=12)
        tc.pack(side="top", fill="x", padx=6, pady=(2, 8))
        tc_in = ctk.CTkFrame(tc, fg_color="transparent")
        tc_in.pack(fill="x", padx=14, pady=10)

        ctk.CTkLabel(tc_in, text=L("Внешний вид и хоткеи", "Appearance & Hotkeys"), font=ui_font(11, True),
                     text_color=t["text_muted"], height=16).pack(anchor="w", pady=(0, 6))

        lr = ctk.CTkFrame(tc_in, fg_color="transparent")
        lr.pack(fill="x", pady=(0, 7))
        ctk.CTkLabel(lr, text=L("Язык / Language", "Language / Язык"), font=ui_font(12, True), height=24).pack(side="left")
        self.lang_btns = self._make_pill_selector(lr, {"ru": "Русский", "en": "English"},
                                                  self.config_data.get("lang", "ru"), self._on_lang_chg, btn_w=78)

        tr = ctk.CTkFrame(tc_in, fg_color="transparent")
        tr.pack(fill="x", pady=(0, 9))
        ctk.CTkLabel(tr, text=L("Тема", "Theme"), font=ui_font(12, True), height=24).pack(side="left")
        self.theme_btns = self._make_pill_selector(tr, {k: v["label"] for k, v in THEMES.items()},
                                                   self.config_data.get("theme", "vice_pink"), self._on_theme_chg, btn_w=88)

        ctk.CTkFrame(tc_in, height=1, fg_color=t["border"]).pack(fill="x", pady=(0, 9))

        self.hk_btns: dict[str, ctk.CTkButton] = {}
        for idx_hk, (hk_key, hk_title, hk_desc) in enumerate((
            ("overlay", L("Хоткей оверлея", "Overlay Hotkey"), L("Показывает или прячет полоску оверлея поверх игры", "Toggles the compact overlay strip over your game")),
            ("screenshot", L("Скриншот игры", "Game Screenshot"), L("Чистый кадр без оверлея в Изображения и буфер (Ctrl+V)", "Clean capture without overlay to Pictures & clipboard")),
        )):
            hkr = ctk.CTkFrame(tc_in, fg_color="transparent")
            hkr.pack(fill="x", pady=(0, 8 if idx_hk == 0 else 0))
            hkl = ctk.CTkFrame(hkr, fg_color="transparent")
            hkl.pack(side="left", fill="x", expand=True, padx=(0, 8))
            ctk.CTkLabel(hkl, text=hk_title, font=ui_font(12, True), height=20, anchor="w").pack(anchor="w")
            ctk.CTkLabel(hkl, text=hk_desc, font=ui_font(10), height=16, text_color=t["text_muted"], anchor="w").pack(anchor="w")
            hkc = ctk.CTkFrame(hkr, fg_color="transparent")
            hkc.pack(side="right")
            hb = ctk.CTkButton(hkc, text=L("Выключено", "Off"), width=138, height=30, corner_radius=8, fg_color=t["bg_main"],
                               hover_color=t["bg_hover"], border_width=1, border_color=t["border"], text_color=t["text_main"],
                               font=ui_font(11, True), command=lambda k=hk_key: self._start_hk_rec(k))
            hb.pack(side="left", padx=(0, 4))
            self.hk_btns[hk_key] = hb
            ctk.CTkButton(hkc, text="✕", width=30, height=30, corner_radius=8, fg_color=t["bg_main"], hover_color=t["red"],
                          border_width=1, border_color=t["border"], text_color=t["text_muted"],
                          command=lambda k=hk_key: self._clear_hk(k)).pack(side="left")
        self.hk_overlay_btn = self.hk_btns["overlay"]
        self.hk_screenshot_btn = self.hk_btns["screenshot"]

        self.auto_var = ctk.BooleanVar(value=self._is_autostart())
        self.min_tray_var = ctk.BooleanVar(value=True)
        self.start_min_var = ctk.BooleanVar(value=False)
        self.auto_upd_var = ctk.BooleanVar(value=True)

        sys_box = ctk.CTkFrame(tab_gen, fg_color=t["bg_input"], corner_radius=12)
        sys_box.pack(side="top", fill="both", expand=True, padx=6, pady=(0, 8))
        ctk.CTkLabel(sys_box, text=L("Система и трей", "System & Tray"), font=ui_font(11, True),
                     text_color=t["text_muted"], height=16).pack(anchor="w", padx=14, pady=(10, 6))
        sys_switches = (
            (L("Автозапуск вместе с Windows", "Start automatically with Windows"), self.auto_var, self._toggle_autostart, t["accent"]),
            (L("Сворачивать в трей при нажатии на крестик", "Minimize to tray on window close"), self.min_tray_var, self._on_instant_chg, t["accent"]),
            (L("Запускать сразу свёрнутым в трей", "Start minimized to system tray"), self.start_min_var, self._on_instant_chg, t["accent"]),
            (L("Проверять обновления при запуске", "Check for updates on startup"), self.auto_upd_var, self._on_instant_chg, t["accent"]),
        )
        for idx_sw, (txt, var, cmd, col) in enumerate(sys_switches):
            ctk.CTkSwitch(sys_box, text=txt, variable=var, command=cmd, progress_color=col, font=ui_font(12)).pack(
                anchor="w", padx=14, pady=(5, 10 if idx_sw == len(sys_switches) - 1 else 5)
            )

        # ===== Подвкладка 2: Оверлей и система =====
        fps_box = ctk.CTkFrame(tab_ov, fg_color=t["bg_input"], corner_radius=12)
        fps_box.pack(fill="x", padx=6, pady=(2, 8))
        self.fps_mon_var = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(
            fps_box, text=L("Показывать FPS и 1% Low в оверлее (Intel PresentMon)", 'Show FPS & 1% Low in overlay (Intel PresentMon)'),
            variable=self.fps_mon_var, command=self._on_fps_toggle, progress_color=t["accent"], font=ui_font(12, True),
        ).pack(anchor="w", padx=14, pady=(9, 4))
        self.fps_status_lbl = ctk.CTkLabel(fps_box, text="", font=ui_font(11), height=18, text_color=t["text_muted"], wraplength=435, justify="left")
        self.fps_status_lbl.pack(anchor="w", padx=14, pady=(0, 7))
        self.fps_btns_row = ctk.CTkFrame(fps_box, fg_color="transparent")
        self.fps_btns_row.pack(fill="x", padx=14, pady=(0, 9))
        self.fps_dl_btn = ctk.CTkButton(
            self.fps_btns_row, text=L("Скачать PresentMon", 'Download PresentMon'), height=27, corner_radius=8, fg_color=t["bg_main"],
            hover_color=t["bg_hover"], border_width=1, border_color=t["border"], text_color=t["text_main"],
            font=ui_font(11, True), command=self._download_presentmon,
        )
        self.fps_dl_btn.pack(side="left", padx=(0, 6))
        self.fps_adm_btn = ctk.CTkButton(
            self.fps_btns_row, text=L("Запустить от админа", 'Run as Admin'), height=27, corner_radius=8, fg_color=t["accent_sec"],
            hover_color=t["accent_sec_hover"], text_color="#ffffff",
            font=ui_font(11, True), command=self._restart_as_admin,
        )
        self.fps_adm_btn.pack(side="left")
        fps_src_btn = ctk.CTkButton(
            self.fps_btns_row, text="GitHub ↗", width=74, height=27, corner_radius=8, fg_color=t["bg_main"],
            hover_color=t["bg_hover"], border_width=1, border_color=t["border"], text_color=t["accent_alt"],
            font=ui_font(11, True), command=lambda: webbrowser.open("https://github.com/GameTechDev/PresentMon"),
        )
        fps_src_btn.pack(side="right")
        self._tooltips.append(HoverTooltip(fps_src_btn, lambda: L("Открыть официальный источник Intel PresentMon на GitHub", "Open official Intel PresentMon repository on GitHub")))

        box = ctk.CTkFrame(tab_ov, fg_color=t["bg_input"], corner_radius=12)
        box.pack(fill="x", padx=6, pady=(0, 8))
        ctk.CTkLabel(box, text=L("Оверлей", "Overlay"), font=ui_font(11, True),
                     text_color=t["text_muted"], height=16).pack(anchor="w", padx=14, pady=(10, 5))
        sar = ctk.CTkFrame(box, fg_color="transparent")
        sar.pack(fill="x", padx=14, pady=(0, 6))
        ctk.CTkLabel(sar, text=L("При старте игры", "On Game Start"), font=ui_font(12, True), height=22).pack(side="left")
        self.start_act_btns = self._make_pill_selector(sar, _ui_start_actions(), self.config_data.get("on_game_start", "overlay"), self._set_start_act, btn_w=76)

        ovm_row = ctk.CTkFrame(box, fg_color="transparent")
        ovm_row.pack(fill="x", padx=14, pady=(2, 2))
        ctk.CTkLabel(ovm_row, text=L("Конструктор оверлея", "Overlay Constructor"), font=ui_font(12, True), height=22).pack(side="left")
        ovm_pills = ctk.CTkFrame(ovm_row, fg_color=t["bg_main"], corner_radius=8)
        ovm_pills.pack(side="right")
        self.ov_metric_btns: dict[str, ctk.CTkButton] = {}
        for mk, mlbl, mw in (
            ("ov_show_cpu", "CPU", 38), ("ov_show_ram", "RAM", 38), ("ov_show_gpu", "GPU", 38),
            ("ov_show_fps", "FPS", 36), ("ov_show_fps_1low", "1%", 32), ("ov_show_clock", L("Часы (в игре)", "Clock (game)"), 76),
        ):
            on = bool(self.config_data.get(mk, DEFAULT_CONFIG.get(mk, True)))
            mb = ctk.CTkButton(
                ovm_pills, text=mlbl, width=mw, height=23, corner_radius=6,
                fg_color=t["accent"] if on else "transparent",
                hover_color=t["accent_hover"] if on else t["bg_hover"],
                text_color=t["accent_text"] if on else t["text_muted"],
                font=ui_font(10, True), command=lambda k=mk: self._toggle_ov_metric(k),
            )
            mb.pack(side="left", padx=1, pady=2)
            self.ov_metric_btns[mk] = mb
        ctk.CTkLabel(
            box,
            text=L("Нажимай на плашки, чтобы настроить показатели. Часы показываются только в игре.", 'Click pills to toggle metrics. Clock is shown in-game only.'),
            font=ui_font(10), height=16, text_color=t["text_muted"], wraplength=435, justify="left",
        ).pack(anchor="w", padx=14, pady=(0, 7))

        sz_row = ctk.CTkFrame(box, fg_color="transparent")
        sz_row.pack(fill="x", padx=14, pady=(0, 6))
        ctk.CTkLabel(sz_row, text=L("Размер оверлея", "Overlay Size"), font=ui_font(12, True), height=22).pack(side="left")
        cur_os = int(self.config_data.get("overlay_scale", 100))
        if cur_os not in (90, 100, 115):
            cur_os = 100
        self.ov_scale_btns = self._make_pill_selector(
            sz_row, {"90": "90%", "100": "100%", "115": "115%"}, str(cur_os), self._set_ov_scale, btn_w=54,
        )

        op_row = ctk.CTkFrame(box, fg_color="transparent")
        op_row.pack(fill="x", padx=14, pady=(0, 2))
        op_val = max(35, min(100, int(self.config_data.get("overlay_opacity", 75))))
        self.ov_op_lbl = ctk.CTkLabel(op_row, text=L(f"Прозрачность оверлея в покое: {op_val}%", f"Overlay idle opacity: {op_val}%"), font=ui_font(11, True), height=18)
        self.ov_op_lbl.pack(side="left")
        ctk.CTkLabel(op_row, text=L("при наведении 100%", "100% on hover"), font=ui_font(10), height=18, text_color=t["text_muted"]).pack(side="right")
        self.ov_op_slider = ctk.CTkSlider(
            box, from_=35, to=100, number_of_steps=13,
            progress_color=t["accent_alt"], button_color=t["accent"], button_hover_color=t["accent_hover"],
            command=self._on_ov_op_slide,
        )
        self.ov_op_slider.set(op_val)
        self.ov_op_slider.pack(fill="x", padx=14, pady=(0, 6))
        ctk.CTkLabel(
            box,
            text=L("Колёсико на обложке — музыка, в остальной зоне — игра; Ctrl + колёсико — прозрачность; ПКМ — угол и монитор.",
                   "Scroll over cover art for music, elsewhere for game volume; Ctrl + scroll for opacity; right-click for corner & monitor."),
            font=ui_font(10), height=16, text_color=t["text_muted"], wraplength=435, justify="left",
        ).pack(anchor="w", padx=14, pady=(0, 9))

        game_box = ctk.CTkFrame(tab_ov, fg_color=t["bg_input"], corner_radius=12)
        game_box.pack(fill="both", expand=True, padx=6, pady=(0, 4))
        ctk.CTkLabel(game_box, text=L("Поведение игры", "Game Behavior"), font=ui_font(11, True),
                     text_color=t["text_muted"], height=16).pack(anchor="w", padx=14, pady=(9, 5))

        self.auto_launch_var = ctk.BooleanVar(value=False)
        self.ret_ov_var = ctk.BooleanVar(value=True)
        self.alttab_mute_var = ctk.BooleanVar(value=False)

        ov_switches = (
            (L("Запускать лаунчер при старте программы", "Auto-launch game launcher on startup"), self.auto_launch_var, self._on_instant_chg, t["accent_alt"]),
            (L("Возвращать полное окно после закрытия игры", "Restore main window when game closes"), self.ret_ov_var, self._on_instant_chg, t["accent_alt"]),
            (L("Авто-мут звука игры при сворачивании (Alt-Tab)", "Auto-mute game audio on Alt-Tab"), self.alttab_mute_var, self._on_alttab_mute_toggle, t["accent_alt"]),
        )
        for idx_sw, (txt, var, cmd, col) in enumerate(ov_switches):
            ctk.CTkSwitch(game_box, text=txt, variable=var, command=cmd, progress_color=col, font=ui_font(12)).pack(
                anchor="w", padx=14, pady=(4, 9 if idx_sw == len(ov_switches) - 1 else 4)
            )

        self._select_settings_subtab(getattr(self, "_settings_sub_idx", 0), animate=False)

    # --- Вкладка 4: Инфо и логи ---
    def _build_history_tab(self, parent):
        t = self.t
        about = ctk.CTkFrame(parent, fg_color=t["bg_input"], corner_radius=12)
        about.pack(fill="x", padx=8, pady=(4, 6))
        ab_top = ctk.CTkFrame(about, fg_color="transparent")
        ab_top.pack(fill="x", padx=10, pady=(7, 1))
        ctk.CTkLabel(ab_top, text=f"VODKA GTA RPC  •  v{APP_VERSION}", font=ui_font(12, True), text_color=t["text_main"]).pack(side="left")
        ctk.CTkLabel(ab_top, text=L(f"Обновлено: {APP_BUILD_DATE}", f"Updated: {APP_BUILD_DATE}"), font=ui_font(10), text_color=t["text_muted"]).pack(side="right")

        ab_sub = ctk.CTkFrame(about, fg_color="transparent")
        ab_sub.pack(fill="x", padx=10, pady=(0, 5))
        ctk.CTkLabel(ab_sub, text=L("Автор: feeltilted  •  ", "Author: feeltilted  •  "), font=ui_font(10), text_color=t["text_muted"]).pack(side="left")
        gh_lbl = ctk.CTkLabel(ab_sub, text="github.com/feeltilted", font=ui_font(10, True), text_color=t["accent_alt"], cursor="hand2")
        gh_lbl.pack(side="left")
        gh_lbl.bind("<Button-1>", lambda _e: self._open_github_page())

        ab_btns = ctk.CTkFrame(about, fg_color="transparent")
        ab_btns.pack(fill="x", padx=10, pady=(0, 7))
        for ci in range(4):
            ab_btns.grid_columnconfigure(ci, weight=1, uniform="ab_btns")
        ctk.CTkButton(
            ab_btns, text="GitHub", width=10, height=26, corner_radius=8,
            fg_color=t["bg_main"], hover_color=t["bg_hover"], border_width=1, border_color=t["border"],
            text_color=t["accent_alt"], font=ui_font(11, True), command=self._open_github_page,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 3))
        ctk.CTkButton(
            ab_btns, text=L("Что нового", "What's New"), width=10, height=26, corner_radius=8,
            fg_color=t["bg_main"], hover_color=t["bg_hover"], border_width=1, border_color=t["border"],
            text_color=t["text_main"], font=ui_font(11), command=self._show_changelog_dialog,
        ).grid(row=0, column=1, sticky="ew", padx=3)
        self.upd_check_btn = ctk.CTkButton(
            ab_btns, text=L("Обновления", "Updates"), width=10, height=26, corner_radius=8,
            fg_color=t["bg_main"], hover_color=t["bg_hover"], border_width=1, border_color=t["border"],
            text_color=t["text_main"], font=ui_font(11), command=self._check_update_manual,
        )
        self.upd_check_btn.grid(row=0, column=2, sticky="ew", padx=3)
        self.diag_copy_btn = ctk.CTkButton(
            ab_btns, text=L("Диагностика", "Diagnostics"), width=10, height=26, corner_radius=8,
            fg_color=t["bg_main"], hover_color=t["bg_hover"], border_width=1, border_color=t["border"],
            text_color=t["text_main"], font=ui_font(11), command=self._copy_diagnostics,
        )
        self.diag_copy_btn.grid(row=0, column=3, sticky="ew", padx=(3, 0))

        self.week_bar = ctk.CTkFrame(parent, fg_color=t["bg_input"], corner_radius=10)
        self.week_bar.pack(fill="x", padx=8, pady=(0, 5))
        self.week_lbl = ctk.CTkLabel(self.week_bar, text=L("За 7 дней: 0 м  •  Средняя: 0 м  •  Макс. GPU: –", '7 days: 0m  •  Avg: 0m  •  Max GPU: –'),
                                     font=ui_font(11, True), text_color=t["accent_alt"])
        self.week_lbl.pack(anchor="w", padx=10, pady=5)

        hh = ctk.CTkFrame(parent, fg_color="transparent")
        hh.pack(fill="x", padx=8, pady=(0, 3))
        ctk.CTkLabel(hh, text=L("Последние сессии", "Recent Sessions"), font=ui_font(12, True)).pack(side="left")
        ctk.CTkButton(hh, text=L("Сбросить время", "Reset Time"), width=104, height=22, font=ui_font(11), fg_color=t["bg_input"],
                      hover_color=t["bg_hover"], text_color=t["text_main"], command=self._reset_stats).pack(side="right")

        self.hist_frame = ctk.CTkScrollableFrame(parent, height=112, fg_color=t["bg_main"], border_width=1, border_color=t["border"], corner_radius=10)
        self.hist_frame.pack(fill="x", padx=8, pady=(0, 6))

        lh = ctk.CTkFrame(parent, fg_color="transparent")
        lh.pack(fill="x", padx=8, pady=(0, 4))
        ctk.CTkLabel(lh, text=L("Журнал событий", "Event Log"), font=ui_font(12, True)).pack(side="left")
        ctk.CTkButton(lh, text=L("Очистить", "Clear"), width=74, height=22, font=ui_font(11), fg_color=t["bg_input"],
                      hover_color=t["bg_hover"], text_color=t["text_main"], command=self._clear_log).pack(side="right")
        self.copy_log_btn = ctk.CTkButton(lh, text=L("Копировать лог", "Copy Log"), width=106, height=22, font=ui_font(11),
                                          fg_color=t["bg_input"], hover_color=t["bg_hover"], text_color=t["text_main"], command=self._copy_log)
        self.copy_log_btn.pack(side="right", padx=(0, 6))

        self.log_box = ctk.CTkTextbox(parent, fg_color=t["bg_main"], border_width=1, border_color=t["border"],
                                      text_color="#cfd4e6", font=ctk.CTkFont(family="Consolas", size=11), state="disabled")
        self.log_box.pack(fill="both", expand=True, padx=8, pady=(0, 6))
        if self.log_entries:
            self.log_box.configure(state="normal")
            self.log_box.insert("end", "".join(self.log_entries))
            self.log_box.see("end")
            self.log_box.configure(state="disabled")

    # ==================== ОВЕРЛЕЙ (КОМПАКТНАЯ PNG-ПОЛОСКА ПОВЕРХ ИГРЫ) ====================
    def _build_overlay_ui(self):
        t = self.t
        self.overlay_container = ctk.CTkFrame(self, fg_color=TRANSP_KEY, corner_radius=0, border_width=0)
        mf = ctk.CTkFrame(self.overlay_container, fg_color=t["bg_card"], bg_color=TRANSP_KEY, corner_radius=14, border_width=1, border_color=t["border"])
        mf.pack(fill="both", expand=True, padx=0, pady=0)
        self.overlay_strip = mf

        # Компактная кнопка возврата в главное окно справа
        m_btns = ctk.CTkFrame(mf, fg_color="transparent")
        m_btns.pack(side="right", padx=(2, 6))
        b_full = ctk.CTkButton(m_btns, text="⤢", width=20, height=20, corner_radius=6, font=ui_font(11), fg_color=t["bg_input"], hover_color=t["bg_hover"],
                               text_color=t["text_muted"], command=self._exit_overlay)
        b_full.pack(side="right")
        self._tooltips.append(HoverTooltip(b_full, lambda: L("Вернуться в главное окно (или двойной клик по полоске)", 'Return to main window (or double-click strip)')))
        self._ov_rbtns = m_btns

        # Ультракомпактные нативные кнопки управления музыкой (нулевые скрытые отступы CTk)
        from PIL import ImageTk
        self._ov_tk_icons = {
            "prev": ImageTk.PhotoImage(make_spotify_ctrl_icon("prev", 12)),
            "next": ImageTk.PhotoImage(make_spotify_ctrl_icon("next", 12)),
            "play": ImageTk.PhotoImage(make_spotify_ctrl_icon("play", 18)),
            "pause": ImageTk.PhotoImage(make_spotify_ctrl_icon("pause", 18)),
        }
        self.ov_mctrls = tk.Frame(mf, bg=t["bg_card"], highlightthickness=0, bd=0)

        def _ov_mbtn(key, cmd, px):
            lb = tk.Label(
                self.ov_mctrls, image=self._ov_tk_icons[key], bg=t["bg_card"],
                activebackground=t["bg_hover"], bd=0, highlightthickness=0, padx=2, pady=2, cursor="hand2",
            )
            lb.pack(side="left", padx=px)
            lb.bind("<Button-1>", lambda _e, c=cmd: self._send_media_cmd(c))
            lb.bind("<Enter>", lambda _e, w=lb: w.configure(bg=t["bg_hover"]))
            lb.bind("<Leave>", lambda _e, w=lb: w.configure(bg=t["bg_card"]))
            return lb

        _ov_mbtn("prev", "prev", 0)
        self.ov_play_btn = _ov_mbtn("play", "toggle", 2)
        _ov_mbtn("next", "next", 0)

        # Обложка трека 38x38 слева (клик открывает плеер)
        self.ov_art_box = ctk.CTkFrame(mf, width=38, height=38, corner_radius=8, fg_color=t["bg_input"], cursor="hand2")
        self.ov_art_box.pack_propagate(False)
        self.ov_art_lbl = ctk.CTkLabel(self.ov_art_box, text="♪", font=ui_font(14, True), text_color=t["accent_alt"], cursor="hand2")
        self.ov_art_lbl.pack(expand=True, fill="both")
        for w in (self.ov_art_box, self.ov_art_lbl):
            w.bind("<Button-1>", lambda _e: self._open_media_player())
        self._tooltips.append(HoverTooltip(self.ov_art_box, lambda: L("Нажми, чтобы открыть плеер", 'Click to focus media player')))

        # Инфо-блок: CPU • RAM • GPU + часы посередине сверху, название трека снизу
        m_left = ctk.CTkFrame(mf, fg_color="transparent")
        m_left.pack(side="left", fill="x", expand=True, padx=(8, 2))
        self._ov_left = m_left
        m_top = ctk.CTkFrame(m_left, fg_color="transparent")
        m_top.pack(fill="x")
        bt, bc = self.current_badge
        self.ov_dot = ctk.CTkLabel(m_top, text="●", height=18, font=ui_font(10, True), text_color=bc, width=12)
        self.ov_dot.pack(side="left", padx=(0, 3))
        self.ov_hw = ctk.CTkLabel(m_top, text="CPU 0%  •  RAM 0%  •  GPU –", height=18, font=ui_font(11, True), text_color=t["text_main"], anchor="w")
        self.ov_hw.pack(side="left")
        self._ov_meta = ctk.CTkFrame(m_top, fg_color="transparent")
        self._ov_meta.pack(side="left", expand=True, padx=(8, 4))
        self.ov_clock = ctk.CTkLabel(self._ov_meta, text=datetime.datetime.now().strftime("%H:%M"), height=18, font=ui_font(10, True), text_color=t["text_muted"])
        self.ov_clock.pack(side="left")
        self.ov_bat = ctk.CTkLabel(self._ov_meta, text="", height=18, compound="left", padx=3, font=ui_font(10, True), text_color=t["text_muted"])
        _ov_sc = self._ov_scale()
        self._ov_track_font = tkfont.Font(family=UI_FONT, size=-max(9, int(round(12 * _ov_sc))))
        _cv_h = max(18, int(self._ov_track_font.metrics("linespace")) + 5)
        self._ov_track_cy = _cv_h // 2
        self._ov_track_txt = ""
        self._ov_track_raw = ""
        self._ov_track_px = 0
        self._ov_size_sig = None
        self._ov_cached_hw_px = 0
        self.ov_track_cv = tk.Canvas(m_left, width=1, height=_cv_h, bg=t["bg_card"], highlightthickness=0, bd=0)
        self._ov_track_tid = self.ov_track_cv.create_text(0, self._ov_track_cy, text="", anchor="w", font=self._ov_track_font, fill=t["text_muted"])
        self.ov_track_cv.bind("<Configure>", lambda _e: self._fit_ov_track_to_canvas(), add="+")

        for w in (mf, m_left, m_top, self._ov_meta, self.ov_dot, self.ov_hw, self.ov_clock, self.ov_bat, self.ov_track_cv):
            w.bind("<ButtonPress-1>", self._start_ov_drag, add="+")
            w.bind("<B1-Motion>", self._do_ov_drag, add="+")
            w.bind("<Button-3>", self._show_ov_corner_menu, add="+")
            w.bind("<Double-Button-1>", lambda _e: self._exit_overlay(), add="+")
        mf.bind("<Enter>", self._on_ov_enter, add="+")
        mf.bind("<Leave>", self._on_ov_leave, add="+")
        self._apply_ov_user_scale()
        self._bind_ov_wheel_recursive(self.overlay_container)

    def _start_ov_drag(self, e):
        if self._overlay_mode:
            self._drag_off = (e.x_root - self.winfo_x(), e.y_root - self.winfo_y())

    def _do_ov_drag(self, e):
        if not self._overlay_mode:
            return
        nx, ny = e.x_root - self._drag_off[0], e.y_root - self._drag_off[1]
        w, h = self.winfo_width(), self.winfo_height()
        try:
            ml, mt, mr, mb = self._current_ov_monitor(get_all_monitors())
        except Exception:
            ml, mt, mr, mb = 0, 0, self.winfo_screenwidth(), self.winfo_screenheight()
        margin, snap, center_snap = 12, 22, 18
        cx = ml + ((mr - ml) - w) // 2
        if abs(nx - cx) <= center_snap:
            nx = cx
        elif abs(nx - (ml + margin)) <= snap:
            nx = ml + margin
        elif abs((nx + w) - (mr - margin)) <= snap:
            nx = mr - w - margin
        if abs(ny - (mt + margin)) <= snap:
            ny = mt + margin
        elif abs((ny + h) - (mb - margin)) <= snap:
            ny = mb - h - margin
        self.geometry(f"+{nx}+{ny}")

    def _set_ov_transparent(self, enabled: bool):
        try:
            if enabled:
                self.configure(fg_color=TRANSP_KEY)
                self.attributes("-transparentcolor", TRANSP_KEY)
            else:
                self.attributes("-transparentcolor", "")
                self.configure(fg_color=self.t["bg_main"])
        except Exception:
            pass

    def _transition_window(self, target_geom: tuple[int, int, int, int] | None, on_mid, target_alpha: float = 1.0, skip_fade_out: bool = False):
        """Плавный slide+fade для оверлея и чистый Win32 fade (без сдвига geometry и перерисовки CTk) для главного окна."""
        if self._mode_anim:
            self.after_cancel(self._mode_anim)
            self._mode_anim = None
        geom_box = [target_geom or (MAIN_W, MAIN_H, 0, 0)]
        entering_ov = bool(self._overlay_mode)
        slide_dy = -8
        in_steps, out_steps = 10, 6
        main_out_steps, main_in_steps = 5, 7

        def _fade_in_ov(i: int):
            tw, th, tx, ty = geom_box[0]
            t_k = min(1.0, i / float(in_steps))
            e = 1.0 - (1.0 - t_k) ** 3
            try:
                cy = int(round(ty + slide_dy * (1.0 - e)))
                self.geometry(f"+{tx}+{cy}")
                self.attributes("-alpha", max(0.04, min(target_alpha, target_alpha * e)))
            except Exception:
                self._mode_anim = None
                return
            if i < in_steps:
                self._mode_anim = self.after(12, lambda: _fade_in_ov(i + 1))
            else:
                self._mode_anim = None
                try:
                    self.geometry(f"{tw}x{th}+{tx}+{ty}")
                    self.attributes("-alpha", target_alpha)
                    set_dwm_transitions_disabled(self._top_hwnd(), False)
                except Exception:
                    pass

        def _fade_in_main_win(i: int):
            t_k = min(1.0, i / float(main_in_steps))
            e = 1.0 - (1.0 - t_k) ** 3
            try:
                hwnd = self._top_hwnd()
                set_window_alpha(hwnd, max(0.05, min(1.0, e)))
            except Exception:
                self._mode_anim = None
                return
            if i < main_in_steps:
                self._mode_anim = self.after(12, lambda: _fade_in_main_win(i + 1))
            else:
                self._mode_anim = None
                try:
                    hwnd = self._top_hwnd()
                    set_window_alpha(hwnd, 1.0)
                    strip_layered_style(hwnd)
                    set_dwm_transitions_disabled(hwnd, False)
                except Exception:
                    pass

        def _reveal():
            try:
                hwnd = self._top_hwnd()
                if not entering_ov:
                    set_window_alpha(hwnd, 0.0)
                    set_dwm_cloak(hwnd, False)
                    _fade_in_main_win(1)
                    return
                set_dwm_cloak(hwnd, False)
            except Exception:
                pass
            _fade_in_ov(1)

        def _swap():
            try:
                old_hw = self._top_hwnd()
                set_dwm_transitions_disabled(old_hw, True)
                set_dwm_cloak(old_hw, True)
                res_geom = on_mid()
                if isinstance(res_geom, tuple) and len(res_geom) == 4:
                    geom_box[0] = res_geom
                tw, th, tx, ty = geom_box[0]
                new_hw = self._top_hwnd()
                set_dwm_transitions_disabled(new_hw, True)
                set_dwm_cloak(new_hw, True)
                if entering_ov:
                    self.attributes("-alpha", 0.0)
                    self.geometry(f"{tw}x{th}+{tx}+{ty + slide_dy}")
                else:
                    self.attributes("-alpha", 1.0)
                    set_window_alpha(new_hw, 0.0)
                    self.geometry(f"{tw}x{th}+{tx}+{ty}")
                self.update_idletasks()
                self.update()
                self.update_idletasks()
                new_hw = self._top_hwnd()
                set_dwm_transitions_disabled(new_hw, True)
                set_dwm_cloak(new_hw, True)
                if not entering_ov:
                    set_window_alpha(new_hw, 0.0)
            except Exception:
                pass
            self._mode_anim = self.after(14, _reveal)

        start_a = self._ov_idle_alpha()
        try:
            ov_x, ov_y = self.winfo_x(), self.winfo_y()
        except Exception:
            ov_x, ov_y = geom_box[0][2], geom_box[0][3]

        def _fade_out_ov(i: int):
            t_k = min(1.0, i / float(out_steps))
            a = max(0.0, start_a * ((1.0 - t_k) ** 2))
            try:
                cy = int(round(ov_y + slide_dy * t_k))
                self.geometry(f"+{ov_x}+{cy}")
                self.attributes("-alpha", a)
            except Exception:
                _swap()
                return
            self._mode_anim = self.after(11, lambda: _fade_out_ov(i + 1)) if i < out_steps else self.after(8, _swap)

        def _fade_out_main_win(i: int):
            a = max(0.0, 1.0 - i / float(main_out_steps))
            try:
                set_window_alpha(self._top_hwnd(), a)
            except Exception:
                _swap()
                return
            self._mode_anim = self.after(11, lambda: _fade_out_main_win(i + 1)) if i < main_out_steps else self.after(8, _swap)

        if skip_fade_out:
            _swap()
        elif entering_ov:
            try:
                set_window_alpha(self._top_hwnd(), 1.0)
            except Exception:
                pass
            _fade_out_main_win(1)
        else:
            _fade_out_ov(1)
    def _current_ov_monitor(self, mons: list[tuple[int, int, int, int]]) -> tuple[int, int, int, int]:
        if not mons:
            return (0, 0, self.winfo_screenwidth(), self.winfo_screenheight())
        cx = self.winfo_x() + (self.winfo_width() or self._ov_target_size[0]) // 2
        cy = self.winfo_y() + (self.winfo_height() or self._ov_target_size[1]) // 2
        for r in mons:
            if r[0] <= cx <= r[2] and r[1] <= cy <= r[3]:
                return r
        return mons[0]

    def _show_ov_corner_menu(self, e):
        if not self._overlay_mode:
            return
        t = self.t
        m = tk.Menu(self, tearoff=0, bg=t["bg_card"], fg=t["text_main"], activebackground=t["accent"],
                    activeforeground=t["accent_text"], bd=0, relief="flat")
        for lbl, corner in ((L("Центр сверху", 'Top Center'), "tc"), (L("Левый верх", 'Top Left'), "tl"), (L("Правый верх", 'Top Right'), "tr"), (L("Левый низ", 'Bottom Left'), "bl"), (L("Правый низ", 'Bottom Right'), "br")):
            m.add_command(label=lbl, command=lambda c=corner: self._snap_ov_corner(c))
        mons = get_all_monitors()
        if len(mons) > 1:
            cur_mon = self._current_ov_monitor(mons)
            m.add_separator()
            for idx, r in enumerate(mons, 1):
                mark = "✓ " if r == cur_mon else ""
                lbl = L(f"{mark}Монитор {idx} ({r[2]-r[0]}×{r[3]-r[1]})", f"{mark}Monitor {idx} ({r[2]-r[0]}×{r[3]-r[1]})")
                m.add_command(label=lbl, command=lambda mr=r: self._snap_ov_corner("tr", mr))
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()

    def _bind_ov_wheel_recursive(self, root_w):
        """Рекурсивно вешает обработчик колёсика на все виджеты оверлея, включая внутренние Canvas/Label CTk."""
        seen = set()

        def _walk(w):
            if w is None or id(w) in seen:
                return
            seen.add(id(w))
            try:
                w.bind("<MouseWheel>", self._on_ov_wheel_dispatch, add="+")
            except Exception:
                pass
            for attr in ("_canvas", "_label", "_text_label", "_image_label"):
                sub = getattr(w, attr, None)
                if sub is not None:
                    _walk(sub)
            try:
                for ch in w.winfo_children():
                    _walk(ch)
            except Exception:
                pass

        _walk(root_w)

    def _is_cursor_on_ov_art(self, e) -> bool:
        """Строгая проверка попадания курсора в прямоугольник обложки трека."""
        box = getattr(self, "ov_art_box", None)
        if box is None:
            return False
        try:
            if not (box.winfo_exists() and box.winfo_ismapped()):
                return False
            bx, by = box.winfo_rootx(), box.winfo_rooty()
            bw, bh = box.winfo_width(), box.winfo_height()
            return bw > 0 and bh > 0 and (bx <= e.x_root <= bx + bw) and (by <= e.y_root <= by + bh)
        except Exception:
            return False

    def _on_ov_wheel_dispatch(self, e):
        if not self._overlay_mode:
            return None
        if bool(getattr(e, "state", 0) & 0x0004):
            self._on_ov_opacity_wheel(e)
            return "break"
        if self._is_cursor_on_ov_art(e):
            self._on_ov_music_wheel(e)
        else:
            self._on_ov_wheel(e)
        return "break"

    def _on_ov_opacity_wheel(self, e):
        if not self._overlay_mode:
            return
        cur = int(self.config_data.get("overlay_opacity", 75))
        step = 5 if e.delta > 0 else -5
        new_op = max(35, min(100, int(round((cur + step) / 5.0) * 5)))
        self.config_data["overlay_opacity"] = new_op
        if hasattr(self, "ov_op_slider") and self.ov_op_slider.winfo_exists():
            try:
                self._loading_fields = True
                self.ov_op_slider.set(new_op)
                self.ov_op_lbl.configure(text=L(f"Прозрачность оверлея в покое: {new_op}%", f"Overlay idle opacity: {new_op}%"))
            finally:
                self._loading_fields = False
        try:
            self.attributes("-alpha", new_op / 100.0)
        except Exception:
            pass
        self._ov_vol_kind = "opacity"
        self._ov_vol_pct = new_op
        self._ov_vol_until = time.time() + 1.4
        self._schedule_save_config(450)
        self._sync_overlay_strip(allow_resize=False)

    def _warn_audio_missing_once(self):
        if not getattr(self, "_ov_vol_warned", False):
            self._ov_vol_warned = True
            self._log(L(
                "Регулировка громкости отдельных приложений недоступна: в сборке отсутствует pycaw/comtypes",
                "Per-app volume control unavailable: pycaw/comtypes missing from build",
            ))

    def _on_ov_wheel(self, e):
        if not self._overlay_mode:
            return
        step = 0.05 if e.delta > 0 else -0.05
        if not self._tracked_pid:
            def _sys_work():
                pct = self._audio_ctrl.adjust_system_volume(step)
                if pct is not None:
                    def _show():
                        self._ov_vol_kind = "system"
                        self._ov_vol_pct = pct if pct >= 0 else None
                        self._ov_vol_until = time.time() + 1.4
                        self._sync_overlay_strip(allow_resize=False)
                    self.after(0, _show)

            threading.Thread(target=_sys_work, daemon=True).start()
            return
        if not self._audio_ctrl._ensure_loaded():
            self._warn_audio_missing_once()
            return
        cur = self.game_vol_state[0] if self.game_vol_state else (
            float(self.config_data["saved_game_volume"]) if isinstance(self.config_data.get("saved_game_volume"), (int, float)) else 1.0
        )
        muted = self.game_vol_state[1] if self.game_vol_state else False
        nv = round(max(0.0, min(1.0, cur + step)), 2)
        self.game_vol_state = (nv, False if nv > 0 else muted)
        self.config_data["saved_game_volume"] = nv
        self._ov_vol_kind = "game"
        self._ov_vol_pct = int(round(nv * 100))
        self._ov_vol_until = time.time() + 1.4
        pid, name = self._tracked_pid, self._tracked_name
        threading.Thread(target=self._audio_ctrl.set_volume, args=(pid, name, nv), daemon=True).start()
        if muted and nv > 0:
            threading.Thread(target=self._audio_ctrl.set_mute, args=(pid, name, False), daemon=True).start()
        if self._ov_vol_save_job:
            self.after_cancel(self._ov_vol_save_job)
        self._ov_vol_save_job = self.after(600, lambda: save_json(CONFIG_PATH, self.config_data))
        self._sync_overlay_strip(allow_resize=False)

    def _on_ov_music_wheel(self, e):
        if not self._overlay_mode:
            return
        ms = self.media_state or {}
        if not ms.get("active"):
            self._on_ov_wheel(e)
            return
        if not self._audio_ctrl._ensure_loaded():
            self._warn_audio_missing_once()
            return
        step = 0.05 if e.delta > 0 else -0.05
        app_id, kind, excl = ms.get("app_id", ""), ms.get("kind", ""), int(self._tracked_pid or 0)

        def _work():
            pct = self._audio_ctrl.adjust_media_volume(app_id, kind, step, exclude_pid=excl)
            if pct is not None:
                def _show():
                    self._ov_vol_kind = "music"
                    self._ov_vol_pct = pct
                    self._ov_vol_until = time.time() + 1.4
                    self._sync_overlay_strip(allow_resize=False)
                self.after(0, _show)

        threading.Thread(target=_work, daemon=True).start()

    def _ov_stable_hw_template(self, hw_txt: str = "") -> str:
        """Возвращает шаблон строки показателей с резервом под двузначные/трёхзначные числа, чтобы оверлей не дёргался."""
        cfg, m = self.config_data, self.hw_metrics
        parts: list[str] = []
        if cfg.get("ov_show_cpu", True):
            parts.append("CPU 99% (99°C)" if m.get("cpu_temp") is not None else "CPU 99%")
        if cfg.get("ov_show_ram", True):
            parts.append("RAM 99%")
        if cfg.get("ov_show_gpu", True) and m.get("gpu_available"):
            parts.append("GPU 99% (99°C)" if m.get("gpu_temp") is not None else "GPU 99%")
            vram_tot = m.get("gpu_vram_total_mb", 0.0)
            vram_pct = (m.get("gpu_vram_used_mb", 0.0) * 100.0 / vram_tot) if vram_tot > 0 else 0.0
            if vram_pct >= VRAM_HIGH_PCT:
                parts.append("VRAM 99%!")
        if cfg.get("ov_show_fps", True) and m.get("fps") is not None:
            parts.append("FPS 999 (1% 999)" if (cfg.get("ov_show_fps_1low", False) and m.get("fps_1low") is not None) else "FPS 999")
        return "  •  ".join(parts) if parts else (hw_txt or self.current_badge[0])

    def _ov_scale(self) -> float:
        try:
            return max(0.5, float(self._get_window_scaling()))
        except Exception:
            return 1.0

    def _ov_user_scale(self) -> float:
        try:
            v = int(self.config_data.get("overlay_scale", 100))
            if v in (90, 100, 115):
                return v / 100.0
        except Exception:
            pass
        return 1.0

    def _apply_ov_user_scale(self):
        if not hasattr(self, "ov_hw") or not self.ov_hw.winfo_exists():
            return
        us = self._ov_user_scale()
        sc = self._ov_scale()
        try:
            self.ov_hw.configure(font=ui_font(max(9, int(round(11 * us))), True))
            self.ov_clock.configure(font=ui_font(max(8, int(round(10 * us))), True))
            self.ov_bat.configure(font=ui_font(max(8, int(round(10 * us))), True))
            self._ov_track_font.configure(size=-max(9, int(round(12 * sc * us))))
            cv_h = max(18, int(self._ov_track_font.metrics("linespace")) + 5)
            self._ov_track_cy = cv_h // 2
            self.ov_track_cv.configure(height=cv_h)
            self.ov_track_cv.coords(self._ov_track_tid, 0, self._ov_track_cy)
            self._ov_size_sig = None
            self._ov_hw_mfont_sc = None
            self._ov_bat_icon_cache.clear()
            self._ui_cache.pop("ov_bat", None)
            if self._overlay_mode and getattr(self, "_ov_track_raw", ""):
                self._update_ov_track_text(self._ov_track_raw)
        except Exception:
            pass

    def _set_ov_scale(self, key: str):
        try:
            val = int(key)
        except Exception:
            val = 100
        if val not in (90, 100, 115):
            val = 100
        self.config_data["overlay_scale"] = val
        if hasattr(self, "ov_scale_btns"):
            self._update_pill_styles(self.ov_scale_btns, str(val))
        self._apply_ov_user_scale()
        self._on_instant_chg()
        if self._overlay_mode:
            self._sync_overlay_strip(allow_resize=True)

    def _desired_ov_size(self, has_music: bool, hw_txt: str = "", show_clock: bool = True) -> tuple[int, int]:
        scale = self._ov_scale()
        if hasattr(self, "ov_hw") and self.ov_hw.winfo_exists():
            try:
                tmpl = self._ov_stable_hw_template(hw_txt)
                bat_st = self.hw_metrics.get("battery")
                has_bat = bool(bat_st and (not bat_st[1] or int(bat_st[0]) < 100))
                us = self._ov_user_scale()
                tr_px = int(getattr(self, "_ov_track_px", 0)) if has_music else 0
                sig = (tmpl, has_music, show_clock, has_bat, tr_px, round(scale, 2), round(us, 2))
                if sig == getattr(self, "_ov_size_sig", None) and self._ov_target_size:
                    return self._ov_target_size
                # Измеряем ширину шаблона в реальном DPI-шрифте с учётом пользовательского масштаба оверлея
                sc_key = (round(scale, 2), round(us, 2))
                if getattr(self, "_ov_hw_mfont_sc", None) != sc_key:
                    self._ov_hw_mfont_sc = sc_key
                    self._ov_hw_mfont = tkfont.Font(family=UI_FONT, size=-max(9, int(round(11 * us * scale))), weight="bold")
                    self._ov_clk_mfont = tkfont.Font(family=UI_FONT, size=-max(8, int(round(10 * us * scale))), weight="bold")
                hw_px = max(70, int(round(self._ov_hw_mfont.measure(tmpl) / scale)) + 2)
                self._ov_cached_hw_px = hw_px
                dot_px = 15
                clk_w = (int(round(self._ov_clk_mfont.measure("88:88") / scale)) + 2) if show_clock else 0
                bat_w = (max(16, int(round(20 * us))) + int(round(self._ov_clk_mfont.measure(" 100%") / scale)) + 6) if has_bat else 0
                meta_px = (12 + clk_w + bat_w + (6 if (show_clock and has_bat) else 0)) if (show_clock or has_bat) else 0
                # Точная ширина нативного блока кнопок (prev 16 + play 26 + next 16 = 58 физ. px) + padx=(2, 4)
                mctrls_req = self.ov_mctrls.winfo_reqwidth() if self.ov_mctrls.winfo_manager() else 0
                mctrls_log = int(round((mctrls_req if mctrls_req > 10 else 58) / scale))
                ctrl_px = (mctrls_log + 6) if has_music else 0
                rbtn_px = 28
                art_px = 46 if has_music else 0
                top_row_w = dot_px + hw_px + meta_px
                mid_w = max(top_row_w, tr_px + 8) if has_music else top_row_w
                raw_w = art_px + 10 + mid_w + ctrl_px + rbtn_px + 4
                h_mus = max(58, int(round(OVERLAY_MUSIC_H * us)))
                h_cmp = max(38, int(round(OVERLAY_COMPACT_H * us)))
                res = (max(254, min(780, raw_w)), h_mus) if has_music else (max(168, min(600, raw_w)), h_cmp)
                self._ov_size_sig = sig
                return res
            except Exception:
                pass
        est = max(90, int(len(hw_txt or "CPU 0%  •  RAM 0%  •  GPU 0%") * 6.4))
        clk_px = 42 if show_clock else 0
        if has_music:
            return (max(280, min(640, est + clk_px + 160)), OVERLAY_MUSIC_H)
        return (max(180, min(560, est + clk_px + 72)), OVERLAY_COMPACT_H)

    def _animate_overlay_size(self, tw: int, th: int):
        if not (self._overlay_mode and self.overlay_strip):
            return
        if self._ov_target_size == (tw, th):
            return
        self._ov_target_size = (tw, th)
        if self._ov_size_anim:
            self.after_cancel(self._ov_size_anim)
            self._ov_size_anim = None
        try:
            scale = self._ov_scale()
            sx, sy, cur_w_px, cur_h_px = self.winfo_x(), self.winfo_y(), self.winfo_width(), self.winfo_height()
            ml, mt, mr, mb = self._current_ov_monitor(get_all_monitors())
            mw, mh = max(200, mr - ml), max(200, mb - mt)
        except Exception:
            return
        cur_w, cur_h = cur_w_px / scale, cur_h_px / scale
        if abs(cur_w - tw) < 1.5 and abs(cur_h - th) < 1.5:
            return
        center_x = sx + cur_w_px / 2.0
        mon_mid_x = ml + mw / 2.0
        anchor_center = abs(center_x - mon_mid_x) <= max(36, int(36 * scale))
        anchor_right = (not anchor_center) and (center_x > mon_mid_x)
        anchor_bottom = (sy + cur_h_px / 2.0) > (mt + mh / 2.0)
        right_edge, bottom_edge = sx + cur_w_px, sy + cur_h_px
        tw_px, th_px = int(round(tw * scale)), int(round(th * scale))
        if anchor_center:
            tx = ml + max(8, (mw - tw_px) // 2)
        elif anchor_right:
            tx = max(ml + 8, right_edge - tw_px)
        else:
            tx = sx
        ty = max(mt + 8, bottom_edge - th_px) if anchor_bottom else sy

        # Вариант А: мягкий «дышащий» переход (лёгкое притухание -> 1 атомарный resize -> плавный возврат)
        base_a = 1.0 if self._mini_hovered else self._ov_idle_alpha()
        low_a = max(0.35, base_a * 0.55)

        def _fade_back(i: int):
            if not self._overlay_mode:
                self._ov_size_anim = None
                return
            tgt = 1.0 if self._mini_hovered else self._ov_idle_alpha()
            e = 1.0 - (1.0 - i / 6.0) ** 2
            try:
                self.attributes("-alpha", min(tgt, low_a + (tgt - low_a) * e))
            except Exception:
                self._ov_size_anim = None
                return
            if i < 6:
                self._ov_size_anim = self.after(15, lambda: _fade_back(i + 1))
            else:
                self._ov_size_anim = None

        def _apply_atomic():
            if not self._overlay_mode:
                self._ov_size_anim = None
                return
            try:
                self.geometry(f"{tw}x{th}+{tx}+{ty}")
                self.update_idletasks()
            except Exception:
                self._ov_size_anim = None
                return
            self._ov_size_anim = self.after(14, lambda: _fade_back(1))

        def _fade_dip(i: int):
            if not self._overlay_mode:
                self._ov_size_anim = None
                return
            a = base_a - (base_a - low_a) * (i / 3.0)
            try:
                self.attributes("-alpha", max(0.30, a))
            except Exception:
                _apply_atomic()
                return
            if i < 3:
                self._ov_size_anim = self.after(13, lambda: _fade_dip(i + 1))
            else:
                self._ov_size_anim = self.after(10, _apply_atomic)

        _fade_dip(1)

    def _snap_ov_corner(self, corner: str, mon_rect: tuple[int, int, int, int] | None = None):
        if mon_rect is None:
            mon_rect = self._current_ov_monitor(get_all_monitors())
        ml, mt, mr, mb = mon_rect
        mw, mh = max(200, mr - ml), max(200, mb - mt)
        w, h = self.winfo_width() or self._ov_target_size[0], self.winfo_height() or self._ov_target_size[1]
        pad = 14
        if "c" in corner:
            x = ml + max(pad, (mw - w) // 2)
        elif "l" in corner:
            x = ml + pad
        else:
            x = ml + max(pad, mw - w - pad)
        y = (mt + pad) if "t" in corner else (mt + max(pad, mh - h - pad))
        self.geometry(f"+{x}+{y}")
        self._save_overlay_pos()

    def _enter_overlay(self, by_game: bool = False, from_hidden: bool = False):
        if self._overlay_mode:
            return
        if not from_hidden:
            self._save_main_position()
            self._saved_full_geom = self.geometry()
        try:
            main_x, main_y, main_w = self.winfo_x(), self.winfo_y(), self.winfo_width()
        except Exception:
            main_x, main_y, main_w = 0, 24, MAIN_W
        self._overlay_mode, self._overlay_by_game = True, by_game
        self._ui_cache.clear()
        self._ov_size_sig = None

        def _mid():
            if from_hidden:
                self._window_visible = True
                self.hw_wakeup.set()
                self.media_wakeup.set()
                self._schedule_ui_tick(1000)
                try:
                    hwnd = self._top_hwnd()
                    set_dwm_cloak(hwnd, True)
                    user32.EnableWindow(hwnd, True)
                    if user32.IsIconic(hwnd):
                        user32.ShowWindow(hwnd, SW_RESTORE)
                except Exception:
                    try:
                        self.deiconify()
                    except Exception:
                        pass
            if not self.overlay_container:
                self._build_overlay_ui()
            self.root_container.pack_forget()
            self.minsize(1, 1)
            self.overlay_container.pack(fill="both", expand=True)
            self.overrideredirect(True)
            self._set_ov_transparent(True)
            self.attributes("-topmost", True)
            self._sync_overlay_strip(allow_resize=False)
            self.media_wakeup.set()
            has_m = bool(self.media_state.get("active"))
            show_clk = bool(self.config_data.get("ov_show_clock", True)) and bool(self._tracked_pid)
            self._ov_size_sig = None
            tw, th = self._desired_ov_size(has_m, show_clock=show_clk)
            self._ov_has_music, self._ov_target_size = has_m, (tw, th)
            ox, oy = self.config_data.get("overlay_x"), self.config_data.get("overlay_y")
            if isinstance(ox, int) and isinstance(oy, int) and is_rect_on_any_monitor(ox, oy, tw, th):
                tx, ty = ox, oy
            else:
                tx = max(0, (self.winfo_screenwidth() - tw) // 2)
                ty = 24
                if is_rect_on_any_monitor(main_x + max(0, main_w - tw), main_y, tw, th):
                    tx, ty = main_x + max(0, main_w - tw), main_y
            return (tw, th, tx, ty)

        self._transition_window(None, _mid, target_alpha=self._ov_idle_alpha(), skip_fade_out=from_hidden)

    def _on_ov_enter(self, _=None):
        if self._overlay_mode:
            self._mini_hovered = True
            try:
                self.attributes("-alpha", 1.0)
            except Exception:
                pass

    def _on_ov_leave(self, _=None):
        if not self._overlay_mode:
            return
        if self._mini_dim_job:
            self.after_cancel(self._mini_dim_job)
        self._mini_dim_job = self.after(140, self._check_ov_leave)

    def _check_ov_leave(self):
        self._mini_dim_job = None
        if not (self._overlay_mode and self.overlay_strip):
            return
        px, py = self.winfo_pointerx(), self.winfo_pointery()
        wx, wy, ww, wh = self.winfo_rootx(), self.winfo_rooty(), self.winfo_width(), self.winfo_height()
        if not (wx <= px <= wx + ww and wy <= py <= wy + wh):
            self._mini_hovered = False
            if self._window_visible:
                try:
                    self.attributes("-alpha", self._ov_idle_alpha())
                except Exception:
                    pass

    def _ellipsize_ov_track(self, txt: str, max_px_phys: int) -> str:
        if not txt or max_px_phys <= 16:
            return txt
        if self._ov_track_font.measure(txt) <= max_px_phys:
            return txt
        lo, hi = 1, len(txt)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self._ov_track_font.measure(txt[:mid].rstrip() + "…") <= max_px_phys:
                lo = mid
            else:
                hi = mid - 1
        return txt[:lo].rstrip() + "…"

    def _fit_ov_track_to_canvas(self):
        """Подстраховка: если холст трека уже текста (например, на 90% или при лимите ширины), ставит многоточие без обрезки букв."""
        if not (self._overlay_mode and hasattr(self, "ov_track_cv") and self.ov_track_cv.winfo_exists()):
            return
        raw = getattr(self, "_ov_track_raw", "")
        if not raw:
            return
        try:
            cv_w = int(self.ov_track_cv.winfo_width())
            if cv_w <= 10:
                return
            scale = self._ov_scale()
            max_phys = min(int(round(460 * scale)), max(20, cv_w - 2))
            disp = self._ellipsize_ov_track(raw, max_phys)
            cur_drawn = self.ov_track_cv.itemcget(self._ov_track_tid, "text")
            if disp != self._ov_track_txt or cur_drawn != disp:
                self._ov_track_txt = disp
                self.ov_track_cv.itemconfigure(self._ov_track_tid, text=disp, fill=self.t["text_muted"])
                self.ov_track_cv.coords(self._ov_track_tid, 0, getattr(self, "_ov_track_cy", 9))
        except Exception:
            pass

    def _update_ov_track_text(self, txt: str):
        """Отображает название трека целиком и вычисляет его ширину для плавного расширения оверлея."""
        self._ov_track_raw = txt or ""
        if not (self._overlay_mode and hasattr(self, "ov_track_cv") and self.ov_track_cv.winfo_exists()):
            self._ov_track_px = 0
            return
        try:
            scale = self._ov_scale()
        except Exception:
            scale = 1.0
        max_track_px = 460
        disp = self._ellipsize_ov_track(txt, int(round(max_track_px * scale)))
        raw_px = int(round(self._ov_track_font.measure(disp) / scale))
        self._ov_track_px = raw_px
        # Если холст уже отрисован и сейчас уже, чем disp (до ресайза или при упоре в лимит), режем по реальной ширине холста
        try:
            cv_w = int(self.ov_track_cv.winfo_width())
            if cv_w > 10 and self._ov_track_font.measure(disp) > (cv_w - 2):
                disp = self._ellipsize_ov_track(txt, max(20, cv_w - 2))
        except Exception:
            pass
        cur_drawn = self.ov_track_cv.itemcget(self._ov_track_tid, "text")
        if disp != self._ov_track_txt or cur_drawn != disp:
            self._ov_track_txt = disp
            self.ov_track_cv.itemconfigure(self._ov_track_tid, text=disp, fill=self.t["text_muted"])
            self.ov_track_cv.coords(self._ov_track_tid, 0, getattr(self, "_ov_track_cy", 9))

    @staticmethod
    def _format_music_vol_text(ms: dict, pct: int | None) -> str:
        kind = str(ms.get("kind") or "").lower()
        low = str(ms.get("app_id") or "").lower()
        if kind == "spotify" or "spotify" in low:
            loc_ru, loc_en = "в Spotify", "in Spotify"
        elif kind == "yandex" or "yandex" in low:
            loc_ru, loc_en = "в Я.Музыке", "in Yandex Music"
        elif kind == "soundcloud" or "soundcloud" in low:
            loc_ru, loc_en = "в SoundCloud", "in SoundCloud"
        elif kind == "browser" or any(b in low for b in ("chrome", "firefox", "msedge", "opera", "brave", "vivaldi", "browser")):
            loc_ru, loc_en = "в браузере", "in browser"
        elif "applemusic" in low or "itunes" in low:
            loc_ru, loc_en = "в Apple Music", "in Apple Music"
        elif "vk" in low:
            loc_ru, loc_en = "в VK Музыке", "in VK Music"
        else:
            loc_ru, loc_en = "", ""
        if loc_ru:
            return L(f"Громкость музыки {loc_ru}: {pct}%", f"Music volume {loc_en}: {pct}%")
        return L(f"Громкость музыки: {pct}%", f"Music volume: {pct}%")

    def _sync_overlay_strip(self, allow_resize: bool = True):
        if not (self._overlay_mode and self.overlay_strip):
            return
        t, m, cfg = self.t, self.hw_metrics, self.config_data
        dot_col = self.current_badge[1]
        if self._ui_chg("ov_dot", dot_col):
            self.ov_dot.configure(text_color=dot_col)
        show_clk = bool(cfg.get("ov_show_clock", True)) and bool(self._tracked_pid)
        if show_clk:
            now_hm = datetime.datetime.now().strftime("%H:%M")
            if self._ui_chg("ov_clk", now_hm):
                self.ov_clock.configure(text=now_hm)
            if not self.ov_clock.winfo_manager():
                self.ov_clock.pack(side="left")
        elif self.ov_clock.winfo_manager():
            self.ov_clock.pack_forget()

        bat = m.get("battery")
        if bat and (not bat[1] or int(bat[0]) < 100):
            bpct, bchg = int(bat[0]), bool(bat[1])
            btxt = f" {bpct}%"
            bcol = t["green"] if bchg else (t["red"] if bpct <= 15 else (t["yellow"] if bpct <= 30 else t["text_muted"]))
            bucket = max(0, min(100, int(round(bpct / 5.0) * 5)))
            us = self._ov_user_scale()
            b_sc = round(self._ov_scale() * us, 2)
            bw_log, bh_log = max(16, int(round(20 * us))), max(9, int(round(11 * us)))
            ikey = (bucket, bcol, bchg, b_sc, bw_log)
            if self._ui_chg("ov_bat", (btxt, ikey)):
                bimg = self._ov_bat_icon_cache.get(ikey)
                if bimg is None:
                    pil_b = make_battery_icon(bpct, bcol, charging=bchg, scale=b_sc)
                    bimg = ctk.CTkImage(light_image=pil_b, dark_image=pil_b, size=(bw_log, bh_log))
                    self._ov_bat_icon_cache[ikey] = bimg
                self.ov_bat.configure(text=btxt, image=bimg, text_color=bcol)
            if not self.ov_bat.winfo_manager():
                self.ov_bat.pack(side="left", padx=(6 if show_clk else 0, 0))
        elif hasattr(self, "ov_bat") and self.ov_bat.winfo_manager():
            self.ov_bat.pack_forget()

        meta_needed = show_clk or (hasattr(self, "ov_bat") and bool(self.ov_bat.winfo_manager()))
        if hasattr(self, "_ov_meta"):
            if meta_needed and not self._ov_meta.winfo_manager():
                self._ov_meta.pack(side="left", expand=True, padx=(8, 4))
            elif (not meta_needed) and self._ov_meta.winfo_manager():
                self._ov_meta.pack_forget()

        parts: list[str] = []
        ct = m.get("cpu_temp")
        hot = False
        if cfg.get("ov_show_cpu", True):
            parts.append(f"CPU {m['cpu_pct']:.0f}% ({ct}°C)" if ct is not None else f"CPU {m['cpu_pct']:.0f}%")
            if ct is not None and ct >= CPU_OVERHEAT_TEMP:
                hot = True
        if cfg.get("ov_show_ram", True):
            parts.append(f"RAM {m['ram_pct']:.0f}%")
            if m["ram_pct"] >= RAM_HIGH_PCT:
                hot = True
        if cfg.get("ov_show_gpu", True) and m["gpu_available"]:
            gt = m["gpu_temp"]
            parts.append(f"GPU {m['gpu_pct']:.0f}% ({gt}°C)" if gt is not None else f"GPU {m['gpu_pct']:.0f}%")
            vram_tot = m.get("gpu_vram_total_mb", 0.0)
            vram_pct = (m.get("gpu_vram_used_mb", 0.0) * 100.0 / vram_tot) if vram_tot > 0 else 0.0
            if vram_pct >= VRAM_HIGH_PCT:
                parts.append(f"VRAM {vram_pct:.0f}%!")
                hot = True
            if gt is not None and gt >= GPU_OVERHEAT_TEMP:
                hot = True
        if cfg.get("ov_show_fps", True):
            fps_v, low1_v = m.get("fps"), m.get("fps_1low")
            if fps_v is not None:
                show_1low = bool(cfg.get("ov_show_fps_1low", False))
                parts.append(f"FPS {fps_v} (1% {low1_v})" if (show_1low and low1_v is not None) else f"FPS {fps_v}")
        hw_txt = "  •  ".join(parts) if parts else self.current_badge[0]
        vol_active = time.time() < self._ov_vol_until and (self._ov_vol_pct is not None or self._ov_vol_kind == "system")
        if vol_active:
            if self._ov_vol_kind == "low_bat":
                vol_txt = L(f"Низкий заряд: {self._ov_vol_pct}% — подключи зарядку", f"Low battery: {self._ov_vol_pct}% — plug in charger")
            elif self._ov_vol_kind == "opacity":
                vol_txt = L(f"Прозрачность оверлея: {self._ov_vol_pct}%", f"Overlay opacity: {self._ov_vol_pct}%")
            elif self._ov_vol_kind == "music":
                vol_txt = self._format_music_vol_text(self.media_state or {}, self._ov_vol_pct)
            elif self._ov_vol_kind == "system":
                vol_txt = (
                    L(f"Громкость Windows: {self._ov_vol_pct}%", f"Windows volume: {self._ov_vol_pct}%")
                    if self._ov_vol_pct is not None and self._ov_vol_pct >= 0
                    else L("Громкость Windows", "Windows volume")
                )
            else:
                vol_txt = L(f"Громкость игры: {self._ov_vol_pct}%", f"Game volume: {self._ov_vol_pct}%")
            if self._ui_chg("ov_hw", (vol_txt, "vol", self._ov_vol_kind)):
                self.ov_hw.configure(text=vol_txt, text_color=t["red"] if self._ov_vol_kind == "low_bat" else t["accent_alt"])
        elif self._ui_chg("ov_hw", (hw_txt, hot)):
            self.ov_hw.configure(text=hw_txt, text_color=t["red"] if hot else t["text_main"])

        ms = self.media_state
        show_m = bool(ms.get("active"))
        if show_m:
            art, ttl = ms.get("artist", ""), ms.get("title", "")
            playing = bool(ms.get("playing"))
            prefix = L("играет", "playing") if playing else L("на паузе", "paused")
            tr = f"{prefix} {art} – {ttl}" if art else f"{prefix} {ttl}"
            if not self.ov_track_cv.winfo_manager():
                self.ov_track_cv.pack(fill="x", pady=(3, 0))
            self._update_ov_track_text(tr)
            if self._ui_chg("ov_ply", playing):
                self.ov_play_btn.configure(image=self._ov_tk_icons["pause" if playing else "play"])
            if not self.ov_mctrls.winfo_manager():
                self.ov_mctrls.pack(side="right", padx=(2, 4), after=self._ov_rbtns)
            thumb = ms.get("thumb")
            tid = id(thumb) if thumb else None
            if not self.ov_art_box.winfo_manager():
                self.ov_art_box.pack(side="left", padx=(8, 0), pady=6, before=self._ov_left)
            if tid != self._ov_art_id:
                self._ov_art_id = tid
                if thumb:
                    p = prepare_preview_image(thumb, 38, 7)
                    self._ov_art_img = ctk.CTkImage(light_image=p, dark_image=p, size=(38, 38))
                    self.ov_art_box.configure(fg_color="transparent")
                    self.ov_art_lbl.configure(text="", image=self._ov_art_img)
                else:
                    self.ov_art_box.configure(fg_color=t["bg_input"])
                    self.ov_art_lbl.configure(text="♪", image=None, text_color=ms.get("color", t["accent_alt"]))
        else:
            if self.ov_art_box.winfo_manager():
                self.ov_art_box.pack_forget()
            if self.ov_mctrls.winfo_manager():
                self.ov_mctrls.pack_forget()
            if self.ov_track_cv.winfo_manager():
                self.ov_track_cv.pack_forget()
            self._ov_art_id = None
            self._ov_track_txt = ""
            self._ov_track_raw = ""
            self._ov_track_px = 0

        self._ov_has_music = show_m
        if allow_resize and not vol_active:
            tw, th = self._desired_ov_size(show_m, hw_txt, show_clk)
            self._animate_overlay_size(tw, th)

    def _set_ov_fs_hidden(self, hidden: bool, instant: bool = False):
        if self._ov_fs_hidden == hidden and not (instant and self._ov_fs_anim):
            return
        if self._ov_fs_anim:
            self.after_cancel(self._ov_fs_anim)
            self._ov_fs_anim = None
        self._ov_fs_hidden = hidden
        try:
            hwnd = self._top_hwnd()
        except Exception:
            return

        if instant:
            try:
                ex = user32.GetWindowLongW(hwnd, -20)
                if hidden:
                    user32.SetWindowLongW(hwnd, -20, ex | 0x00000020)
                    set_dwm_cloak(hwnd, True)
                else:
                    user32.SetWindowLongW(hwnd, -20, ex & ~0x00000020)
                    if self._ov_fs_base_pos:
                        bx, by = self._ov_fs_base_pos
                        self.geometry(f"+{bx}+{by}")
                    set_dwm_cloak(hwnd, False)
                    self.attributes("-alpha", 1.0 if self._mini_hovered else self._ov_idle_alpha())
            except Exception:
                pass
            if not hidden:
                self._ov_fs_base_pos = None
            return

        if self._ov_fs_base_pos is None:
            try:
                self._ov_fs_base_pos = (self.winfo_x(), self.winfo_y())
            except Exception:
                self._ov_fs_base_pos = None
        base_pos = self._ov_fs_base_pos
        slide_dy = -8

        if hidden:
            try:
                start_a = float(self.attributes("-alpha"))
            except Exception:
                start_a = self._ov_idle_alpha()
            out_steps = 8

            def _fs_out(i: int):
                if not self._overlay_mode or not self._ov_fs_hidden:
                    self._ov_fs_anim = None
                    return
                t_k = min(1.0, i / float(out_steps))
                a = start_a * ((1.0 - t_k) ** 2)
                try:
                    if base_pos:
                        cy = int(round(base_pos[1] + slide_dy * t_k))
                        self.geometry(f"+{base_pos[0]}+{cy}")
                    self.attributes("-alpha", max(0.0, a))
                except Exception:
                    self._ov_fs_anim = None
                    return
                if i < out_steps:
                    self._ov_fs_anim = self.after(13, lambda: _fs_out(i + 1))
                else:
                    self._ov_fs_anim = None
                    try:
                        ex = user32.GetWindowLongW(hwnd, -20)
                        user32.SetWindowLongW(hwnd, -20, ex | 0x00000020)
                        set_dwm_cloak(hwnd, True)
                        if base_pos:
                            self.geometry(f"+{base_pos[0]}+{base_pos[1]}")
                    except Exception:
                        pass

            _fs_out(1)
        else:
            target_a = 1.0 if self._mini_hovered else self._ov_idle_alpha()
            in_steps = 12
            try:
                ex = user32.GetWindowLongW(hwnd, -20)
                user32.SetWindowLongW(hwnd, -20, ex & ~0x00000020)
                if base_pos:
                    self.geometry(f"+{base_pos[0]}+{base_pos[1] + slide_dy}")
                self.attributes("-alpha", 0.0)
                set_dwm_cloak(hwnd, False)
            except Exception:
                pass

            def _fs_in(i: int):
                if not self._overlay_mode or self._ov_fs_hidden:
                    self._ov_fs_anim = None
                    return
                t_k = min(1.0, i / float(in_steps))
                e = 1.0 - (1.0 - t_k) ** 3
                try:
                    if base_pos:
                        cy = int(round(base_pos[1] + slide_dy * (1.0 - e)))
                        self.geometry(f"+{base_pos[0]}+{cy}")
                    self.attributes("-alpha", max(0.02, min(target_a, target_a * e)))
                except Exception:
                    self._ov_fs_anim = None
                    return
                if i < in_steps:
                    self._ov_fs_anim = self.after(13, lambda: _fs_in(i + 1))
                else:
                    self._ov_fs_anim = None
                    try:
                        if base_pos:
                            self.geometry(f"+{base_pos[0]}+{base_pos[1]}")
                        self.attributes("-alpha", 1.0 if self._mini_hovered else self._ov_idle_alpha())
                    except Exception:
                        pass
                    self._ov_fs_base_pos = None

            _fs_in(1)

    def _exit_overlay(self):
        if not self._overlay_mode:
            return
        if self._ov_fs_hidden or self._ov_fs_anim:
            self._set_ov_fs_hidden(False, instant=True)
        if self._ov_size_anim:
            self.after_cancel(self._ov_size_anim)
            self._ov_size_anim = None
        self._save_overlay_pos()
        self._overlay_mode = self._overlay_by_game = self._mini_hovered = False
        self._ov_art_id = None
        self._ov_track_txt = ""
        self._ov_track_raw = ""
        self._ov_track_px = 0
        self._ov_size_sig = None
        self._launcher_pid = self._launcher_gone_since = None
        self._launcher_exe_name = ""
        try:
            _, xs, ys = self._saved_full_geom.split("+")
            target = (MAIN_W, MAIN_H, int(xs), int(ys))
        except Exception:
            target = (MAIN_W, MAIN_H, self.winfo_x(), self.winfo_y())

        def _mid():
            self._set_ov_transparent(False)
            if self.overlay_container:
                self.overlay_container.destroy()
                self.overlay_container = self.overlay_strip = None
            self.overrideredirect(False)
            self.update_idletasks()
            self.attributes("-topmost", False)
            self.minsize(MAIN_W, MAIN_H)
            self.resizable(False, False)
            apply_dwm_style(self, self.t["bg_main"])
            self._apply_sharp_icon()
            self.root_container.pack(fill="both", expand=True)
            self._sync_all_dashboards()

        self._transition_window(target, _mid, target_alpha=1.0)

    def open_overlay_from_tray(self):
        if self._overlay_mode:
            if not self._window_visible:
                self.show_window(False)
            return
        if not self._window_visible:
            self._enter_overlay(False, from_hidden=True)
        else:
            self._enter_overlay(False)

    def _save_overlay_pos(self):
        if self._overlay_mode:
            self.config_data.update({"overlay_x": int(self.winfo_x()), "overlay_y": int(self.winfo_y())})
            save_json(CONFIG_PATH, self.config_data)

    # ==================== ЗАГРУЗКА / СОХРАНЕНИЕ / ДЕЙСТВИЯ ====================
    def _load_fields_from_config(self):
        self._loading_fields = True
        try:
            c = self.config_data
            self._set_entry(self.details_entry, str(c.get("details", "")))
            self._set_entry(self.state_entry, str(c.get("state", "")))
            self.btn_en_var.set(bool(c.get("button_enabled", False)))
            for w in (self.btn1_lbl, self.btn1_url, self.btn2_lbl, self.btn2_url):
                w.configure(state="normal")
            self._set_entry(self.btn1_lbl, str(c.get("button_label", "")))
            self._set_entry(self.btn1_url, str(c.get("button_url", "")))
            self._set_entry(self.btn2_lbl, str(c.get("button2_label", "")))
            self._set_entry(self.btn2_url, str(c.get("button2_url", "")))
            self._sync_btn_fields()

            self.music_rpc_var.set(bool(c.get("music_rpc_enabled", False)))
            self._set_entry(self.game_exe_entry, str(c.get("game_exe_path", "")))
            self._set_entry(self.procs_entry, ", ".join(c.get("process_names", [])))
            self.boost_var.set(bool(c.get("auto_boost_priority", True)))
            self.auto_launch_var.set(bool(c.get("auto_launch_on_start", False)))
            self.ret_ov_var.set(bool(c.get("return_from_overlay_on_exit", True)))
            self.min_tray_var.set(bool(c.get("minimize_to_tray", True)))
            self.start_min_var.set(bool(c.get("start_minimized", False)))
            self.auto_upd_var.set(bool(c.get("auto_check_updates", True)))
            self.alttab_mute_var.set(bool(c.get("auto_mute_alttab", False)))
            self.fps_mon_var.set(bool(c.get("fps_monitor_enabled", False)))
            self._update_fps_status_ui()
            self.hk_overlay_btn.configure(text=L("Выключено", "Off") if c.get("overlay_hotkey_label", "") in ("", "Выключено", "Off") else c.get("overlay_hotkey_label", ""))
            self.hk_screenshot_btn.configure(text=L("Выключено", "Off") if c.get("screenshot_hotkey_label", "") in ("", "Выключено", "Off") else c.get("screenshot_hotkey_label", ""))
            self._update_pause_label()

            op = max(35, min(100, int(c.get("overlay_opacity", 75))))
            self.ov_op_slider.set(op)
            if hasattr(self, "ov_scale_btns"):
                os_v = int(c.get("overlay_scale", 100))
                self._update_pill_styles(self.ov_scale_btns, str(os_v if os_v in (90, 100, 115) else 100))
            self._apply_ov_user_scale()
            self.ov_op_lbl.configure(text=L(f"Прозрачность оверлея в покое: {op}%", f"Overlay idle opacity: {op}%"))
            self._select_icon(c.get("icon_key", "gta6_vi"), False)
            self._sync_launch_btns()
            self._update_music_status_label()
        finally:
            self._loading_fields = False

    def _sync_btn_fields(self, animate: bool = False):
        t = self.t
        en = bool(self.btn_en_var.get())
        b2 = bool(self.config_data.get("button2_enabled", False)) and en
        st, fg, tc = ("normal", t["bg_input"], t["text_main"]) if en else ("disabled", t["bg_main"], t["text_muted"])
        for w in (self.btn1_lbl, self.btn1_url, self.btn2_lbl, self.btn2_url):
            w.configure(state=st, fg_color=fg, text_color=tc)
        self.btn2_toggle.configure(
            state="normal" if en else "disabled",
            text=L("− 2-я", '− 2nd') if b2 else L("+ 2-я", '+ 2nd'),
            fg_color=t["accent"] if b2 else t["bg_main"],
            text_color=t["accent_text"] if b2 else t["text_muted"],
        )
        if self._b2_anim_job:
            self.after_cancel(self._b2_anim_job)
            self._b2_anim_job = None
        sc = self._ov_scale()
        req_b2 = self.btn2_frame.winfo_reqheight()
        target_h = max(int(round(40 * sc)), req_b2 + int(round(4 * sc))) if b2 else 0
        mapped = self.btn2_wrap.winfo_ismapped()
        if not animate:
            if b2:
                self.btn2_wrap.pack_propagate(True)
                if not mapped:
                    self.btn2_wrap.pack(fill="x", padx=8, pady=(0, 2), before=self.music_rpc_card)
                if not self.btn2_frame.winfo_ismapped():
                    self.btn2_frame.pack(fill="x", expand=False, pady=(2, 0))
            elif mapped:
                self.btn2_frame.pack_forget()
                self.btn2_wrap.pack_forget()
            self._validate_rpc_buttons()
            return

        start_h = max(int(self.btn2_wrap.winfo_height()), int(self.btn2_wrap.cget("height"))) if mapped else 0
        # Прячем поля ввода на время движения спейсера, чтобы CTkEntry никогда не наезжали на карточку музыки
        self.btn2_wrap.pack_propagate(False)
        self.btn2_frame.pack_forget()
        if b2 and not mapped:
            self.btn2_wrap.configure(height=1)
            self.btn2_wrap.pack(fill="x", padx=8, pady=(0, 2), before=self.music_rpc_card)
        if start_h == target_h:
            if b2:
                self.btn2_wrap.pack_propagate(True)
                self.btn2_frame.pack(fill="x", expand=False, pady=(2, 0))
            self._validate_rpc_buttons()
            return

        steps = 10

        def _step(i: int):
            e = 1.0 - (1.0 - i / steps) ** 4
            h = max(0, int(round(start_h + (target_h - start_h) * e)))
            try:
                if i >= steps:
                    self._b2_anim_job = None
                    if b2:
                        self.btn2_wrap.configure(height=target_h)
                        self.btn2_frame.pack(fill="x", expand=False, pady=(2, 0))
                        self.btn2_wrap.pack_propagate(True)
                    else:
                        self.btn2_wrap.pack_forget()
                    self._validate_rpc_buttons()
                else:
                    self.btn2_wrap.configure(height=max(1, h))
                    self._b2_anim_job = self.after(10, lambda: _step(i + 1))
            except Exception:
                self._b2_anim_job = None

        _step(1)

    def _on_btn_toggle(self):
        self._sync_btn_fields(animate=True)
        self._on_instant_chg()

    def _toggle_btn2(self):
        self.config_data["button2_enabled"] = not bool(self.config_data.get("button2_enabled", False))
        self._sync_btn_fields(animate=True)
        self._on_instant_chg()

    def _on_alttab_mute_toggle(self):
        self._on_instant_chg()
        if not self.alttab_mute_var.get() and self._alttab_muted and self._tracked_pid:
            self._alttab_muted = False
            threading.Thread(target=self._audio_ctrl.set_mute, args=(self._tracked_pid, self._tracked_name, False), daemon=True).start()

    def _on_fps_toggle(self):
        self._on_instant_chg()
        self._update_fps_status_ui()
        self.hw_wakeup.set()

    def _toggle_ov_metric(self, key: str):
        cur = bool(self.config_data.get(key, DEFAULT_CONFIG.get(key, True)))
        self.config_data[key] = not cur
        t = self.t
        on = self.config_data[key]
        if key in getattr(self, "ov_metric_btns", {}):
            self.ov_metric_btns[key].configure(
                fg_color=t["accent"] if on else "transparent",
                hover_color=t["accent_hover"] if on else t["bg_hover"],
                text_color=t["accent_text"] if on else t["text_muted"],
            )
        self._schedule_save_config(350)
        if self._overlay_mode:
            self._sync_overlay_strip(allow_resize=True)
        self._flash_saved()

    @staticmethod
    def _tr_status_str(s: str) -> str:
        pairs = (
            ("Ожидание", "Waiting"),
            ("Ожидание запуска игры", "Waiting for game"),
            ("В игре (RPC)", "In Game (RPC)"),
            ("Тест RPC", "Test RPC"),
            ("Скрыто", "Hidden"),
            ("Активность скрыта", "Activity hidden"),
            ("Отошёл (AFK)", "Away (AFK)"),
            ("Нет Discord", "No Discord"),
            ("Discord не запущен", "Discord not running"),
            ("Нет App ID", "No App ID"),
            ("Укажи App ID", "Set App ID"),
            ("Сбой RPC", "RPC Fail"),
            ("Ошибка RPC", "RPC Error"),
        )
        en = (get_lang() == "en")
        for ru_s, en_s in pairs:
            if s in (ru_s, en_s):
                return en_s if en else ru_s
        if s.startswith("Активен (") and en:
            return "Active (" + s[len("Активен ("):]
        if s.startswith("Active (") and not en:
            return "Активен (" + s[len("Active ("):]
        return s

    def _retranslate_status(self):
        bt, bc = self.current_badge
        self.current_badge = (self._tr_status_str(bt), bc)
        self.status_text = self._tr_status_str(self.status_text)
        if getattr(self, "_base_status_args", None):
            ts, b_t, ck, tip = self._base_status_args
            self._base_status_args = (ts, self._tr_status_str(b_t), ck, self._tr_status_str(tip))
            try:
                self.tray_icon.set_state(ts, f"VODKA GTA RPC – {self._base_status_args[3]}")
            except Exception:
                pass

    def _rebuild_main_ui(self, restore_tab: bool = True, update_chrome: bool = False):
        def _do_rebuild():
            hwnd = self._top_hwnd()
            if self._window_visible:
                try:
                    self.attributes("-alpha", 0.0)
                    set_dwm_cloak(hwnd, True)
                except Exception:
                    pass
            try:
                cur_tab = self._active_tab_idx
                self._retranslate_status()
                self._preset_imgs.clear()
                self._build_ui()
                self._load_fields_from_config()
                self._refresh_process_list()
                self._apply_preset_thumbs()
                self._sync_all_dashboards()
                self._render_history_ui()
                if update_chrome:
                    apply_dwm_style(self, self.t["bg_main"])
                    self.tray_icon.update_icon_set(build_tray_icon_set(self.t["tray_idle"]))
                if self.tray_popup is not None:
                    try:
                        self.tray_popup.destroy()
                    except Exception:
                        pass
                    self.tray_popup = None
                if restore_tab:
                    self._select_tab(cur_tab, animate=False)
                self.update_idletasks()
                self.update()
                gc.collect()
            finally:
                if self._window_visible:
                    try:
                        set_dwm_cloak(self._top_hwnd(), False)
                    except Exception:
                        pass
                    self._fade_in_main()
                self._apply_sharp_icon()
                self.after(60, self._apply_sharp_icon)

        if not self._window_visible:
            _do_rebuild()
            return

        out_steps = 7
        def _fade_out(i: int = 1):
            t_k = min(1.0, i / float(out_steps))
            try:
                self.attributes("-alpha", max(0.0, (1.0 - t_k) ** 2))
            except Exception:
                _do_rebuild()
                return
            if i < out_steps:
                self.after(12, lambda: _fade_out(i + 1))
            else:
                self.after(10, _do_rebuild)

        _fade_out(1)

    def _on_lang_chg(self, lang: str):
        lang = "en" if str(lang).lower().startswith("en") else "ru"
        if self.config_data.get("lang", "ru") == lang:
            return
        target_name = "English" if lang == "en" else "Русский"

        def _apply():
            self._capture_ui_to_config()
            self.config_data["lang"] = lang
            set_lang(lang)
            self._flush_save_config()
            self._rebuild_main_ui(restore_tab=True, update_chrome=False)
            self.wakeup_event.set()
            self._flash_saved()

        self._show_confirm_dialog(
            title=L("Смена языка – VODKA GTA RPC", "Change Language – VODKA GTA RPC"),
            heading=L("Смена языка интерфейса", "Change Interface Language"),
            body=L(
                f"Переключить язык интерфейса на {target_name}? Окно ненадолго погаснет и откроется снова уже на новом языке.",
                f"Switch interface language to {target_name}? The window will briefly fade out and reopen in the new language.",
            ),
            ok_text=L("Применить", "Apply"),
            cancel_text=L("Отмена", "Cancel"),
            on_ok=_apply,
            ok_style="accent",
        )

    def _on_ov_op_slide(self, val):
        pct = max(35, min(100, int(round(float(val) / 5.0) * 5)))
        self.ov_op_lbl.configure(text=L(f"Прозрачность оверлея в покое: {pct}%", f"Overlay idle opacity: {pct}%"))
        if self._loading_fields or self.config_data.get("overlay_opacity") == pct:
            return
        self.config_data["overlay_opacity"] = pct
        self._schedule_save_config(350)
        self._flash_saved()

    def _update_fps_status_ui(self):
        if not hasattr(self, "fps_status_lbl"):
            return
        t = self.t
        exe = self._fps_mon.refresh_exe()
        adm = is_admin()
        en = bool(self.fps_mon_var.get())
        if not en:
            txt = L("✓ PresentMon установлен • выключено (нулевая нагрузка)", '✓ PresentMon installed • off (zero overhead)') if exe else L("Выключено – нулевая нагрузка на ПК.", 'Off – zero PC overhead.')
            col = t["text_muted"]
        elif exe and adm:
            txt, col = L("✓ PresentMon установлен • права админа активны (готово к работе)", '✓ PresentMon installed • Admin active (ready)'), t["green"]
        elif not exe and not adm:
            txt, col = L("Нужно скачать PresentMon.exe и запустить программу от имени администратора.", 'Download PresentMon.exe and restart as Administrator.'), t["yellow"]
        elif not exe:
            txt, col = L("Права админа есть – осталось скачать PresentMon.exe кнопкой ниже.", 'Admin active – download PresentMon.exe below.'), t["yellow"]
        else:
            txt, col = L("✓ PresentMon установлен – для чтения FPS перезапусти программу от админа.", '✓ PresentMon installed – restart as Admin to read FPS.'), t["yellow"]
        self.fps_status_lbl.configure(text=txt, text_color=col)

        self.fps_dl_btn.pack_forget()
        self.fps_adm_btn.pack_forget()
        if not exe:
            self.fps_dl_btn.configure(text=L("Скачать PresentMon", 'Download PresentMon'), state="normal")
            self.fps_dl_btn.pack(side="left", padx=(0, 6))
        if not adm:
            self.fps_adm_btn.configure(text=L("Запустить от админа", 'Run as Admin'), state="normal")
            self.fps_adm_btn.pack(side="left")
        if exe and adm:
            self.fps_btns_row.pack_forget()
        else:
            if not self.fps_btns_row.winfo_manager():
                self.fps_btns_row.pack(fill="x", padx=12, pady=(0, 9))


    def _download_presentmon(self):
        self.fps_dl_btn.configure(state="disabled", text=L("Скачиваю...", 'Downloading...'))

        def _worker():
            ok, info = download_presentmon_exe(get_data_dir())

            def _done():
                if ok:
                    self._log(L("Intel PresentMon успешно скачан", 'Intel PresentMon downloaded successfully'))
                    self._fps_mon.refresh_exe()
                else:
                    self._log(L(f"Ошибка загрузки PresentMon: {info}", f"PresentMon download error: {info}"))
                    webbrowser.open("https://github.com/GameTechDev/PresentMon/releases/latest")
                self._update_fps_status_ui()
                self.hw_wakeup.set()

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def _restart_as_admin(self):
        save_json(CONFIG_PATH, self.config_data)
        if restart_as_admin():
            self._quit_app()
        else:
            self._log(L("Запуск от имени администратора отменён", 'Run as Administrator cancelled'))

    def _on_music_rpc_toggle(self):
        self._on_instant_chg()
        en = bool(self.music_rpc_var.get())
        self._update_music_status_label()
        for d in self._active_dashes():
            d.update_music(self.media_state, en)

    def _update_music_status_label(self):
        t, m = self.t, self.media_state
        rpc_on = bool(self.config_data.get("music_rpc_enabled"))
        if not rpc_on:
            txt = L("Статус: выключено (Spotify показан в программе)", 'Status: off (Spotify shown in app)') if (m.get("active") and m.get("kind") == "spotify") else L("Статус: выключено", 'Status: off')
            col = t["text_muted"]
        elif not m.get("active"):
            txt, col = L("Статус: ожидание трека...", 'Status: waiting for track...'), t["text_muted"]
        elif m.get("kind") == "spotify":
            txt, col = L("Статус: Spotify в программе (в Discord не отправляется)", 'Status: Spotify in app (handled natively by Discord)'), t["yellow"]
        elif not m.get("playing"):
            txt, col = L("Статус: на паузе", 'Status: paused'), t["text_muted"]
        else:
            art, ttl = m.get("artist", ""), m.get("title", "")
            track = f"{art} – {ttl}" if art else ttl
            tr_short = (track[:52] + "…") if len(track) > 52 else track
            if (self._tracked_pid is not None or self.force_test_mode) and not self.paused_mode:
                txt, col = L(f"В Discord: {tr_short}", f"In Discord: {tr_short}"), t["green"]
            else:
                txt, col = L(f"В программе: {tr_short}", f"In app: {tr_short}"), t["accent_alt"]
        if self._ui_chg("m_rpc_st", (txt, col)):
            try:
                self.music_rpc_status_lbl.configure(text=txt, text_color=col)
            except Exception:
                pass

    @staticmethod
    def _is_valid_rpc_url(url: str) -> bool:
        u = url.strip()
        if not u or len(u) > 512 or not u.isascii() or any(ch.isspace() or ord(ch) < 32 for ch in u):
            return False
        try:
            parts = urllib.parse.urlsplit(u)
        except Exception:
            return False
        if parts.scheme not in ("http", "https") or not parts.netloc:
            return False
        host = parts.hostname or ""
        return bool(re.fullmatch(r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,24}", host))

    def _validate_rpc_buttons(self):
        t = self.t
        en = bool(self.btn_en_var.get()) if hasattr(self, "btn_en_var") else False
        b2 = en and bool(self.config_data.get("button2_enabled", False))
        for active, le, ue in (
            (en, getattr(self, "btn1_lbl", None), getattr(self, "btn1_url", None)),
            (b2, getattr(self, "btn2_lbl", None), getattr(self, "btn2_url", None)),
        ):
            if le is None or ue is None:
                continue
            try:
                if not active:
                    le.configure(border_color=t["border"])
                    ue.configure(border_color=t["border"])
                    continue
                lv, uv = le.get().strip(), ue.get().strip()
                bad_lbl = len(lv) > 32
                bad_url = (bool(uv) and not self._is_valid_rpc_url(uv)) or (bool(lv) and not uv)
                le.configure(border_color=t["red"] if bad_lbl else t["border"])
                ue.configure(border_color=t["red"] if bad_url else t["border"])
            except Exception:
                pass

    def _on_text_edit(self, _=None):
        self._validate_rpc_buttons()
        self._update_preview_text()
        if not self._loading_fields:
            self._schedule_autosave(700, True)

    def _on_instant_chg(self):
        self._update_preview_text()
        if not self._loading_fields:
            self._commit_autosave(True)

    def _schedule_autosave(self, ms=700, badge=True):
        if self._autosave_job:
            self.after_cancel(self._autosave_job)
        self._autosave_job = self.after(ms, lambda: self._commit_autosave(badge))

    def _commit_autosave(self, badge=True):
        self._autosave_job = None
        if self._loading_fields:
            return
        self._capture_ui_to_config()
        save_json(CONFIG_PATH, self.config_data)
        self._sync_launch_btns()
        self.config_dirty = True
        self.wakeup_event.set()
        self.media_wakeup.set()
        if badge:
            self._flash_saved()

    def _capture_ui_to_config(self):
        self.config_data.update({
            "details": self.details_entry.get().strip(),
            "state": self.state_entry.get().strip(),
            "icon_key": self.selected_icon_key,
            "button_enabled": bool(self.btn_en_var.get()),
            "button_label": self.btn1_lbl.get().strip(),
            "button_url": self.btn1_url.get().strip(),
            "button2_label": self.btn2_lbl.get().strip(),
            "button2_url": self.btn2_url.get().strip(),
            "music_rpc_enabled": bool(self.music_rpc_var.get()),
            "process_names": [p.strip() for p in self.procs_entry.get().split(",") if p.strip()] or list(DEFAULT_CONFIG["process_names"]),
            "game_exe_path": self.game_exe_entry.get().strip(),
            "auto_boost_priority": bool(self.boost_var.get()),
            "auto_launch_on_start": bool(self.auto_launch_var.get()),
            "return_from_overlay_on_exit": bool(self.ret_ov_var.get()),
            "auto_check_updates": bool(self.auto_upd_var.get()),
            "auto_mute_alttab": bool(self.alttab_mute_var.get()),
            "fps_monitor_enabled": bool(self.fps_mon_var.get()),
            "minimize_to_tray": bool(self.min_tray_var.get()),
            "start_minimized": bool(self.start_min_var.get()),
        })

    def _flash_saved(self):
        if self._saved_job:
            self.after_cancel(self._saved_job)
        try:
            self.saved_badge.configure(text=L("Сохранено", 'Saved'))
            self._saved_job = self.after(1400, lambda: self.saved_badge.configure(text=""))
        except Exception:
            pass

    def _set_start_act(self, k):
        self.config_data["on_game_start"] = k
        self._update_pill_styles(self.start_act_btns, k)
        self._commit_autosave(True)

    def _on_theme_chg(self, key):
        if key not in THEMES or key == self.config_data.get("theme"):
            return
        target_name = THEMES[key]["label"]

        def _apply():
            self._capture_ui_to_config()
            self.config_data["theme"] = key
            self.t = THEMES[key]
            self._ov_bat_icon_cache.clear()
            save_json(CONFIG_PATH, self.config_data)
            self._rebuild_main_ui(restore_tab=True, update_chrome=True)
            self._flash_saved()

        self._show_confirm_dialog(
            title=L("Смена темы – VODKA GTA RPC", "Change Theme – VODKA GTA RPC"),
            heading=L("Смена темы оформления", "Change Interface Theme"),
            body=L(
                f"Переключить оформление на «{target_name}»? Окно ненадолго погаснет и откроется снова уже в новой теме.",
                f"Switch theme to «{target_name}»? The window will briefly fade out and reopen in the new theme.",
            ),
            ok_text=L("Применить", "Apply"),
            cancel_text=L("Отмена", "Cancel"),
            on_ok=_apply,
            ok_style="accent",
        )

    def _select_icon(self, key, save_dirty=True):
        t = self.t
        self.selected_icon_key = key if key in self.icon_cards else ICON_PRESETS[0]["key"]
        for k, b in self.icon_cards.items():
            b.configure(border_color=t["accent"] if k == self.selected_icon_key else t["border"],
                        fg_color=t["selected_bg"] if k == self.selected_icon_key else t["bg_input"])
        self._apply_selected_icon()
        if save_dirty:
            self.config_data["icon_key"] = self.selected_icon_key
            save_json(CONFIG_PATH, self.config_data)
            self.config_dirty = True
            self.wakeup_event.set()
            self._flash_saved()

    def _load_assets_worker(self):
        name, imgs, ic = fetch_discord_assets_bundle(get_client_id(self.config_data))
        self.after(0, lambda: self._on_assets_loaded(name, imgs, ic))

    def _on_assets_loaded(self, name, imgs, ic):
        if name:
            self.discord_app_name = name
            self._update_preview_text()
        self.preset_pil_images, self.discord_app_icon = imgs, ic
        self._apply_preset_thumbs()
        self._apply_selected_icon()
        trim_working_set()

    def _apply_preset_thumbs(self):
        self._preset_imgs.clear()
        for pr in ICON_PRESETS:
            im = self.preset_pil_images.get(pr["key"])
            if im:
                th = prepare_preview_image(im, 36, 7)
                ci = ctk.CTkImage(light_image=th, dark_image=th, size=(36, 36))
                self._preset_imgs[pr["key"]] = ci
                self.icon_cards[pr["key"]].configure(image=ci)

    def _apply_selected_icon(self):
        im = self.preset_pil_images.get(self.selected_icon_key) or self.discord_app_icon
        for d in self._active_dashes():
            d.apply_icon(im)

    def _update_preview_timer(self):
        txt = format_duration(int(time.time() - self._rpc_active_start)) if self._rpc_active_start else "00:00"
        for d in self._active_dashes():
            d.update_timer(txt)

    def _update_preview_text(self):
        b1_on = bool(self.btn_en_var.get())
        b2_on = b1_on and bool(self.config_data.get("button2_enabled", False))
        for d in self._active_dashes():
            d.update_preview(self.discord_app_name or FIXED_LARGE_TEXT, self.details_entry.get().strip(),
                             self.state_entry.get().strip(), True,
                             b1_on, self.btn1_lbl.get().strip(), b2_on, self.btn2_lbl.get().strip())
        self._update_preview_timer()

    def _get_preview_tooltip(self, idx: int) -> str:
        u = (self.btn1_url if idx == 1 else self.btn2_url).get().strip()
        return L(f"Ссылка: {u}", f"Link: {u}") if u.startswith(("http://", "https://")) else L("Укажи ссылку (https://...)", "Enter link (https://...)")

    def _open_preview_url(self, idx: int):
        u = (self.btn1_url if idx == 1 else self.btn2_url).get().strip()
        if u.startswith(("http://", "https://")):
            webbrowser.open(u)

    def _sync_all_dashboards(self):
        self._apply_selected_icon()
        self._update_preview_text()
        self._update_preview_timer()
        self._update_stats_ui()
        self._render_hw_ui()
        m_en = bool(self.config_data.get("music_rpc_enabled", False))
        for d in self._active_dashes():
            d.update_music(self.media_state, m_en)
        self._update_music_status_label()

    # --- Глобальные хоткеи (Оверлей и Скриншот) ---
    def _update_pause_label(self):
        self.pause_sw.configure(text=L("Скрыть активность", "Hide Activity"))

    def _on_global_hotkey(self, hid: int):
        if hid == 2:
            self._toggle_overlay_anywhere()
        elif hid == 3:
            self._take_screenshot_anywhere()

    def _open_screenshots_dir(self):
        d = get_screenshots_dir()
        os.makedirs(d, exist_ok=True)
        os.startfile(d)

    def _restore_ov_after_screenshot(self):
        if not (self._overlay_mode and self._window_visible):
            return
        try:
            if hasattr(self, "ov_track_cv") and self.ov_track_cv.winfo_exists() and self._ov_track_txt:
                self.ov_track_cv.itemconfigure(self._ov_track_tid, text=self._ov_track_txt, fill=self.t["text_muted"])
                self.ov_track_cv.coords(self._ov_track_tid, 0, 9)
                self.ov_track_cv.update_idletasks()
            self._sync_overlay_strip(allow_resize=False)
        except Exception:
            pass

    def _take_screenshot_anywhere(self):
        pid = self._tracked_pid
        save_dir = get_screenshots_dir()
        fmt = "png"
        hide_ov = bool(self._overlay_mode and self._window_visible)
        hwnd = self._top_hwnd() if hide_ov else 0

        def _worker():
            if hide_ov:
                set_dwm_cloak(hwnd, True)
                time.sleep(0.055)
            try:
                ok, info = take_game_screenshot(pid, save_dir, fmt=fmt)
            finally:
                if hide_ov and self._window_visible:
                    set_dwm_cloak(hwnd, False)
                    try:
                        self.after(30, self._restore_ov_after_screenshot)
                    except Exception:
                        pass
            if ok:
                play_screenshot_sound()
                clipped = info.endswith("|clip")
                path = info[:-5] if clipped else info
                self._log(L(f"Скриншот сохранён: {os.path.basename(path)}", f"Screenshot saved: {os.path.basename(path)}") + (L(" (в буфере)", " (copied)") if clipped else ""))
            else:
                self._log(L(f"Ошибка скриншота: {info}", f"Screenshot error: {info}"))

        threading.Thread(target=_worker, daemon=True).start()

    def _toggle_overlay_anywhere(self):
        if self._window_visible and self._overlay_mode:
            self.hide_to_tray()
        elif not self._window_visible:
            self.open_overlay_from_tray()
        else:
            self._enter_overlay(False)

    def _start_hk_rec(self, kind: str = "overlay"):
        if self._recording_hk == kind:
            self._cancel_hk_rec()
            return
        if self._recording_hk:
            self._cancel_hk_rec()
        self._recording_hk = kind
        self.hk_btns[kind].configure(text=L("Нажми сочетание...", 'Press keys...'), fg_color=self.t["selected_bg"], border_color=self.t["accent"])
        self.bind("<KeyPress>", self._on_hk_press)
        self.focus_force()

    def _cancel_hk_rec(self):
        kind = self._recording_hk
        self._recording_hk = None
        self.unbind("<KeyPress>")
        if kind and kind in self.hk_btns:
            self.hk_btns[kind].configure(text=(L("Выключено", "Off") if self.config_data.get(f"{kind}_hotkey_label", "") in ("", "Выключено", "Off") else self.config_data.get(f"{kind}_hotkey_label", "")),
                                         fg_color=self.t["bg_main"], border_color=self.t["border"])

    def _on_hk_press(self, ev):
        kind = self._recording_hk
        if not kind:
            return
        vk = int(getattr(ev, "keycode", 0))
        if vk == 0x1B:
            self._cancel_hk_rec()
            return
        if vk in MODIFIER_VKS or vk not in VK_NAMES:
            return
        ctrl, shift, alt = (bool(user32.GetAsyncKeyState(k) & 0x8000) for k in (VK_CONTROL, VK_SHIFT, VK_MENU))
        if not (ctrl or shift or alt) and not (0x70 <= vk <= 0x7B):
            self.hk_btns[kind].configure(text=L("Нужен Ctrl/Alt/Shift!", 'Need Ctrl/Alt/Shift!'))
            return
        mods = MOD_NOREPEAT | (MOD_CONTROL if ctrl else 0) | (MOD_ALT if alt else 0) | (MOD_SHIFT if shift else 0)
        lbl = " + ".join(([p for p, ok in (("Ctrl", ctrl), ("Alt", alt), ("Shift", shift)) if ok]) + [VK_NAMES[vk]])
        for other in ("overlay", "screenshot"):
            if other != kind and self.config_data.get(f"{other}_hotkey_mods") == mods and self.config_data.get(f"{other}_hotkey_vk") == vk:
                self.config_data.update({f"{other}_hotkey_label": "Выключено", f"{other}_hotkey_mods": 0, f"{other}_hotkey_vk": 0})
                if other in self.hk_btns:
                    self.hk_btns[other].configure(text=L("Выключено", "Off"))
                self.tray_icon.set_hotkey(HK_IDS.get(other, 2), 0, 0)
                self._log(L(f"Хоткей {lbl} снят с дублирующего действия", f"Hotkey {lbl} cleared from duplicate action"))
        self.config_data.update({f"{kind}_hotkey_label": lbl, f"{kind}_hotkey_mods": mods, f"{kind}_hotkey_vk": vk})
        save_json(CONFIG_PATH, self.config_data)
        self._cancel_hk_rec()
        self.tray_icon.set_hotkey(HK_IDS.get(kind, 2), mods, vk)
        self._flash_saved()

    def _clear_hk(self, kind: str = "overlay"):
        if self._recording_hk == kind:
            self._cancel_hk_rec()
        self.config_data.update({f"{kind}_hotkey_label": "Выключено", f"{kind}_hotkey_mods": 0, f"{kind}_hotkey_vk": 0})
        save_json(CONFIG_PATH, self.config_data)
        self.hk_btns[kind].configure(text=L("Выключено", "Off"))
        self.tray_icon.set_hotkey(HK_IDS.get(kind, 2), 0, 0)
        self._flash_saved()

    # --- Лаунчер, Discord, процессы и звук ---
    def _launch_discord(self):
        started = launch_discord_client()
        if started:
            self._log(L(f"Запущен клиент: {started}", f"Launched client: {started}"))
            self.after(3500, self._force_reconnect)
        else:
            self._log(L("Discord не найден в %LocalAppData%", 'Discord not found in %LocalAppData%'))

    def _open_discord(self):
        if not open_discord_window():
            self._log(L("Не удалось вывести окно Discord на передний план", 'Could not focus Discord window'))

    def _open_media_player(self):
        ms = self.media_state
        if not open_media_player(ms.get("app_id", ""), ms.get("kind", "")):
            self._log(L("Не удалось развернуть окно плеера", 'Could not focus media player'))

    def _get_launch_tip(self) -> str:
        if self._tracked_pid:
            return L(f"Игра запущена ({self._tracked_name}) – нажми, чтобы развернуть окно игры", f"Game running ({self._tracked_name}) – click to focus game")
        p = self.config_data.get("game_exe_path", "").strip()
        if p and os.path.exists(p):
            act = _ui_start_actions().get(self.config_data.get("on_game_start", "overlay"), L("Ничего", "Nothing"))
            return L(f"Запустить {os.path.basename(p)}", f"Launch {os.path.basename(p)}") + (L(f" – переход в «{act}»", f" – switches to {act}") if self.config_data.get("on_game_start", "overlay") != "none" else "")
        return L("Укажи путь к .exe лаунчера на вкладке «Игра», чтобы запускать игру в один клик", 'Set your launcher .exe path in the Game tab to launch in one click')

    def _on_header_launch_click(self):
        if self._tracked_pid:
            if not focus_pids_window({self._tracked_pid}):
                self._log(L(f"Не удалось развернуть окно {self._tracked_name or 'игры'}", f"Could not focus {self._tracked_name or 'game'} window"))
            if not self._overlay_mode:
                self.after(90, lambda: self._enter_overlay(by_game=True))
        else:
            self._launch_game()

    def _sync_launch_btns(self):
        t = self.t
        p = self.config_data.get("game_exe_path", "").strip()
        ok, dok = bool(p and os.path.exists(p)), bool(p and os.path.exists(os.path.dirname(p)))
        running = bool(self._tracked_pid)
        if not self._ui_chg("lbtns", (ok, dok, running)):
            return
        if running:
            self.launch_btn.configure(state="normal", text=L("В игру", 'Focus'), fg_color=t["green"], hover_color="#27ae60", text_color="#0b1510")
        else:
            st, col = ("normal", t["accent_sec"]) if ok else ("disabled", t["bg_input"])
            self.launch_btn.configure(state=st, text=L("▶ Играть", '▶ Play'), fg_color=col, hover_color=t["accent_sec_hover"], text_color="#ffffff")
        self.open_dir_btn.configure(state="normal" if dok else "disabled")
        self.restart_btn.configure(state="normal" if (ok and running) else "disabled")

    def _browse_game_exe(self):
        p = filedialog.askopenfilename(title=L("Выбери .exe файл лаунчера", 'Select launcher .exe'), filetypes=[(L("Исполняемые файлы", 'Executables'), "*.exe"), (L("Все", 'All files'), "*.*")])
        if p:
            self._set_entry(self.game_exe_entry, p)
            self._commit_autosave(True)

    def _open_game_folder(self):
        p = self.config_data.get("game_exe_path", "").strip()
        if p and os.path.exists(os.path.dirname(p)):
            os.startfile(os.path.dirname(p))

    def _launch_game(self, from_auto: bool = False):
        if not from_auto:
            if self._tracked_pid and focus_pids_window({self._tracked_pid}):
                self._log(L("Игра уже запущена – окно выведено на передний план", "Game is already running – brought window to front"))
                return
            if self._launcher_pid and focus_pids_window({self._launcher_pid}):
                self._log(L("Лаунчер уже запущен – окно выведено на передний план", "Launcher is already running – brought window to front"))
                return
        p = self.config_data.get("game_exe_path", "").strip()
        if not p or not os.path.exists(p):
            return

        def _do_launch():
            try:
                proc = subprocess.Popen([p], cwd=os.path.dirname(p))
                self._launcher_pid = proc.pid
                self._launcher_exe_name = os.path.basename(p).lower()
                self._launcher_gone_since = None
                self._log(L(f"Запущен лаунчер: {os.path.basename(p)}", f"Launcher started: {os.path.basename(p)}"))
                self.wakeup_event.set()
            except Exception as e:
                self._log(L(f"Ошибка запуска: {e}", f"Launch error: {e}"))

        if not from_auto and self.config_data.get("ask_discord_on_play", True) and not is_discord_running():
            def _save_pref(dont_ask: bool):
                if dont_ask:
                    self.config_data["ask_discord_on_play"] = False
                    self._schedule_save_config()

            def _both(dont_ask: bool):
                _save_pref(dont_ask)
                self._launch_discord()
                _do_launch()

            def _only_game(dont_ask: bool):
                _save_pref(dont_ask)
                _do_launch()

            self._show_confirm_dialog(
                title=L("Discord не запущен – VODKA GTA RPC", "Discord Not Running – VODKA GTA RPC"),
                heading=L("Discord не запущен", "Discord is not running"),
                body=L(
                    "Discord сейчас закрыт — статус игры не появится в профиле. Запустить Discord вместе с игрой?",
                    "Discord is currently closed, so your game status won't show on your profile. Launch Discord together with the game?",
                ),
                ok_text=L("Discord и игру", "Discord & Game"),
                cancel_text=L("Только игру", "Game Only"),
                on_ok=_both,
                on_cancel=_only_game,
                ok_style="sec",
                checkbox_text=L("Больше не спрашивать", "Don't ask again"),
            )
            return

        _do_launch()

    def _apply_start_action(self):
        act = self.config_data.get("on_game_start", "overlay")
        if act == "overlay" and self._window_visible and not self._overlay_mode:
            self._enter_overlay(True)
        elif act == "tray" and self._window_visible:
            self.hide_to_tray()

    def _kill_game(self):
        pid, name = self._tracked_pid, self._tracked_name or "игры"
        if not pid:
            return
        if win32_terminate_process(pid):
            self._log(L(f"Процесс {name} завершён", f"Process {name} terminated"))
            self.wakeup_event.set()
        else:
            self._log(L(f"Не удалось завершить процесс {name}", f"Failed to terminate {name}"))

    def _restart_game(self):
        pid, name = self._tracked_pid, self._tracked_name or "игры"
        if not pid:
            return

        def _work():
            self._log(L(f"Перезапуск: {name} закрыт, запускаем лаунчер...", f"Restarting: {name} closed, launching...") if win32_terminate_process(pid) else L(f"Не удалось закрыть {name}", f"Failed to close {name}"))
            time.sleep(0.6)
            self.after(0, lambda: self._launch_game(from_auto=True))
            self.wakeup_event.set()

        threading.Thread(target=_work, daemon=True).start()

    _SYS_PROC_IGNORE = frozenset({
        "ai.exe", "aggregatorhost.exe", "applicationframehost.exe", "audiodg.exe",
        "backgroundtaskhost.exe", "cmd.exe", "comppkgsrv.exe", "conhost.exe",
        "crossdeviceservice.exe", "csrss.exe", "ctfmon.exe", "dashost.exe",
        "discord.exe", "dllhost.exe", "dwm.exe", "explorer.exe", "fontdrvhost.exe",
        "lsaiso.exe", "lsass.exe", "mousocoreworker.exe", "msedgewebview2.exe",
        "msmpeng.exe", "nissrv.exe", "nvcontainer.exe", "nvdisplay.container.exe",
        "nvidia share.exe", "nvidia web helper.exe", "openconsole.exe",
        "phoneexperiencehost.exe", "powershell.exe", "presentmon.exe",
        "rtkauduservice64.exe", "runtimebroker.exe", "searchapp.exe", "searchhost.exe",
        "searchindexer.exe", "securityhealthservice.exe", "securityhealthsystray.exe",
        "services.exe", "shellexperiencehost.exe", "sihost.exe", "smartscreen.exe",
        "smss.exe", "spoolsv.exe", "startmenuexperiencehost.exe", "svchost.exe",
        "systemsettings.exe", "taskhostw.exe", "textinputhost.exe", "tiworker.exe",
        "trustedinstaller.exe", "update.exe", "useroobebroker.exe", "vodka_gta_rpc.exe",
        "widgets.exe", "widgetservice.exe", "windowsterminal.exe", "wininit.exe",
        "winlogon.exe", "wmiprvse.exe", "wudfhost.exe",
    })

    def _refresh_process_list(self):
        procs = sorted(
            {
                name for _, name in iter_win32_processes()
                if name.lower().endswith(".exe") and name.lower() not in self._SYS_PROC_IGNORE
            },
            key=str.lower,
        )
        self.proc_combo.configure(values=procs or [L("Нет процессов", 'No processes')])
        self.proc_combo.set(procs[0] if procs else L("Нет процессов", 'No processes'))

    def _add_proc(self):
        sel = self.proc_combo.get().strip()
        if sel.lower().endswith(".exe"):
            cur = [x.strip() for x in self.procs_entry.get().split(",") if x.strip()]
            if sel.lower() not in {x.lower() for x in cur}:
                cur.append(sel)
                self._set_entry(self.procs_entry, ", ".join(cur))
                self._commit_autosave(True)

    def _start_catch(self):
        if not self._catching_game:
            self._catching_game = True
            self.catch_btn.configure(state="disabled")
            self._catch_tick(5)

    def _catch_tick(self, sec):
        if sec > 0:
            self.catch_btn.configure(text=L(f"Открой игру... ({sec})", f"Focus game... ({sec})"))
            self.after(1000, lambda: self._catch_tick(sec - 1))
            return
        self._catching_game = False
        info = get_foreground_process_info()
        if not info or info[0] == os.getpid():
            self.catch_btn.configure(text=L("Переключись на игру!", 'Switch to game!'), state="normal")
            self.after(2000, lambda: self.catch_btn.configure(text=L("Поймать игру (5 сек)", 'Catch Game (5s)')))
            return
        _, name, _ = info
        cur = [x.strip() for x in self.procs_entry.get().split(",") if x.strip()]
        if name.lower() not in {x.lower() for x in cur}:
            cur.append(name)
            self._set_entry(self.procs_entry, ", ".join(cur))
        self._commit_autosave(True)
        self._log(L(f"Пойман процесс игры: {name}", f"Caught game process: {name}"))
        self.catch_btn.configure(text=L(f"Поймано: {name[:14]}", f"Caught: {name[:14]}"), fg_color=self.t["green"], state="normal")
        self.after(2400, lambda: self.catch_btn.configure(text=L("Поймать игру (5 сек)", 'Catch Game (5s)'), fg_color=self.t["accent_sec"]))

    def _reset_config(self):
        def _do_reset():
            self.config_data = {k: (list(v) if isinstance(v, list) else v) for k, v in DEFAULT_CONFIG.items()}
            self.config_data["first_run_prompted"] = True
            set_lang(self.config_data.get("lang", "ru"))
            self.t = THEMES["vice_pink"]
            self._mini_hovered = False
            save_json(CONFIG_PATH, self.config_data)
            for hk_k, hk_id in HK_IDS.items():
                self.tray_icon.set_hotkey(hk_id, self.config_data.get(f"{hk_k}_hotkey_mods", 0), self.config_data.get(f"{hk_k}_hotkey_vk", 0))
            self.tray_icon.update_icon_set(build_tray_icon_set(self.t["tray_idle"]))
            self._rebuild_main_ui()
            self._refresh_process_list()
            self._retranslate_status()
            self.config_dirty = True
            self.wakeup_event.set()
            self.media_wakeup.set()
            self._log(L("Настройки сброшены к стандартным", "Settings restored to defaults"))

        self._show_confirm_dialog(
            title=L("Сброс настроек – VODKA GTA RPC", "Reset Settings – VODKA GTA RPC"),
            heading=L("Сбросить все настройки?", "Reset all settings to defaults?"),
            body=L(
                "Тема, язык, горячие клавиши и параметры оверлея вернутся к стандартным значениям. Статистика игрового времени сохранится.",
                "Theme, language, hotkeys, and overlay options will be restored to defaults. Your playtime statistics will be kept.",
            ),
            ok_text=L("Сбросить", "Reset"),
            cancel_text=L("Отмена", "Cancel"),
            on_ok=_do_reset,
            ok_style="red",
        )

    def _on_toggle_test(self):
        want_on = bool(self.test_var.get())
        if want_on and not is_discord_running():
            self.test_var.set(False)

            def _launch_and_test():
                self._launch_discord()
                self.test_var.set(True)
                self.force_test_mode = True
                if self.paused_mode:
                    self.paused_mode = False
                    self.pause_var.set(False)
                self.config_dirty = True
                self.wakeup_event.set()
                self.media_wakeup.set()
                self._update_music_status_label()

            self._show_confirm_dialog(
                title=L("Discord не запущен – VODKA GTA RPC", "Discord Not Running – VODKA GTA RPC"),
                heading=L("Discord не запущен", "Discord is not running"),
                body=L(
                    "Чтобы проверить игровой статус в профиле, сначала нужно запустить Discord. Запустить клиент сейчас и включить Тест RPC?",
                    "Discord needs to be running to preview your profile status. Launch Discord now and enable Test RPC?",
                ),
                ok_text=L("Запустить Discord", "Launch Discord"),
                cancel_text=L("Закрыть", "Close"),
                on_ok=_launch_and_test,
                ok_style="sec",
            )
            return

        self.force_test_mode = want_on
        if self.force_test_mode and self.paused_mode:
            self.paused_mode = False
            self.pause_var.set(False)
        if self._tracked_pid is None:
            self._rpc_active_start = None
            self._update_preview_timer()
        self.config_dirty = True
        self.wakeup_event.set()
        self.media_wakeup.set()
        self._update_music_status_label()

    def _auto_stop_test_rpc(self):
        self.force_test_mode = False
        self.test_var.set(False)
        if self._tracked_pid is None:
            self._rpc_active_start = None
            self._update_preview_timer()
        self.config_dirty = True
        self.wakeup_event.set()
        self.media_wakeup.set()
        self._update_music_status_label()
        self._log(L("Тест RPC отключён автоматически (5 мин простоя)", 'Test RPC auto-disabled (5 min idle)'))

    def _on_toggle_pause(self):
        self.paused_mode = bool(self.pause_var.get())
        if self.paused_mode:
            if self.force_test_mode:
                self.force_test_mode = False
                self.test_var.set(False)
            self._rpc_active_start = None
            self._update_preview_timer()
        self.config_dirty = True
        self.wakeup_event.set()
        self.media_wakeup.set()
        self._update_music_status_label()

    def _toggle_pause_anywhere(self):
        self.pause_var.set(not self.paused_mode)
        self._on_toggle_pause()

    def _force_reconnect(self):
        self.force_reconnect_flag = self.config_dirty = True
        self.wakeup_event.set()
        self.media_wakeup.set()

    # --- Автозапуск, апдейты, логи, история ---
    def _is_autostart(self) -> bool:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_READ) as k:
                return bool(winreg.QueryValueEx(k, APP_REG_NAME)[0])
        except OSError:
            return False

    def _sync_autostart_path(self):
        if self._is_autostart():
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE) as k:
                    winreg.SetValueEx(k, APP_REG_NAME, 0, winreg.REG_SZ, get_autostart_command())
            except OSError:
                pass

    def _toggle_autostart(self):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE) as k:
                if self.auto_var.get():
                    winreg.SetValueEx(k, APP_REG_NAME, 0, winreg.REG_SZ, get_autostart_command())
                else:
                    winreg.DeleteValue(k, APP_REG_NAME)
            self._flash_saved()
        except OSError:
            pass

    def _check_update_worker(self):
        upd = check_github_update()
        if upd:
            self.update_info = upd
            self.after(0, lambda: self._add_update_btn(*upd))
            if not self._window_visible or self._overlay_mode:
                tag = upd[0]
                if self._tracked_pid:
                    self._pending_update_tag = tag
                else:
                    self.tray_icon.show_balloon(
                        L(f"Доступно обновление {tag}", f"Update {tag} available"),
                        L("Открой VODKA GTA RPC, чтобы посмотреть изменения и обновиться в один клик.", "Open VODKA GTA RPC to view release notes and update in one click."),
                    )

    def _open_github_page(self):
        repo = GITHUB_REPO.strip().strip("/")
        url = f"https://github.com/{repo}" if repo else GITHUB_PROFILE_URL
        webbrowser.open(url)

    def _present_toplevel(self, win: ctk.CTkToplevel, w: int, h: int, grab: bool = False):
        """Центрирует модальное окно поверх главного, применяет DWM/иконку и плавно проявляет."""
        try:
            sc = max(0.5, float(self._get_window_scaling()))
        except Exception:
            sc = 1.0
        w_px, h_px = int(round(w * sc)), int(round(h * sc))
        px = max(8, min(self.winfo_rootx() + max(0, (self.winfo_width() - w_px) // 2), self.winfo_screenwidth() - w_px - 8))
        py = max(8, min(self.winfo_rooty() + max(0, (self.winfo_height() - h_px) // 2), self.winfo_screenheight() - h_px - 8))
        win.geometry(f"{w}x{h}+{px}+{py}")
        apply_dwm_style(win, self.t["bg_main"])
        self._apply_window_icon(win)
        reveal_toplevel_cloaked(win)
        win.lift()
        if grab:
            try:
                win.grab_set()
            except Exception:
                pass
        win.focus_force()
        win.after(220, lambda: self._apply_window_icon(win) if win.winfo_exists() else None)
        self._fade_in_toplevel(win)

    def _copy_diagnostics(self):
        t = self.t
        m = self.hw_metrics
        gpu_str = f"{m['gpu_pct']:.0f}% / {m['gpu_temp']}°C" if m.get("gpu_available") else "N/A"
        pm_exe = self._fps_mon.refresh_exe()
        adm = is_admin()
        disc_run = is_discord_running()
        exe_path = str(self.config_data.get("game_exe_path", "")).strip()
        exe_ok = bool(exe_path and os.path.exists(exe_path))
        procs = self.config_data.get("process_names", [])

        report_lines = [
            f"VODKA GTA RPC: v{APP_VERSION} ({APP_BUILD_DATE})",
            f"OS: Windows {platform.release()} ({platform.version()})",
            f"Admin: {'yes' if adm else 'no'}",
            f"Discord: {'running' if disc_run else 'not running'} | IPC: {'OK' if self._discord_ipc_ok else 'idle'} ({self._discord_client_name or 'none'})",
            f"SMTC (winrt): {'OK' if HAS_SMTC else f'MISSING ({_SMTC_ERR})'}",
            f"Music RPC: {'on' if self.config_data.get('music_rpc_enabled') else 'off'} (IPC: {'OK' if self._music_ipc_ok else 'off'})",
            f"PresentMon: {'installed' if pm_exe else 'not installed'} (FPS toggle: {'on' if self.config_data.get('fps_monitor_enabled') else 'off'})",
            f"Launcher: {'configured' if exe_ok else 'not set'} | Processes: {', '.join(procs)}",
            f"HW: CPU {m.get('cpu_pct', 0):.0f}%, RAM {m.get('ram_pct', 0):.0f}%, GPU {gpu_str}",
        ]
        report_text = "\n".join(report_lines)

        if getattr(self, "_diag_win", None) and self._diag_win.winfo_exists():
            self._diag_win.lift()
            self._diag_win.focus_force()
            return

        win = ctk.CTkToplevel(self)
        self._diag_win = win
        win.withdraw()
        try:
            win.attributes("-alpha", 0.0)
        except Exception:
            pass
        win.title(L("Диагностика – VODKA GTA RPC", "Diagnostics – VODKA GTA RPC"))
        win.resizable(False, False)
        win.configure(fg_color=t["bg_main"])
        win.transient(self)

        card = ctk.CTkFrame(win, fg_color=t["bg_card"], corner_radius=12, border_width=1, border_color=t["border"])
        card.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(card, text=L(f"Диагностика системы • v{APP_VERSION}", f"System Diagnostics • v{APP_VERSION}"), font=ui_font(14, True), text_color=t["text_main"]).pack(anchor="w", padx=16, pady=(14, 8))

        def _diag_launch_discord():
            self._launch_discord()
            if win.winfo_exists():
                win.destroy()

        def _diag_dl_presentmon():
            if win.winfo_exists():
                win.destroy()
            self._download_presentmon()

        def _diag_run_admin():
            if win.winfo_exists():
                win.destroy()
            self._restart_as_admin()

        checks = [
            (disc_run, L("Discord", "Discord"), L(f"Запущен ({self._discord_client_name})", f"Running ({self._discord_client_name})") if disc_run else L("Не запущен", "Not running"), (L("Запустить", "Launch"), _diag_launch_discord) if not disc_run else None),
            (HAS_SMTC, L("Музыка (Windows SMTC)", "Music (Windows SMTC)"), L("Готова к работе", "Ready") if HAS_SMTC else L("Недоступна", "Unavailable"), None),
            (bool(pm_exe), L("Intel PresentMon (FPS)", "Intel PresentMon (FPS)"), L("Установлен", "Installed") if pm_exe else L("Не установлен", "Not installed"), (L("Скачать", "Download"), _diag_dl_presentmon) if not pm_exe else None),
            (adm, L("Права администратора", "Administrator Rights"), L("Активны (FPS доступен)", "Active (FPS enabled)") if adm else L("Обычный запуск", "Standard user"), (L("От админа", "As Admin"), _diag_run_admin) if not adm else None),
            (exe_ok, L("Путь к лаунчеру", "Launcher Path"), os.path.basename(exe_path) if exe_ok else L("Не указан", "Not configured"), None),
            (bool(procs), L("Отслеживаемые процессы", "Tracked Processes"), ", ".join(procs[:3]) if procs else L("Пусто", "Empty"), None),
        ]
        box = ctk.CTkFrame(card, fg_color=t["bg_input"], corner_radius=10)
        box.pack(fill="x", padx=16, pady=(0, 10))
        for ok, title, val, action in checks:
            row = ctk.CTkFrame(box, fg_color="transparent")
            row.pack(fill="x", padx=12, pady=4)
            icon_txt = "✓" if ok else "✕"
            icon_col = t["green"] if ok else (t["yellow"] if title in (L("Права администратора", "Administrator Rights"), L("Intel PresentMon (FPS)", "Intel PresentMon (FPS)")) else t["red"])
            ctk.CTkLabel(row, text=icon_txt, width=18, font=ui_font(12, True), text_color=icon_col).pack(side="left")
            ctk.CTkLabel(row, text=title, font=ui_font(11, True), text_color=t["text_main"]).pack(side="left", padx=(4, 8))
            if action is not None:
                act_txt, act_cb = action
                ctk.CTkButton(
                    row, text=act_txt, width=78, height=22, corner_radius=6,
                    fg_color=t["bg_main"], hover_color=t["accent"], border_width=1, border_color=t["border"],
                    text_color=t["text_main"], font=ui_font(10, True), command=act_cb,
                ).pack(side="right", padx=(6, 0))
            ctk.CTkLabel(row, text=val, font=ui_font(11), text_color=icon_col).pack(side="right")

        ctk.CTkLabel(
            card,
            text=f"CPU {m.get('cpu_pct', 0):.0f}%  •  RAM {m.get('ram_pct', 0):.0f}%  •  GPU {gpu_str}",
            font=ui_font(10), text_color=t["text_muted"],
        ).pack(anchor="w", padx=16, pady=(0, 10))

        foot = ctk.CTkFrame(card, fg_color="transparent")
        foot.pack(fill="x", padx=16, pady=(0, 14))

        def _do_copy():
            self.clipboard_clear()
            self.clipboard_append(report_text)
            self.update_idletasks()
            self._log(L("Диагностика скопирована в буфер обмена", 'Diagnostics copied to clipboard'))
            cp_btn.configure(text=L("✓ Скопировано", "✓ Copied"), fg_color=t["green"], text_color="#0b1510")
            if win.winfo_exists():
                win.after(1600, lambda: cp_btn.configure(text=L("Копировать отчёт", "Copy Report"), fg_color=t["accent"], text_color=t["accent_text"]) if win.winfo_exists() else None)

        cp_btn = ctk.CTkButton(foot, text=L("Копировать отчёт", "Copy Report"), height=30, corner_radius=8,
                               fg_color=t["accent"], hover_color=t["accent_hover"], text_color=t["accent_text"],
                               font=ui_font(11, True), command=_do_copy)
        cp_btn.pack(side="left")
        ctk.CTkButton(foot, text=L("Закрыть", "Close"), width=90, height=30, corner_radius=8,
                      fg_color=t["bg_input"], hover_color=t["bg_hover"], border_width=1, border_color=t["border"],
                      text_color=t["text_main"], font=ui_font(11), command=win.destroy).pack(side="right")
        win.bind("<Escape>", lambda _e: win.destroy())

        win.update_idletasks()
        try:
            sc = max(0.5, float(self._get_window_scaling()))
        except Exception:
            sc = 1.0
        w, h = 486, max(280, min(560, int(round(win.winfo_reqheight() / sc)) + 10))
        self._present_toplevel(win, w, h, grab=False)

    @staticmethod
    def _cleanup_temp_installers():
        try:
            tmp_dir = tempfile.gettempdir()
            for fn in os.listdir(tmp_dir):
                low = fn.lower()
                if low.startswith("vodka_gta_rpc_setup_") and low.endswith(".exe"):
                    try:
                        os.remove(os.path.join(tmp_dir, fn))
                    except Exception:
                        pass
        except Exception:
            pass

    @staticmethod
    def _parse_release_notes(body: str) -> list[tuple[str, str]]:
        """Разбирает markdown релиз-ноутов GitHub в структурированные блоки (kind, text) с аккуратным разрывом между RU/EN секциями."""
        raw = (body or "").strip()
        if not raw:
            return [("text", L(
                "Новая версия готова к установке. Программа скачает установщик и обновится автоматически.",
                "A new version is ready. The app will download the installer and update automatically.",
            ))]
        items: list[tuple[str, str]] = []
        in_code = False
        for ln in raw.splitlines():
            s = ln.strip()
            if s.startswith("```"):
                in_code = not in_code
                continue
            if not s:
                continue
            if re.fullmatch(r"[-*_]{3,}", s):
                if items and items[-1][0] != "sep":
                    items.append(("sep", ""))
                continue
            if s.startswith("#"):
                lvl = len(s) - len(s.lstrip("#"))
                title = s.lstrip("#").strip().replace("🇷🇺", "").replace("🇬🇧", "").replace("**", "").strip()
                if not title:
                    continue
                if lvl <= 2 and title.lower().startswith("vodka"):
                    continue
                if items and items[-1][0] != "sep":
                    items.append(("sep", ""))
                items.append(("heading", title))
                continue
            if in_code:
                items.append(("code", s))
                continue
            clean = s.replace("**", "").replace("`", "")
            if clean.startswith(("- ", "* ", "• ")):
                items.append(("bullet", clean[2:].strip()))
            else:
                low = clean.lower()
                if low in ("изменения", "что нового", "what's new", "changes", "changelog", "установка", "installation"):
                    if items and items[-1][0] != "sep":
                        items.append(("sep", ""))
                    items.append(("heading", clean))
                else:
                    items.append(("text", clean))
        while items and items[0][0] == "sep":
            items.pop(0)
        while items and items[-1][0] == "sep":
            items.pop()
        return items or [("text", raw)]

    def _populate_release_notes(self, notes_box: ctk.CTkTextbox, body: str):
        t = self.t
        tb = notes_box._textbox
        try:
            sc = self._ov_scale()
            f_hdr = (UI_FONT, -max(11, int(round(12 * sc))), "bold")
            f_bold = (UI_FONT, -max(10, int(round(11 * sc))), "bold")
            f_body = (UI_FONT, -max(10, int(round(11 * sc))))
            f_code = ("Consolas", -max(9, int(round(10 * sc))))
            tb.tag_configure("heading", font=f_hdr, foreground=t["accent_alt"], spacing1=6, spacing3=5, lmargin1=4, lmargin2=4)
            tb.tag_configure("sep", foreground=t["border"], spacing1=8, spacing3=8, lmargin1=4, lmargin2=4)
            tb.tag_configure("bullet_dot", font=f_bold, foreground=t["accent_alt"], lmargin1=4, lmargin2=18, spacing1=3, spacing3=3)
            tb.tag_configure("bullet_lead", font=f_bold, foreground=t["text_main"], lmargin1=4, lmargin2=18, spacing1=3, spacing3=3)
            tb.tag_configure("bullet_txt", font=f_body, foreground=t["text_main"], lmargin1=4, lmargin2=18, spacing1=3, spacing3=3)
            tb.tag_configure("text", font=f_body, foreground=t["text_muted"], lmargin1=4, lmargin2=4, spacing1=2, spacing3=3)
            tb.tag_configure("code", font=f_code, foreground=t["text_muted"], lmargin1=8, lmargin2=8, spacing1=2, spacing3=2)
        except Exception:
            pass
        items = self._parse_release_notes(body)
        for idx, (kind, txt) in enumerate(items):
            nl = "\n" if idx < len(items) - 1 else ""
            if kind == "sep":
                tb.insert("end", "────────────────────────────────────────" + nl, "sep")
            elif kind == "heading":
                tb.insert("end", txt + nl, "heading")
            elif kind == "bullet":
                tb.insert("end", "•  ", "bullet_dot")
                colon_i = txt.find(":")
                if 2 <= colon_i <= 48 and not txt[:colon_i].lower().startswith(("http", "https")):
                    tb.insert("end", txt[:colon_i + 1], "bullet_lead")
                    tb.insert("end", txt[colon_i + 1:] + nl, "bullet_txt")
                else:
                    tb.insert("end", txt + nl, "bullet_txt")
            elif kind == "code":
                tb.insert("end", txt + nl, "code")
            else:
                tb.insert("end", txt + nl, "text")

    def _update_btn_label(self, tag: str) -> str:
        return L(f"Обновить до {tag}", f"Update to {tag}")

    def _show_update_dialog(self, tag: str, html_url: str, dl_url: str = "", body: str = "", expected_sha256: str = "", size_bytes: int = 0):
        old = getattr(self, "_upd_dialog", None)
        if old and old.winfo_exists():
            try:
                old.lift()
                old.focus_force()
            except Exception:
                pass
            return
        t = self.t
        win = ctk.CTkToplevel(self)
        self._upd_dialog = win
        win.withdraw()
        ver_clean = tag.lstrip("vV")
        size_mib = (size_bytes / (1024 * 1024)) if size_bytes > 0 else 0.0
        size_str = L(f" · {size_mib:.1f} МиБ", f" · {size_mib:.1f} MiB") if size_mib > 0 else ""
        win.title(L(f"Обновление VODKA GTA RPC {ver_clean}", f"Update VODKA GTA RPC {ver_clean}"))
        win.configure(fg_color=t["bg_main"])
        win.resizable(False, False)
        win.transient(self)

        card = ctk.CTkFrame(win, fg_color=t["bg_card"], corner_radius=14, border_width=1, border_color=t["border"])
        card.pack(fill="both", expand=True, padx=14, pady=14)

        ctk.CTkLabel(
            card,
            text=L(f"Доступна версия VODKA GTA RPC {ver_clean}{size_str}", f"VODKA GTA RPC {ver_clean} Available{size_str}"),
            font=ui_font(15, True), text_color=t["text_main"], anchor="w",
        ).pack(fill="x", padx=18, pady=(16, 4))

        ctk.CTkLabel(
            card,
            text=L(f"Установлена версия {APP_VERSION}", f"Installed version {APP_VERSION}"),
            font=ui_font(11), text_color=t["text_muted"], anchor="w",
        ).pack(fill="x", padx=18, pady=(0, 8))

        ctk.CTkLabel(
            card,
            text=L(
                "VODKA GTA RPC проверит загруженный файл по контрольной сумме SHA-256 из источника GitHub.",
                "VODKA GTA RPC will verify the downloaded file against the GitHub SHA-256 checksum.",
            ),
            font=ui_font(11), text_color=t["text_muted"], wraplength=456, justify="left", anchor="w",
        ).pack(fill="x", padx=18, pady=(0, 10))

        # Кнопки и футер пакуем снизу первыми — гарантированно видны на любом DPI (100%–200%)
        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.pack(side="bottom", fill="x", padx=18, pady=(6, 16))

        prog_wrap = ctk.CTkFrame(card, fg_color="transparent")
        prog_bar = ctk.CTkProgressBar(prog_wrap, height=7, corner_radius=4, fg_color=t["bg_input"], progress_color=t["accent"])
        prog_bar.set(0.0)
        prog_bar.pack(fill="x")
        prog_lbl = ctk.CTkLabel(prog_wrap, text="", font=ui_font(10, True), text_color=t["accent_alt"], anchor="w")
        prog_lbl.pack(fill="x", pady=(3, 0))

        foot_lbl = ctk.CTkLabel(
            card,
            text=L("Настройки и статистика сессий останутся на месте.", "Your settings and session stats will be preserved."),
            font=ui_font(11), text_color=t["text_muted"], wraplength=456, justify="left", anchor="w",
        )
        foot_lbl.pack(side="bottom", fill="x", padx=18, pady=(0, 6))

        notes_box = ctk.CTkTextbox(
            card, height=160, fg_color=t["bg_main"], text_color=t["text_main"], font=ui_font(11),
            corner_radius=10, border_width=1, border_color=t["border"], wrap="word",
        )
        notes_box.pack(fill="both", expand=True, padx=18, pady=(0, 10))
        self._populate_release_notes(notes_box, body)
        notes_box.configure(state="disabled")

        def _close():
            if getattr(self, "_ota_running", False):
                return
            try:
                win.grab_release()
                win.destroy()
            except Exception:
                pass
            self._upd_dialog = None

        def _on_progress(pct: float, status_txt: str, failed: bool = False):
            if not win.winfo_exists():
                return
            if failed:
                prog_lbl.configure(text=status_txt, text_color=t["red"])
                go_btn.configure(state="normal", text=L("Обновить и перезапустить", "Update & Restart"))
                cancel_btn.configure(state="normal")
                return
            if not prog_wrap.winfo_manager():
                prog_wrap.pack(side="bottom", fill="x", padx=18, pady=(0, 6), after=btns)
            prog_bar.set(max(0.0, min(1.0, pct)))
            prog_lbl.configure(text=status_txt, text_color=t["accent_alt"])

        def _go_update():
            if not dl_url or not getattr(sys, "frozen", False):
                _close()
                webbrowser.open(html_url)
                return
            go_btn.configure(state="disabled", text=L("Загрузка...", "Downloading..."))
            cancel_btn.configure(state="disabled")
            _on_progress(0.0, L("Подключение к GitHub...", "Connecting to GitHub..."))
            self._start_ota_update(tag, html_url, dl_url, expected_sha256, on_progress=_on_progress)

        go_btn = ctk.CTkButton(
            btns, text=L("Обновить и перезапустить", "Update & Restart"), height=36, corner_radius=10,
            font=ui_font(12, True), fg_color=t["accent"], hover_color=t["accent_hover"], text_color=t["accent_text"],
            command=_go_update,
        )
        go_btn.pack(side="right")
        cancel_btn = ctk.CTkButton(
            btns, text=L("Отмена", "Cancel"), width=92, height=36, corner_radius=10,
            font=ui_font(12, True), fg_color=t["bg_input"], hover_color=t["bg_hover"], text_color=t["text_main"],
            command=_close,
        )
        cancel_btn.pack(side="right", padx=(0, 8))

        win.bind("<Escape>", lambda _e: _close())
        win.protocol("WM_DELETE_WINDOW", _close)
        self._present_toplevel(win, 520, 490, grab=True)

    def _start_ota_update(self, tag: str, html_url: str, dl_url: str = "", expected_sha256: str = "", on_progress=None):
        if not dl_url or not getattr(sys, "frozen", False):
            webbrowser.open(html_url)
            return
        if getattr(self, "_ota_running", False):
            return
        self._ota_running = True
        btn = getattr(self, "_upd_btn", None)
        if btn and btn.winfo_exists():
            btn.configure(text=L("Загрузка...", "Downloading..."), state="disabled")
        self._log(L(f"Скачиваю обновление {tag}...", f"Downloading update {tag}..."))

        def _report(pct: float, txt: str, failed: bool = False):
            if on_progress:
                self.after(0, lambda p=pct, s=txt, fl=failed: on_progress(p, s, fl))

        def _worker():
            tmp_exe = os.path.join(tempfile.gettempdir(), f"VODKA_GTA_RPC_Setup_{tag}.exe")
            try:
                req = urllib.request.Request(dl_url, headers={"User-Agent": f"VodkaGTA6RPC/{APP_VERSION}"})
                hasher = hashlib.sha256()
                with urllib.request.urlopen(req, timeout=60) as r, open(tmp_exe, "wb") as out:
                    total = int(r.headers.get("Content-Length") or 0)
                    got = 0
                    last_pct = -1
                    while True:
                        chunk = r.read(65536)
                        if not chunk:
                            break
                        out.write(chunk)
                        hasher.update(chunk)
                        got += len(chunk)
                        if total > 0:
                            pct = min(99, int(got * 100 / total))
                            if pct >= last_pct + 2:
                                last_pct = pct
                                self.after(0, lambda p=pct: btn.configure(text=f"{p}%") if (btn and btn.winfo_exists()) else None)
                                _report(pct / 100.0, L(f"Скачивание: {pct}%", f"Downloading: {pct}%"))
                if os.path.getsize(tmp_exe) < 500_000:
                    raise RuntimeError("Incomplete installer download")
                _report(1.0, L("Проверка контрольной суммы SHA-256...", "Verifying SHA-256 checksum..."))
                got_sha = hasher.hexdigest().lower()
                if expected_sha256 and got_sha != expected_sha256.lower():
                    try:
                        os.remove(tmp_exe)
                    except Exception:
                        pass
                    raise RuntimeError("SHA-256 checksum mismatch")
                if expected_sha256:
                    self._log(L("Проверка SHA-256 пройдена", "SHA-256 verification passed"))
                _report(1.0, L("Запуск установки и перезапуск...", "Installing and restarting..."))
                subprocess.Popen([
                    tmp_exe, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART",
                    "/CLOSEAPPLICATIONS",
                ])
                self.after(200, self._quit_app)
            except Exception as e:
                self._ota_running = False
                self._log(f"OTA update error: {e}")
                lbl = self._update_btn_label(tag)
                self.after(0, lambda: btn.configure(text=lbl, state="normal") if (btn and btn.winfo_exists()) else None)
                _report(0.0, L(f"Ошибка загрузки ({e}) – открываю GitHub", f"Download failed ({e}) – opening GitHub"), failed=True)
                webbrowser.open(html_url)

        threading.Thread(target=_worker, daemon=True).start()

    def _check_update_manual(self):
        repo = GITHUB_REPO.strip().strip("/")
        btn = getattr(self, "upd_check_btn", None)
        if not repo:
            if btn and btn.winfo_exists():
                btn.configure(text=f"✓ v{APP_VERSION}", text_color=self.t["green"])
                self.after(2200, lambda: btn.configure(text=L("Обновления", "Updates"), text_color=self.t["text_main"]) if btn.winfo_exists() else None)
            self._log(L(f"Установлена актуальная сборка v{APP_VERSION}", f"Running latest build v{APP_VERSION}"))
            return
        if btn and btn.winfo_exists():
            btn.configure(text=L("Проверяю...", "Checking..."), state="disabled")

        def _worker():
            upd = check_github_update()

            def _done():
                b = getattr(self, "upd_check_btn", None)
                if upd:
                    tag, url, dl_url, body, sha256, sz = upd
                    self.update_info = upd
                    self._add_update_btn(tag, url, dl_url, body, sha256, sz)
                    if b and b.winfo_exists():
                        b.configure(
                            text=self._update_btn_label(tag),
                            state="normal",
                            text_color=self.t["green"],
                            command=lambda t_=tag, u_=url, d_=dl_url, bd_=body, sh_=sha256, s_=sz: self._show_update_dialog(t_, u_, d_, bd_, sh_, s_),
                        )
                    self._log(L(f"Доступно обновление: {tag}", f"Update available: {tag}"))
                    self._show_update_dialog(tag, url, dl_url, body, sha256, sz)
                else:
                    if b and b.winfo_exists():
                        b.configure(text=L("✓ Актуальна", "✓ Up to date"), state="normal", text_color=self.t["green"])
                        self.after(2200, lambda: b.configure(text=L("Обновления", "Updates"), text_color=self.t["text_main"]) if b.winfo_exists() else None)
                    self._log(L(f"Установлена актуальная версия (v{APP_VERSION})", f"You have the latest version (v{APP_VERSION})"))

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def _show_confirm_dialog(
        self,
        title: str,
        heading: str,
        body: str,
        ok_text: str,
        cancel_text: str,
        on_ok,
        on_cancel=None,
        ok_style: str = "accent",
        checkbox_text: str | None = None,
    ):
        t = self.t
        old_dlg = getattr(self, "_active_modal_dlg", None)
        if old_dlg is not None and old_dlg.winfo_exists():
            try:
                old_dlg.destroy()
            except Exception:
                pass
        win = ctk.CTkToplevel(self)
        self._active_modal_dlg = win
        win.withdraw()
        try:
            win.attributes("-alpha", 0.0)
        except Exception:
            pass
        win.title(title)
        win.resizable(False, False)
        win.configure(fg_color=t["bg_main"])
        win.transient(self)

        card = ctk.CTkFrame(win, fg_color=t["bg_card"], corner_radius=12, border_width=1, border_color=t["border"])
        card.pack(fill="both", expand=True, padx=14, pady=14)
        ctk.CTkLabel(card, text=heading, font=ui_font(14, True), text_color=t["text_main"], anchor="w", justify="left").pack(anchor="w", padx=16, pady=(14, 6))
        ctk.CTkLabel(card, text=body, font=ui_font(11), text_color=t["text_muted"], wraplength=356, anchor="w", justify="left").pack(anchor="w", padx=16, pady=(0, 10))

        chk_var = ctk.BooleanVar(value=False) if checkbox_text else None
        if checkbox_text and chk_var is not None:
            ctk.CTkCheckBox(
                card, text=checkbox_text, variable=chk_var,
                font=ui_font(11), text_color=t["text_muted"],
                fg_color=t["accent"], hover_color=t["accent_hover"],
                border_color=t["border"], checkbox_width=18, checkbox_height=18,
            ).pack(anchor="w", padx=16, pady=(0, 10))

        foot = ctk.CTkFrame(card, fg_color="transparent")
        foot.pack(fill="x", padx=16, pady=(2, 14))

        def _close(cb=None):
            checked = bool(chk_var.get()) if chk_var is not None else False
            try:
                win.grab_release()
            except Exception:
                pass
            try:
                win.destroy()
            except Exception:
                pass
            if cb is not None:
                if checkbox_text is not None:
                    cb(checked)
                else:
                    cb()

        if ok_style == "red":
            ok_fg, ok_hv, ok_tc = t["red"], "#ff7b75", "#ffffff"
        elif ok_style == "sec":
            ok_fg, ok_hv, ok_tc = t["accent_sec"], t["accent_sec_hover"], "#ffffff"
        else:
            ok_fg, ok_hv, ok_tc = t["accent"], t["accent_hover"], t["accent_text"]

        ctk.CTkButton(
            foot, text=ok_text, height=32, corner_radius=8,
            fg_color=ok_fg, hover_color=ok_hv, text_color=ok_tc,
            font=ui_font(12, True), command=lambda: _close(on_ok),
        ).pack(side="right", padx=(6, 0))
        ctk.CTkButton(
            foot, text=cancel_text, height=32, corner_radius=8,
            fg_color=t["bg_input"], hover_color=t["bg_hover"], text_color=t["text_main"],
            border_width=1, border_color=t["border"],
            font=ui_font(12), command=lambda: _close(on_cancel),
        ).pack(side="right")

        win.bind("<Escape>", lambda _e: _close(None))
        win.bind("<Return>", lambda _e: _close(on_ok))
        win.protocol("WM_DELETE_WINDOW", lambda: _close(None))

        win.update_idletasks()
        try:
            sc = max(0.5, float(self._get_window_scaling()))
        except Exception:
            sc = 1.0
        w = 416
        h = max(168, min(420, int(round(win.winfo_reqheight() / sc)) + 10))
        self._present_toplevel(win, w, h, grab=True)

    @staticmethod
    def _fade_in_toplevel(win: ctk.CTkToplevel, steps: int = 12, delay_ms: int = 14):
        """Единая плавная анимация проявления (мягкий ease-out без резкого скачка) для всех всплывающих окон."""
        def _step(i: int = 1):
            if not win.winfo_exists():
                return
            try:
                t = min(1.0, i / float(steps))
                alpha = max(0.05, 1.0 - (1.0 - t) ** 2)
                win.attributes("-alpha", alpha)
            except Exception:
                return
            if i < steps:
                win.after(delay_ms, lambda: _step(i + 1))
        win.after(10, _step)

    def _show_changelog_dialog(self):
        t = self.t
        if getattr(self, "_changelog_win", None) and self._changelog_win.winfo_exists():
            self._changelog_win.lift()
            self._changelog_win.focus_force()
            return
        win = ctk.CTkToplevel(self)
        self._changelog_win = win
        win.withdraw()
        try:
            win.attributes("-alpha", 0.0)
        except Exception:
            pass
        win.title(L(f"Что нового – VODKA GTA RPC v{APP_VERSION}", f"What's New – VODKA GTA RPC v{APP_VERSION}"))
        win.resizable(False, False)
        win.configure(fg_color=t["bg_main"])
        win.transient(self)
        w, h = 496, 440

        ctk.CTkLabel(win, text=L(f"Что нового в v{APP_VERSION}", f"What's New in v{APP_VERSION}"), font=ui_font(15, True), text_color=t["text_main"]).pack(anchor="w", padx=16, pady=(14, 2))
        ctk.CTkLabel(win, text=L(f"Сборка от {APP_BUILD_DATE}  •  github.com/feeltilted", f"Build {APP_BUILD_DATE}  •  github.com/feeltilted"), font=ui_font(10), text_color=t["text_muted"]).pack(anchor="w", padx=16, pady=(0, 8))

        box = ctk.CTkTextbox(
            win, fg_color=t["bg_card"], text_color=t["text_main"],
            corner_radius=10, border_width=1, border_color=t["border"],
            font=ui_font(11), wrap="word", activate_scrollbars=True,
        )
        box.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        tb = box._textbox
        tb.tag_configure("ver", foreground=t["accent_alt"], font=(UI_FONT, 10, "bold"))
        tb.tag_configure("dt", foreground=t["text_muted"], font=(UI_FONT, 9))
        tb.tag_configure("item", foreground=t["text_main"], lmargin1=8, lmargin2=18, spacing1=2, spacing3=2)
        entries = APP_CHANGELOG_EN if get_lang() == "en" else APP_CHANGELOG
        for idx, (ver, dt, items) in enumerate(entries):
            if idx > 0:
                tb.insert("end", "\n")
            tb.insert("end", f"{ver}  ", ("ver",))
            tb.insert("end", f"•  {dt}\n", ("dt",))
            for it in items:
                tb.insert("end", f"• {it}\n", ("item",))
        box.configure(state="disabled")

        foot = ctk.CTkFrame(win, fg_color="transparent")
        foot.pack(fill="x", padx=14, pady=(0, 12))
        ctk.CTkButton(foot, text=L("Открыть GitHub", 'Open GitHub'), height=30, fg_color=t["bg_input"], hover_color=t["bg_hover"],
                      text_color=t["accent_alt"], font=ui_font(11, True), command=self._open_github_page).pack(side="left")
        ctk.CTkButton(foot, text=L("Закрыть", 'Close'), width=96, height=30, fg_color=t["accent"], hover_color=t["accent_hover"],
                      text_color=t["accent_text"], font=ui_font(11, True), command=win.destroy).pack(side="right")
        win.bind("<Escape>", lambda _e: win.destroy())
        win.update_idletasks()
        self._present_toplevel(win, w, h, grab=False)

    def _add_update_btn(self, tag, url, dl_url="", body="", sha256="", size_bytes=0):
        if getattr(self, "_upd_btn", None) and self._upd_btn.winfo_exists():
            return
        btn = ctk.CTkButton(
            self.right_head, text=self._update_btn_label(tag), height=29, font=ui_font(11, True),
            fg_color="#143022", hover_color="#1d4531", text_color=self.t["green"],
            border_width=1, border_color=self.t["green"],
            command=lambda t_=tag, u_=url, d_=dl_url, bd_=body, sh_=sha256, s_=size_bytes: self._show_update_dialog(t_, u_, d_, bd_, sh_, s_),
        )
        if hasattr(self, "launch_btn") and self.launch_btn.winfo_exists():
            btn.pack(side="left", padx=(0, 6), before=self.launch_btn)
        else:
            btn.pack(side="left", padx=(0, 6))
        self._tooltips.append(HoverTooltip(
            btn,
            lambda t_=tag: L(
                f"Доступно обновление {t_} – нажми, чтобы посмотреть изменения и обновить программу",
                f"Update {t_} is available – click to view changes and update the app",
            ),
        ))
        self._upd_btn = btn

    def report_callback_exception(self, exc, val, tb):
        try:
            self._log(f"UI error: {exc.__name__}: {val}")
        except Exception:
            pass

    def _log(self, msg: str):
        line = f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {msg}\n"
        self.log_entries.append(line)
        if len(self.log_entries) > 250:
            self.log_entries = self.log_entries[-200:]

        def _ap():
            try:
                self.log_box.configure(state="normal")
                self.log_box.insert("end", line)
                self.log_box.see("end")
                self.log_box.configure(state="disabled")
            except Exception:
                pass

        self.after(0, _ap)

    def _clear_log(self):
        self.log_entries.clear()
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

    def _copy_log(self):
        try:
            wv = sys.getwindowsversion()
            os_str = f"Windows {'11' if wv.build >= 22000 else wv.major} (build {wv.build})"
        except Exception:
            os_str = "Windows"
        pm_exe = bool(self._fps_mon.refresh_exe()) if hasattr(self, "_fps_mon") else False
        hdr = (
            f"=== VODKA GTA RPC v{APP_VERSION} ({APP_BUILD_DATE}) ===\n"
            f"OS: {os_str} | Lang: {get_lang()} | Admin: {'Yes' if is_admin() else 'No'}\n"
            f"Discord: {self._discord_client_name} | SMTC: {'OK' if HAS_SMTC else 'Unavailable'} | PresentMon: {'Ready' if pm_exe else 'Missing'}\n"
            f"Processes: {', '.join(self.config_data.get('process_names', []))}\n"
            f"---\n"
        )
        body = "".join(self.log_entries).strip()
        txt = hdr + (body if body else "(empty log)")
        self.clipboard_clear()
        self.clipboard_append(txt)
        self.copy_log_btn.configure(text=L("Скопировано", 'Copied'))
        self.after(1400, lambda: self.copy_log_btn.configure(text=L("Копировать лог", 'Copy Log')))

    def _reset_stats(self):
        def _do_reset():
            self.stats_data = {"total_seconds": 0, "today_date": datetime.date.today().isoformat(),
                               "today_seconds": 0, "sessions": 0, "max_gpu_temp": None, "history": []}
            save_json(STATS_PATH, self.stats_data)
            self._update_stats_ui()
            self._render_history_ui()

        self._show_confirm_dialog(
            title=L("Сброс статистики – VODKA GTA RPC", "Reset Statistics – VODKA GTA RPC"),
            heading=L("Сбросить всё время и историю?", "Reset all playtime and history?"),
            body=L(
                "Будут обнулены счётчики «Сегодня», «Всего» и список последних сессий. Это действие нельзя отменить.",
                "This will clear Today, Total playtime, and your recent sessions list. This action cannot be undone.",
            ),
            ok_text=L("Сбросить", "Reset"),
            cancel_text=L("Отмена", "Cancel"),
            on_ok=_do_reset,
            ok_style="red",
        )

    def _manual_reset_peaks(self):
        self.session_peaks = {"cpu": 0.0, "gpu": 0.0, "vram_gb": 0.0, "temp": None, "game_ram_mb": 0.0, "fps_sum": 0, "fps_cnt": 0}
        self._render_hw_ui()

    def _record_session(self, game_name, start_ts, dur, notify: bool = False):
        if dur < 10:
            return
        dt = datetime.datetime.fromtimestamp(start_ts)
        pt = self.session_peaks["temp"]
        if pt is not None:
            cur_max = self.stats_data.get("max_gpu_temp")
            self.stats_data["max_gpu_temp"] = pt if cur_max is None else max(cur_max, pt)
        fc = self.session_peaks.get("fps_cnt", 0)
        avg_fps = int(round(self.session_peaks.get("fps_sum", 0) / fc)) if fc > 0 else None
        m_now = self.hw_metrics or {}
        crash_reasons: list[str] = []
        ram_now = float(m_now.get("ram_pct") or 0.0)
        if ram_now >= 92.0:
            crash_reasons.append(f"RAM {ram_now:.0f}%")
        vt_now = float(m_now.get("gpu_vram_total_mb") or 0.0)
        vu_now = float(m_now.get("gpu_vram_used_mb") or 0.0)
        if vt_now > 0 and (vu_now * 100.0 / vt_now) >= 95.0:
            crash_reasons.append(f"VRAM {(vu_now * 100.0 / vt_now):.0f}%")
        gt_now = m_now.get("gpu_temp")
        if gt_now is not None and gt_now >= GPU_OVERHEAT_TEMP:
            crash_reasons.append(f"GPU {gt_now}°C")
        crash_hint = " / ".join(crash_reasons)
        if crash_hint:
            self._log(L(f"Внимание: игра закрылась на пике нагрузки ({crash_hint})", f"Warning: game closed under peak load ({crash_hint})"))
        self.stats_data.setdefault("history", []).insert(0, {
            "date": dt.strftime("%d.%m.%Y"), "start": dt.strftime("%H:%M"), "ts": int(start_ts),
            "duration": int(dur), "game": game_name or "GTA VI",
            "peak_gpu": int(round(self.session_peaks["gpu"])),
            "peak_vram": round(self.session_peaks["vram_gb"], 1), "peak_temp": pt,
            "avg_fps": avg_fps, "crash_hint": crash_hint,
        })
        self.stats_data["history"] = self.stats_data["history"][:30]
        save_json(STATS_PATH, self.stats_data)
        self.after(0, self._render_history_ui)

        if notify and dur >= 60:
            parts = [L(f"Время: {format_duration(dur, True)}", f"Time: {format_duration(dur, True)}")]
            if avg_fps is not None:
                parts.append(L(f"Ср. FPS: {avg_fps}", f"Avg FPS: {avg_fps}"))
            if pt is not None:
                parts.append(L(f"Пик GPU: {pt}°C", f"Peak GPU: {pt}°C"))
            if self.session_peaks["vram_gb"] > 0:
                parts.append(L(f"VRAM: {self.session_peaks['vram_gb']:.1f} ГБ", f"VRAM: {self.session_peaks['vram_gb']:.1f} GB"))
            self.tray_icon.show_balloon(L("Сессия завершена – VODKA RPC", 'Session Ended – VODKA RPC'), "  •  ".join(parts), NIIF_INFO | NIIF_NOSOUND)

    def _render_history_ui(self):
        t = self.t
        for w in self.hist_frame.winfo_children():
            w.destroy()
        hist = self.stats_data.get("history", [])

        cutoff = time.time() - 7 * 86400
        week_durs, max_t = [], self.stats_data.get("max_gpu_temp")
        for it in hist:
            ts = it.get("ts")
            if ts is None:
                try:
                    ts = datetime.datetime.strptime(it.get("date", ""), "%d.%m.%Y").timestamp()
                except Exception:
                    ts = 0
            if ts >= cutoff:
                week_durs.append(int(it.get("duration", 0)))
            if it.get("peak_temp") is not None:
                max_t = it["peak_temp"] if max_t is None else max(max_t, it["peak_temp"])
        w_sum = sum(week_durs)
        w_avg = int(w_sum / len(week_durs)) if week_durs else 0
        self.week_lbl.configure(text=L(f"За 7 дней: {format_duration(w_sum, True)}  •  Средняя: {format_duration(w_avg, True)}  •  Макс. GPU: {f'{max_t}°C' if max_t is not None else '–'}", f"7 days: {format_duration(w_sum, True)}  •  Avg: {format_duration(w_avg, True)}  •  Max GPU: {f'{max_t}°C' if max_t is not None else '–'}"))

        if not hist:
            ctk.CTkLabel(self.hist_frame, text=L("История пока пуста – запусти игру, и сессии появятся здесь.", 'No sessions yet – launch the game and your history will appear here.'),
                         font=ui_font(11), text_color=t["text_muted"]).pack(pady=24)
            return
        def _show_hist_menu(ev, item_ref):
            m = tk.Menu(self, tearoff=0, bg=t["bg_card"], fg=t["text_main"], activebackground=t["red"], activeforeground="#ffffff", bd=0, relief="flat")
            def _del():
                cur_h = self.stats_data.get("history", [])
                for idx_h, entry in enumerate(cur_h):
                    if entry is item_ref:
                        cur_h.pop(idx_h)
                        save_json(STATS_PATH, self.stats_data)
                        self._log(L("Сессия удалена из истории", "Session removed from history"))
                        self.after(10, self._render_history_ui)
                        break
            m.add_command(label=L("Удалить эту сессию", "Delete this session"), command=_del)
            try:
                m.tk_popup(ev.x_root, ev.y_root)
            finally:
                try:
                    m.grab_release()
                except Exception:
                    pass
            return "break"

        for it in hist[:15]:
            row = ctk.CTkFrame(self.hist_frame, fg_color=t["bg_input"], corner_radius=8)
            row.pack(fill="x", padx=4, pady=2)
            l_left = ctk.CTkLabel(row, text=L(f"{it.get('date', '')} в {it.get('start', '')}  •  {format_duration(it.get('duration', 0), True)}", f"{it.get('date', '')} at {it.get('start', '')}  •  {format_duration(it.get('duration', 0), True)}"),
                                  font=ui_font(11, True), text_color=t["text_main"])
            l_left.pack(side="left", padx=8, pady=5)
            pk = ([f"~{it['avg_fps']} FPS"] if it.get("avg_fps") else []) + (
                [L(f"VRAM {it['peak_vram']} ГБ", f"VRAM {it['peak_vram']} GB")] if it.get("peak_vram") else []
            ) + (
                [L(f"GPU макс {it['peak_temp']}°C", f"GPU max {it['peak_temp']}°C")] if it.get("peak_temp") is not None else ([f"GPU {it['peak_gpu']}%"] if it.get("peak_gpu") else [])
            )
            ch = str(it.get("crash_hint") or "").strip()
            if ch:
                pk.append(L(f"⚠ пик {ch}", f"⚠ peak {ch}"))
            pt_val = it.get("peak_temp")
            pk_col = t["red"] if (ch or (pt_val is not None and pt_val >= 82)) else (t["yellow"] if (pt_val is not None and pt_val >= 75) else t["text_muted"])
            l_right = ctk.CTkLabel(row, text=" • ".join(pk) if pk else it.get("game", ""), font=ui_font(10), text_color=pk_col)
            l_right.pack(side="right", padx=8, pady=5)
            for w in (row, l_left, l_right):
                w.bind("<Button-3>", lambda e, ref=it: _show_hist_menu(e, ref), add="+")
                for sub_attr in ("_canvas", "_label", "_text_label"):
                    sub_w = getattr(w, sub_attr, None)
                    if sub_w is not None:
                        sub_w.bind("<Button-3>", lambda e, ref=it: _show_hist_menu(e, ref), add="+")

    def _update_stats_ui(self):
        today = datetime.date.today().isoformat()
        if self.stats_data.get("today_date") != today:
            self.stats_data["today_date"], self.stats_data["today_seconds"] = today, 0
            save_json(STATS_PATH, self.stats_data)
        sess = int(time.time() - self._game_session_start) if self._game_session_start else 0
        for d in self._active_dashes():
            d.update_stats(format_duration(sess), format_duration(self.stats_data.get("today_seconds", 0), True),
                           format_duration(self.stats_data.get("total_seconds", 0), True))

    def _reconnect_rpc_now(self):
        self.force_reconnect_flag = True
        self.config_dirty = True
        self.wakeup_event.set()
        self._log(L("Переподключение Discord RPC...", "Reconnecting Discord RPC..."))

    def _set_status_ui(self, tray_st, badge_txt, col_key, tip, save_base: bool = True):
        if save_base:
            self._base_status_args = (tray_st, badge_txt, col_key, tip)
            if self._gpu_overheat:
                return
        col = self.t.get(col_key, self.t["accent"])
        self.status_text, self.current_badge = tip, (badge_txt, col)

        def _ap():
            bg = {"green": "#143022", "red": "#331922", "yellow": "#332b14"}.get(col_key, self.t["bg_input"])
            c = self.t.get(col_key, self.t["accent"])
            try:
                self.status_badge.configure(text=f"● {badge_txt}", text_color=c, fg_color=bg)
                need_reconn = (col_key == "red" and badge_txt in ("Нет Discord", "No Discord", "Ошибка RPC", "RPC Error"))
                if hasattr(self, "reconnect_rpc_btn") and self.reconnect_rpc_btn.winfo_exists():
                    if need_reconn and not self.reconnect_rpc_btn.winfo_manager():
                        self.reconnect_rpc_btn.pack(side="left", padx=(4, 0))
                    elif not need_reconn and self.reconnect_rpc_btn.winfo_manager():
                        self.reconnect_rpc_btn.pack_forget()
            except Exception:
                pass
            if self._overlay_mode and self.overlay_strip:
                try:
                    self.ov_dot.configure(text_color=c)
                except Exception:
                    pass

        self.after(0, _ap)
        self.tray_icon.set_state(tray_st, f"VODKA RPC – {tip}")

    # ==================== ПОТОКИ: UI TICK, HW, MEDIA, RPC ====================
    def _schedule_ui_tick(self, delay_ms: int = 1000):
        if self._ui_tick_job is None:
            self._ui_tick_job = self.after(delay_ms, self._ui_tick)

    def _ui_tick(self):
        self._ui_tick_job = None
        if self.stop_event.is_set():
            return

        if self._game_session_start is not None and self._last_stats_tick is not None:
            now = time.time()
            delta = int(now - self._last_stats_tick)
            if delta >= 1:
                today = datetime.date.today().isoformat()
                if self.stats_data.get("today_date") != today:
                    self.stats_data["today_date"], self.stats_data["today_seconds"] = today, 0
                self.stats_data["today_seconds"] += delta
                self.stats_data["total_seconds"] += delta
                self._last_stats_tick = now
                now_m = time.monotonic()
                if (now_m - getattr(self, "_last_stats_save_ts", 0.0)) >= 30.0:
                    self._last_stats_save_ts = now_m
                    snap = dict(self.stats_data)
                    threading.Thread(target=save_json, args=(STATS_PATH, snap), daemon=True).start()

        if self._window_visible:
            if not self._overlay_mode:
                self._update_stats_ui()
                self._update_preview_timer()
                self._render_hw_ui()
                m_en = bool(self.config_data.get("music_rpc_enabled", False))
                for d in self._active_dashes():
                    d.update_music(self.media_state, m_en)
                if self._active_tab_idx == 0:
                    self._update_music_status_label()
            if self._overlay_mode:
                if not self._tracked_pid:
                    self._set_ov_fs_hidden(is_fullscreen_app_active(self._top_hwnd()))
                elif self._ov_fs_hidden:
                    self._set_ov_fs_hidden(False)
                if not self._ov_fs_hidden and not self._ov_fs_anim:
                    self._sync_overlay_strip()
            self._schedule_ui_tick(1000)
        elif self._game_session_start is not None:
            self._schedule_ui_tick(1000)

    def _hw_worker(self):
        while not self.stop_event.is_set():
            ui_on = self._window_visible
            pid = self._tracked_pid
            if not ui_on and not pid:
                self.hw_wakeup.wait(10.0)
                self.hw_wakeup.clear()
                continue
            try:
                ov_only = self._overlay_mode and not pid
                cfg_hw = self.config_data
                cpu = self._cpu_meter.percent()
                need_cpu_t = (ui_on or self._overlay_mode) and (not ov_only or cfg_hw.get("ov_show_cpu", True))
                cpu_t = self._cpu_temp_mon.sample() if need_cpu_t else self._cpu_temp_mon._cached
                ram_u, ram_t, ram_p = get_win32_ram()
                if ov_only and not cfg_hw.get("ov_show_gpu", True):
                    gpu = {"available": self.hw_metrics.get("gpu_available", False), "util": self.hw_metrics.get("gpu_pct", 0.0), "vram_used_mb": self.hw_metrics.get("gpu_vram_used_mb", 0.0), "vram_total_mb": self.hw_metrics.get("gpu_vram_total_mb", 0.0), "temp": self.hw_metrics.get("gpu_temp")}
                else:
                    gpu = self._gpu_mon.sample()
                now_m = time.monotonic()
                if (now_m - self._bat_ts) >= 20.0 or self._bat_cache is None:
                    self._bat_cache = get_win32_battery()
                    self._bat_ts = now_m
                bat = self._bat_cache
                if bat and not bat[1]:
                    bpct = int(bat[0])
                    if pid and bpct <= 15:
                        lvl = 2 if bpct <= 10 else 1
                        if lvl > self._bat_alert_level:
                            self._bat_alert_level = lvl
                            self._log(L(f"Внимание: критический заряд ноутбука ({bpct}%)", f"Warning: critical laptop battery ({bpct}%)"))
                            self.tray_icon.show_balloon(
                                L(f"Низкий заряд батареи ({bpct}%)", f"Low Battery ({bpct}%)"),
                                L("Подключи зарядное устройство, чтобы ноутбук не выключился во время игры.", "Plug in your charger so your laptop doesn't shut down mid-game."),
                                NIIF_WARNING,
                            )
                            def _show_bat_warn(p_=bpct):
                                if self._overlay_mode:
                                    self._ov_vol_kind = "low_bat"
                                    self._ov_vol_pct = p_
                                    self._ov_vol_until = time.time() + 2.8
                                    self._sync_overlay_strip(allow_resize=False)
                            self.after(0, _show_bat_warn)
                    elif bpct >= 20:
                        self._bat_alert_level = 0
                elif bat and bat[1]:
                    self._bat_alert_level = 0

                if cpu_t is not None:
                    if cpu_t >= CPU_OVERHEAT_TEMP:
                        if not self._cpu_overheat:
                            self._cpu_overheat = True
                            self._log(L(f"Внимание: перегрев процессора ({cpu_t}°C)!", f"Warning: CPU overheating ({cpu_t}°C)!"))
                            self.tray_icon.show_balloon(
                                L("Перегрев процессора!", 'CPU Overheating!'),
                                L(f"Температура CPU достигла {cpu_t}°C (порог {CPU_OVERHEAT_TEMP}°C). Проверь охлаждение.", f"CPU reached {cpu_t}°C (limit {CPU_OVERHEAT_TEMP}°C). Check cooling."),
                                NIIF_WARNING,
                            )
                    elif cpu_t <= CPU_OVERHEAT_TEMP - 5 and self._cpu_overheat:
                        self._cpu_overheat = False

                if ram_p >= RAM_HIGH_PCT:
                    if not self._ram_high_alert:
                        self._ram_high_alert = True
                        self._log(L(f"Внимание: нехватка ОЗУ ({ram_p:.0f}%, {ram_u:.1f}/{ram_t:.0f} ГБ)", f"Warning: Low RAM ({ram_p:.0f}%, {ram_u:.1f}/{ram_t:.0f} GB)"))
                        self.tray_icon.show_balloon(
                            L("Нехватка оперативной памяти!", 'Low Memory Warning!'),
                            L(f"ОЗУ загружена на {ram_p:.0f}% ({ram_u:.1f} / {ram_t:.0f} ГБ) – закрой лишние вкладки.", f"RAM usage is at {ram_p:.0f}% ({ram_u:.1f} / {ram_t:.0f} GB) – close extra tabs."),
                            NIIF_WARNING,
                        )
                elif ram_p <= RAM_HIGH_PCT - 5.0 and self._ram_high_alert:
                    self._ram_high_alert = False
                g_name, g_ram, g_cpu = "", 0.0, 0.0
                if pid:
                    g_name = self._tracked_name
                    g_ram, g_cpu = self._proc_meter.sample(pid)
                else:
                    self._proc_meter.reset()

                if pid and self._audio_ctrl.available:
                    self._vol_poll_counter += 1
                    if self.game_vol_state is None or self._vol_poll_counter >= 3:
                        self._vol_poll_counter = 0
                        st = self._audio_ctrl.get_state(pid, g_name)
                        if st is not None and self._vol_applied_pid != pid:
                            saved_v = self.config_data.get("saved_game_volume")
                            if isinstance(saved_v, (int, float)) and 0.0 <= float(saved_v) <= 1.0:
                                sv = float(saved_v)
                                self._audio_ctrl.set_volume(pid, g_name, sv)
                                st = (sv, st[1])
                                self._log(L(f"Громкость игры восстановлена: {int(round(sv * 100))}%", f"Game volume restored: {int(round(sv * 100))}%"))
                            self._vol_applied_pid = pid
                        self.game_vol_state = st
                    if self.config_data.get("auto_mute_alttab"):
                        fg_pid = get_foreground_pid()
                        if fg_pid and fg_pid != pid:
                            if not self._alttab_muted:
                                self._alttab_prev_muted = bool(self.game_vol_state[1]) if self.game_vol_state else False
                                if not self._alttab_prev_muted:
                                    self._audio_ctrl.set_mute(pid, g_name, True)
                                self._alttab_muted = True
                        elif fg_pid == pid and self._alttab_muted:
                            if not self._alttab_prev_muted:
                                self._audio_ctrl.set_mute(pid, g_name, False)
                            self._alttab_muted = False
                    elif self._alttab_muted:
                        if not self._alttab_prev_muted:
                            self._audio_ctrl.set_mute(pid, g_name, False)
                        self._alttab_muted = False
                else:
                    self.game_vol_state = None
                    self._vol_poll_counter = 0
                    self._vol_applied_pid = None
                    self._alttab_muted = self._alttab_prev_muted = False

                self._fps_mon.sync(pid, bool(self.config_data.get("fps_monitor_enabled")))
                fps_val, fps_low1 = self._fps_mon.get_metrics() if pid else (None, None)

                g_temp = gpu["temp"] if gpu["available"] else None
                if g_temp is not None:
                    if g_temp >= GPU_OVERHEAT_TEMP:
                        if not self._gpu_overheat:
                            self._gpu_overheat = True
                            self._log(L(f"Внимание: перегрев видеокарты ({g_temp}°C)!", f"Warning: GPU overheating ({g_temp}°C)!"))
                            self.tray_icon.show_balloon(
                                L("Перегрев видеокарты!", 'GPU Overheating!'),
                                L(f"Температура GPU достигла {g_temp}°C (порог {GPU_OVERHEAT_TEMP}°C). Проверь охлаждение.", f"GPU reached {g_temp}°C (limit {GPU_OVERHEAT_TEMP}°C). Check cooling."),
                                NIIF_WARNING,
                            )
                        self._set_status_ui("hot", f"GPU {g_temp}°C!", "red", L(f"Перегрев GPU ({g_temp}°C)", f"GPU Overheat ({g_temp}°C)"), save_base=False)
                    elif g_temp <= GPU_OVERHEAT_TEMP - 4 and self._gpu_overheat:
                        self._gpu_overheat = False
                        self._set_status_ui(*self._base_status_args, save_base=False)

                if pid:
                    self.session_peaks["cpu"] = max(self.session_peaks["cpu"], cpu)
                    self.session_peaks["game_ram_mb"] = max(self.session_peaks["game_ram_mb"], g_ram)
                    if fps_val is not None and fps_val > 0:
                        self.session_peaks["fps_sum"] += fps_val
                        self.session_peaks["fps_cnt"] += 1
                    if gpu["available"]:
                        self.session_peaks["gpu"] = max(self.session_peaks["gpu"], gpu["util"])
                        self.session_peaks["vram_gb"] = max(self.session_peaks["vram_gb"], gpu["vram_used_mb"] / 1024)
                        if g_temp is not None:
                            ct = self.session_peaks["temp"]
                            self.session_peaks["temp"] = g_temp if ct is None else max(ct, g_temp)

                self.hw_metrics = {
                    "cpu_pct": cpu, "cpu_temp": cpu_t, "ram_used_gb": ram_u, "ram_total_gb": ram_t, "ram_pct": ram_p,
                    "gpu_available": gpu["available"], "gpu_pct": gpu["util"],
                    "gpu_vram_used_mb": gpu["vram_used_mb"], "gpu_vram_total_mb": gpu["vram_total_mb"], "gpu_temp": g_temp,
                    "fps": fps_val, "fps_1low": fps_low1,
                    "game_name": g_name, "game_pid": pid, "game_ram_mb": g_ram, "game_cpu_pct": g_cpu,
                    "game_boosted": (pid is not None and pid == self._boosted_pid),
                    "battery": bat,
                }
            except Exception:
                pass
            self.hw_wakeup.wait(2.5 if (ui_on or self._overlay_mode) else 8.0)
            self.hw_wakeup.clear()

    def _render_hw_ui(self):
        t, m = self.t, self.hw_metrics
        for d in self._active_dashes():
            d.update_hw(m, self.session_peaks, self.game_vol_state)
            d.update_diag(self._discord_client_name, self._discord_ipc_ok, self._music_ipc_ok)
        if not self._overlay_mode and self._ui_chg("gctrl", (m["game_pid"], m["game_name"], m["game_boosted"])):
            if m["game_pid"] and m["game_name"]:
                self.game_state_lbl.configure(text=L(f"Активен: {m['game_name']} (PID {m['game_pid']}){' • Boost' if m['game_boosted'] else ''}", f"Active: {m['game_name']} (PID {m['game_pid']}){' • Boost' if m['game_boosted'] else ''}"), text_color=t["green"])
                self.kill_btn.configure(state="normal")
            else:
                self.game_state_lbl.configure(text=L("Статус процесса: не запущен", 'Process status: not running'), text_color=t["text_muted"])
                self.kill_btn.configure(state="disabled")
            self._sync_launch_btns()

    def _send_media_cmd(self, cmd: str):
        with self._media_lock:
            self._media_cmds.append(cmd)
        self.media_wakeup.set()

    def _set_game_volume(self, lvl: float):
        lvl = max(0.0, min(1.0, float(lvl)))
        self.config_data["saved_game_volume"] = round(lvl, 2)
        self._schedule_autosave(500, False)
        if self._tracked_pid:
            threading.Thread(target=self._audio_ctrl.set_volume, args=(self._tracked_pid, self._tracked_name, lvl), daemon=True).start()
            if self.game_vol_state:
                self.game_vol_state = (lvl, self.game_vol_state[1])

    def _toggle_game_mute(self):
        if not self._tracked_pid:
            return
        gname = self._tracked_name
        if self.game_vol_state is None:
            self.game_vol_state = self._audio_ctrl.get_state(self._tracked_pid, gname)
        if self.game_vol_state is None:
            return
        lvl, muted = self.game_vol_state
        new_muted = not muted
        self.game_vol_state = (lvl, new_muted)
        threading.Thread(target=self._audio_ctrl.set_mute, args=(self._tracked_pid, gname, new_muted), daemon=True).start()
        self._log(L("Звук игры заглушён", 'Game audio muted') if new_muted else L("Звук игры включён", 'Game audio unmuted'))
        self._render_hw_ui()

    def _media_worker(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        m_rpc: Presence | None = None
        last_sent = None
        last_cover_ok = False
        last_cover_retry = 0.0

        def drop_music_rpc():
            nonlocal m_rpc, last_sent, last_cover_ok, last_cover_retry
            if m_rpc:
                try:
                    m_rpc.clear()
                    m_rpc.close()
                except Exception:
                    pass
            m_rpc = last_sent = None
            last_cover_ok = False
            last_cover_retry = 0.0
            self._music_ipc_ok = False

        while not self.stop_event.is_set():
            with self._media_lock:
                cmds, self._media_cmds = self._media_cmds[:], []
            for c in cmds:
                try:
                    loop.run_until_complete(self._media_mon.send_command(c))
                except Exception:
                    pass

            cfg = self.config_data
            music_on = bool(cfg.get("music_rpc_enabled"))
            music_cid = get_client_id(cfg, music=True)
            ui_needs_media = self._window_visible and (self._overlay_mode or self._active_tab_idx in (0, 1))

            if not (ui_needs_media or music_on):
                if m_rpc is not None:
                    drop_music_rpc()
                self.media_wakeup.wait(6.0)
                self.media_wakeup.clear()
                continue

            try:
                need_tl = bool(music_on or (self._window_visible and not self._overlay_mode and self._active_tab_idx in (0, 1)))
                self.media_state = loop.run_until_complete(self._media_mon.poll(need_timeline=need_tl))
            except Exception:
                pass

            m = self.media_state
            send_ok = bool(
                music_on
                and (self._tracked_pid is not None or self.force_test_mode)
                and music_cid
                and m.get("active")
                and m.get("playing")
                and m.get("kind") != "spotify"
                and not self.paused_mode
            )
            if send_ok and self._discord_client_name != "Не запущен":
                sig = (m["title"], m["artist"], int(m["dur_sec"]))
                if m_rpc is None:
                    try:
                        m_rpc = Presence(music_cid)
                        m_rpc.connect()
                        self._music_ipc_ok = True
                    except Exception:
                        drop_music_rpc()
                need_retry_cover = (sig == last_sent and not last_cover_ok and (time.monotonic() - last_cover_retry) >= 22.0)
                if m_rpc and (sig != last_sent or need_retry_cover):
                    cover = self._cover_resolver.get_url(m["artist"], m["title"])
                    if need_retry_cover and not cover:
                        last_cover_retry = time.monotonic()
                        continue
                    last_cover_ok = bool(cover)
                    last_cover_retry = time.monotonic()
                    payload = {"details": m["title"][:128]}
                    if m["artist"]:
                        payload["state"] = m["artist"][:128]
                    if cover:
                        payload["large_image"] = cover
                    elif GITHUB_REPO.strip():
                        payload["large_image"] = f"https://raw.githubusercontent.com/{GITHUB_REPO.strip().strip('/')}/main/icon.png"
                    if m["dur_sec"] > 0:
                        start_t = int(time.time()) - int(m["pos_sec"])
                        payload["start"], payload["end"] = start_t, start_t + int(m["dur_sec"])
                    if HAS_ACTIVITY_TYPE:
                        payload["activity_type"] = ActivityType.LISTENING
                    try:
                        m_rpc.update(**payload)
                        last_sent = sig
                    except TypeError:
                        payload.pop("activity_type", None)
                        try:
                            m_rpc.update(**payload)
                            last_sent = sig
                        except Exception:
                            drop_music_rpc()
                    except Exception:
                        drop_music_rpc()
            elif m_rpc is not None:
                drop_music_rpc()

            self.media_wakeup.wait(2.0 if self._window_visible else 4.0)
            self.media_wakeup.clear()

        drop_music_rpc()
        loop.close()

    def _rpc_worker(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        rpc: Presence | None = None
        showing = was_game = was_test = was_discord = False
        sess_start = int(time.time())
        last_close, saved_start, last_name = 0.0, None, ""
        last_dpids, last_ui = frozenset(), ""

        def disconnect():
            nonlocal rpc, showing
            if rpc:
                try:
                    rpc.clear()
                    rpc.close()
                except Exception:
                    pass
            rpc, showing, self._discord_ipc_ok, self._rpc_active_start = None, False, False, None
            self.after(0, self._update_preview_timer)

        while not self.stop_event.is_set():
            cfg = self.config_data.copy()
            cid = get_client_id(cfg)
            test, paused = self.force_test_mode, self.paused_mode

            idle_sec = get_idle_seconds() if test else 0.0

            g_found, g_name, g_pid, dpids, d_lbl, launcher_alive = scan_processes(
                cfg.get("process_names", []), self._tracked_pid, self._launcher_pid, self._launcher_exe_name
            )
            self._tracked_pid, self._tracked_name, self._discord_client_name = g_pid, g_name, d_lbl or "Не запущен"
            d_alive = bool(d_lbl)
            if g_found and was_discord and not d_alive:
                self._log(L("Внимание: Discord закрылся во время игры", 'Warning: Discord closed while playing'))
                self.tray_icon.show_balloon(
                    L("Discord закрылся!", 'Discord Closed!'),
                    L("Клиент Discord перестал работать во время игры – статус RPC приостановлен.", 'Discord stopped running while playing – RPC status paused.'),
                    NIIF_WARNING,
                )
            was_discord = d_alive

            if test and not g_found and idle_sec >= TEST_RPC_IDLE_TIMEOUT:
                test = self.force_test_mode = False
                self.after(0, self._auto_stop_test_rpc)

            if g_found and g_pid and cfg.get("auto_boost_priority", True) and g_pid != self._boosted_pid:
                if win32_set_above_normal(g_pid):
                    self._log(L(f"Game Boost: приоритет {g_name} повышен", f"Game Boost: {g_name} priority raised"))
                self._boosted_pid = g_pid
            elif not g_found:
                self._boosted_pid = None

            now = time.time()
            if g_found and not was_game:
                was_game, last_name = True, g_name
                self._launcher_pid = self._launcher_gone_since = None
                self._launcher_exe_name = ""
                if saved_start and (now - last_close) <= 120:
                    self._game_session_start, sess_start = saved_start, int(saved_start)
                    if self.stats_data.get("history"):
                        self.stats_data["history"].pop(0)
                        self.after(0, self._render_history_ui)
                    self._log(L(f"Игра перезапущена ({g_name}) – таймер продолжен", f"Game relaunched ({g_name}) – session timer resumed"))
                else:
                    self.session_peaks = {"cpu": 0.0, "gpu": 0.0, "vram_gb": 0.0, "temp": None, "game_ram_mb": 0.0, "fps_sum": 0, "fps_cnt": 0}
                    self._game_session_start, sess_start = now, int(now)
                    self.stats_data["sessions"] = self.stats_data.get("sessions", 0) + 1
                    save_json(STATS_PATH, self.stats_data)
                    self._log(L(f"Игра обнаружена: {g_name}", f"Game detected: {g_name}"))
                self._last_stats_tick = now
                self.hw_wakeup.set()
                self.media_wakeup.set()
                self.after(0, self._schedule_ui_tick)
                if g_pid and g_pid != self._auto_act_pid:
                    self._auto_act_pid = g_pid
                    self.after(0, self._apply_start_action)
            elif not g_found and was_game:
                was_game = self._auto_act_pid = False
                saved_start, last_close = self._game_session_start, now
                if saved_start:
                    self._record_session(last_name, saved_start, int(now - saved_start), notify=True)
                self._game_session_start = self._last_stats_tick = None
                save_json(STATS_PATH, self.stats_data)
                self._log(L("Игра закрыта – сессия сохранена", 'Game closed – session saved'))
                self.media_wakeup.set()
                if cfg.get("return_from_overlay_on_exit", True) and self._overlay_mode and self._overlay_by_game:
                    self.after(0, self._exit_overlay)
                self.after(350, lambda: self._clamp_window_to_monitors(force_refresh=True))
                if self._pending_update_tag:
                    ptag = self._pending_update_tag
                    self._pending_update_tag = None
                    self.tray_icon.show_balloon(
                        L(f"Доступно обновление {ptag}", f"Update {ptag} available"),
                        L("Открой VODKA GTA RPC, чтобы посмотреть изменения и обновиться в один клик.", "Open VODKA GTA RPC to view release notes and update in one click."),
                    )
            elif not g_found and not was_game and self._launcher_exe_name:
                if launcher_alive:
                    self._launcher_gone_since = None
                else:
                    if self._launcher_gone_since is None:
                        self._launcher_gone_since = now
                    elif (now - self._launcher_gone_since) >= 4.0:
                        self._launcher_pid = self._launcher_gone_since = None
                        self._launcher_exe_name = ""
                        if cfg.get("return_from_overlay_on_exit", True) and self._overlay_mode and self._overlay_by_game:
                            self._log(L("Лаунчер закрыт без запуска игры – возврат из оверлея", 'Launcher closed without starting game – returning from overlay'))
                            self.after(0, self._exit_overlay)

            if test and not was_test and not g_found:
                sess_start = int(now)
            was_test = test

            dpids_changed = dpids != last_dpids
            if self.force_reconnect_flag or (dpids_changed and (showing or rpc is not None)):
                if dpids_changed and dpids and last_dpids and not self.force_reconnect_flag:
                    self._log(L("Discord перезапустился – переподключаю RPC", "Discord restarted – reconnecting RPC"))
                disconnect()
                self.force_reconnect_flag, self.config_dirty = False, True
                self.media_wakeup.set()
            elif dpids_changed and dpids and not last_dpids:
                self.config_dirty = True
                self.media_wakeup.set()
            last_dpids = dpids

            if paused:
                if showing or last_ui != "paused":
                    disconnect()
                    self.config_dirty, last_ui = False, "paused"
                    self._set_status_ui("paused", L("Скрыто", 'Hidden'), "yellow", L("Активность скрыта", 'Activity hidden'))
            elif test or g_found:
                if not cid:
                    disconnect()
                    if last_ui != "noid":
                        last_ui = "noid"
                        self._set_status_ui("idle", L("Нет App ID", 'No App ID'), "red", L("Укажи App ID", 'Set App ID'))
                elif not dpids:
                    if showing or rpc is not None:
                        disconnect()
                    if last_ui != "nodisc":
                        last_ui = "nodisc"
                        self._set_status_ui("idle", L("Нет Discord", 'No Discord'), "red", L("Discord не запущен", 'Discord not running'))
                    self.config_dirty = False
                elif not showing or self.config_dirty:
                    if rpc is None:
                        try:
                            rpc = Presence(cid)
                            rpc.connect()
                            self._discord_ipc_ok = True
                            if test and not g_found:
                                sess_start = int(time.time())
                        except Exception:
                            disconnect()
                            if last_ui != "nodisc":
                                last_ui = "nodisc"
                                self._set_status_ui("idle", L("Нет Discord", 'No Discord'), "red", L("Discord не запущен", 'Discord not running'))
                            self.config_dirty = False
                            self.wakeup_event.wait(1.5 if dpids else 4)
                            self.wakeup_event.clear()
                            continue

                    payload = {"large_text": FIXED_LARGE_TEXT}
                    payload["start"] = sess_start
                    if len(str(cfg.get("icon_key", "")).strip()) >= 2:
                        payload["large_image"] = cfg["icon_key"].strip()
                    for k in ("details", "state"):
                        v = str(cfg.get(k, "")).strip()
                        if len(v) >= 2:
                            payload[k] = v

                    if cfg.get("button_enabled"):
                        btns = []
                        for lk, uk in (("button_label", "button_url"), ("button2_label", "button2_url")):
                            if lk == "button2_label" and not cfg.get("button2_enabled"):
                                continue
                            bl, bu = str(cfg.get(lk, "")).strip(), str(cfg.get(uk, "")).strip()
                            if bl and self._is_valid_rpc_url(bu):
                                btns.append({"label": bl[:32], "url": bu})
                        if btns:
                            payload["buttons"] = btns[:2]
                    try:
                        rpc.update(**payload)
                        showing, self.config_dirty, self._rpc_active_start = True, False, float(sess_start)
                        self.after(0, self._update_preview_timer)
                        last_ui = "active"
                        self._set_status_ui("active", L("Тест RPC", "Test RPC") if test else L("В игре (RPC)", "In Game (RPC)"), "green", L(f"Активен ({'Тест' if test else g_name})", f"Active ({'Test' if test else g_name})"))
                    except Exception:
                        disconnect()
                        last_ui = "err"
                        self._set_status_ui("idle", L("Ошибка RPC", 'RPC Error'), "red", L("Сбой RPC", 'RPC Fail'))
            elif showing or self.config_dirty or last_ui != "idle":
                disconnect()
                self.config_dirty, last_ui = False, "idle"
                self._set_status_ui("idle", L("Ожидание", 'Waiting'), "accent", L("Ожидание запуска игры", 'Waiting for game'))

            wait_sec = 4
            if self._launcher_exe_name and not g_found:
                wait_sec = min(wait_sec, 2.0)
            self.wakeup_event.wait(wait_sec)
            self.wakeup_event.clear()

        disconnect()

    # ==================== ОКНО (PRE-EMPTIVE DWM CLOAK В <Unmap> + FADE-IN В <Map>) ====================
    def _top_hwnd(self) -> int:
        return user32.GetParent(self.winfo_id()) or self.winfo_id()

    def _fade_in_main(self, steps: int = 7, step_ms: int = 13):
        if self._alpha_anim:
            self.after_cancel(self._alpha_anim)
            self._alpha_anim = None
        hwnd = self._top_hwnd()

        def _step(i: int):
            if self._overlay_mode or not self._window_visible:
                self._alpha_anim = None
                return
            e = 1.0 - (1.0 - i / steps) ** 3
            set_window_alpha(hwnd, max(0.05, min(1.0, e)))
            if i < steps:
                self._alpha_anim = self.after(step_ms, lambda: _step(i + 1))
            else:
                self._alpha_anim = None
                strip_layered_style(hwnd)

        _step(1)

    def _on_tk_unmap(self, ev):
        if ev.widget is self and self._window_visible and not self._overlay_mode:
            try:
                hwnd = self._top_hwnd()
                if user32.IsIconic(hwnd):
                    self._is_iconic = True
                    set_dwm_cloak(hwnd, True)
            except Exception:
                pass

    def _on_tk_map(self, ev):
        if ev.widget is self and self._is_iconic and self._window_visible and not self._overlay_mode:
            self._is_iconic = False
            try:
                hwnd = self._top_hwnd()
                self.attributes("-alpha", 0.0)
                self.update_idletasks()
                self.update()
                if self._alpha_anim:
                    self.after_cancel(self._alpha_anim)
                self._alpha_anim = self.after(14, lambda h=hwnd: (set_dwm_cloak(h, False), self._fade_in_main()))
            except Exception:
                set_dwm_cloak(self._top_hwnd(), False)

    def hide_to_tray(self):
        self._save_overlay_pos() if self._overlay_mode else self._save_main_position()
        self._window_visible = False
        if self._alpha_anim:
            try:
                self.after_cancel(self._alpha_anim)
            except Exception:
                pass
            self._alpha_anim = None

        is_ov = bool(self._overlay_mode)
        hwnd = self._top_hwnd()

        def _finish_hide():
            self._alpha_anim = None
            if self._window_visible:
                return
            try:
                set_dwm_cloak(hwnd, True)
                user32.EnableWindow(hwnd, False)
                user32.SetWindowPos(hwnd, HWND_BOTTOM, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)
                self._taskbar.set_visible(hwnd, False)
                if is_ov:
                    self.attributes("-alpha", self._ov_idle_alpha())
                else:
                    set_window_alpha(hwnd, 1.0)
                    strip_layered_style(hwnd)
            except Exception:
                self.withdraw()

        start_a = self._ov_idle_alpha() if is_ov else 1.0
        if not is_ov:
            set_window_alpha(hwnd, 1.0)

        def _fade_out(i: int = 1):
            if self._window_visible:
                self._alpha_anim = None
                return
            a = max(0.0, start_a * (1.0 - i / 5.0))
            if is_ov:
                try:
                    self.attributes("-alpha", a)
                except Exception:
                    _finish_hide()
                    return
            else:
                set_window_alpha(hwnd, a)
            if i < 5:
                self._alpha_anim = self.after(12, lambda: _fade_out(i + 1))
            else:
                self._alpha_anim = self.after(10, _finish_hide)

        _fade_out(1)

    def _clamp_window_to_monitors(self, force_refresh: bool = False):
        """Возвращает окно или оверлей в видимую рабочую область монитора (защита после игр с другим разрешением)."""
        try:
            mons = get_all_monitors(force=force_refresh)
            if not mons:
                return
            wx, wy = self.winfo_x(), self.winfo_y()
            ww, wh = max(120, self.winfo_width()), max(40, self.winfo_height())
            cx, cy = wx + ww // 2, wy + wh // 2
            best = min(mons, key=lambda r: (max(r[0] - cx, 0, cx - r[2]) ** 2 + max(r[1] - cy, 0, cy - r[3]) ** 2))
            ml, mt, mr, mb = best
            nx = min(max(ml + 8, wx), max(ml + 8, mr - ww - 8))
            ny = min(max(mt + 8, wy), max(mt + 8, mb - wh - 8))
            if abs(nx - wx) > 2 or abs(ny - wy) > 2:
                self.geometry(f"+{nx}+{ny}")
        except Exception:
            pass

    def show_window(self, force_full: bool = False):
        if force_full and self._overlay_mode:
            self._exit_overlay()
        self._window_visible = True
        if self._alpha_anim:
            try:
                self.after_cancel(self._alpha_anim)
            except Exception:
                pass
            self._alpha_anim = None
        self.hw_wakeup.set()
        self.media_wakeup.set()
        self._schedule_ui_tick(1000)
        is_ov = bool(self._overlay_mode)
        target_a = self._ov_idle_alpha() if is_ov else 1.0
        try:
            hwnd = self._top_hwnd()
            if is_ov:
                self.attributes("-alpha", 0.0)
            else:
                set_window_alpha(hwnd, 0.0)
            user32.EnableWindow(hwnd, True)
            self._taskbar.set_visible(hwnd, True)
            if user32.IsIconic(hwnd):
                user32.ShowWindow(hwnd, SW_RESTORE)
            self._sync_all_dashboards()
            self.update_idletasks()
            self._clamp_window_to_monitors(force_refresh=True)
            set_dwm_cloak(hwnd, False)
            user32.SetForegroundWindow(hwnd)

            def _fade_in(i: int = 1):
                if not self._window_visible:
                    self._alpha_anim = None
                    return
                e = 1.0 - (1.0 - i / 6.0) ** 3
                a = max(0.05, min(target_a, target_a * e))
                if is_ov:
                    try:
                        self.attributes("-alpha", a)
                    except Exception:
                        self._alpha_anim = None
                        return
                else:
                    set_window_alpha(hwnd, a)
                if i < 6:
                    self._alpha_anim = self.after(12, lambda: _fade_in(i + 1))
                else:
                    self._alpha_anim = None
                    if not is_ov:
                        strip_layered_style(hwnd)

            _fade_in(1)
        except Exception:
            self.deiconify()
            self.lift()
            self.focus_force()

    def on_window_close(self):
        self.hide_to_tray() if self.min_tray_var.get() else self._quit_app()

    def _quit_app(self):
        self._save_overlay_pos() if self._overlay_mode else self._save_main_position()
        self._flush_save_config()
        if self._game_session_start is not None:
            self._record_session(self._tracked_name or "GTA VI", self._game_session_start, int(time.time() - self._game_session_start), notify=False)
        save_json(STATS_PATH, self.stats_data)
        for ev in (self.stop_event, self.wakeup_event, self.hw_wakeup, self.media_wakeup):
            ev.set()
        self._fps_mon.stop()
        if self._alttab_muted and not self._alttab_prev_muted and self._tracked_pid:
            self._audio_ctrl.set_mute(self._tracked_pid, self._tracked_name, False)
        self._gpu_mon.close()
        self._clear_tooltips()
        if self.tray_popup:
            try:
                self.tray_popup.destroy()
            except Exception:
                pass
        self.tray_icon.stop()
        for h in (self._hicon_big, self._hicon_small):
            if h:
                user32.DestroyIcon(h)
        if _BG_BRUSH_HANDLE:
            try:
                gdi32.DeleteObject(_BG_BRUSH_HANDLE)
            except Exception:
                pass
        self.destroy()


if __name__ == "__main__":
    try:
        shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
        register_app_user_model_id(APP_USER_MODEL_ID, APP_DISPLAY_NAME, get_resource_path("icon.ico") or get_resource_path("icon.png"))
    except Exception:
        pass
    _mtx = kernel32.CreateMutexW(None, False, MUTEX_NAME)
    if kernel32.GetLastError() == 183:
        user32.MessageBoxW(0, L("VODKA RPC уже запущен – ищи значок в трее рядом с часами.", 'VODKA RPC is already running – check the system tray near the clock.'), "VODKA GTA RPC", 0x40)
    else:
        try:
            class _RECT(ctypes.Structure):
                _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]
            _wa = _RECT()
            if user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(_wa), 0):
                _ww, _wh = max(640, _wa.right - _wa.left), max(480, _wa.bottom - _wa.top)
                try:
                    _dpi = int(user32.GetDpiForSystem())
                except Exception:
                    _dpi = 96
                _sys_sc = max(1.0, _dpi / 96.0)
                if MAIN_W * _sys_sc > _ww * 0.94 or MAIN_H * _sys_sc > _wh * 0.92:
                    _fit = min((_ww * 0.94) / MAIN_W, (_wh * 0.92) / MAIN_H)
                    _ratio = round(max(0.65, min(1.0, _fit / _sys_sc)), 3)
                    if _ratio < 0.98:
                        ctk.set_window_scaling(_ratio)
                        ctk.set_widget_scaling(_ratio)
        except Exception:
            pass
        VodkaRPCApp().mainloop()
