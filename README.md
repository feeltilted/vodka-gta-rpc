# VODKA GTA RPC

[![Release](https://img.shields.io/github/v/release/feeltilted/vodka-gta-rpc?style=flat-square&color=5865F2)](https://github.com/feeltilted/vodka-gta-rpc/releases/latest)
[![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011%20x64-0078D6?style=flat-square)](https://github.com/feeltilted/vodka-gta-rpc/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-22C55E?style=flat-square)](https://github.com/feeltilted/vodka-gta-rpc/blob/main/LICENSE)

> 🇷🇺 **[Русский](#-русский)** &nbsp;|&nbsp; 🇬🇧 **[English](#-english)**

---

## 🇷🇺 Русский

**VODKA GTA RPC** — независимая компактная утилита с открытым исходным кодом для Windows, которая автоматически отображает игровой статус и текущий трек в **Discord Rich Presence** для любых выбранных `.exe`-процессов, а также добавляет лёгкий системный оверлей поверх окон с мониторингом ПК, FPS и управлением музыкой.

> **Важно:** репозиторий содержит исключительно оригинальный код утилиты на Python (`vodka_rpc.py`). Проект **не содержит** игровых файлов, ассетов, сборок, ссылок на скачивание игр и не вмешивается в память процессов.

### Возможности

- **Discord Rich Presence** — автоматическое определение запущенного процесса (по умолчанию отслеживаются `VODKA.exe`, `GTA6.exe`, `LarpCity.exe`, плюс можно добавить любые свои `.exe`), таймер сессии с защитой от сброса при краше (до 2 минут), авто-AFK и мгновенный реконнект при перезапуске Discord.
- **Музыка в Discord и оверлее** — захват текущего трека из Spotify, Я.Музыки, SoundCloud, VK, YouTube Music, браузера и других плееров через Windows SMTC, отображение названия и переключение треков прямо в оверлее.
- **Компактный оверлей поверх игры** — конструктор показателей (`CPU`, `RAM`, `GPU`, `FPS`, `1% Low`, часы в игре и заряд батареи на ноутбуке), авто-скрытие поверх полноэкранного видео (YouTube / Twitch), раздельная громкость колёсиком (музыка при наведении на обложку, игра или Windows в остальной области), `Ctrl + колёсико` для прозрачности и магнитное прилипание к центру и краям экрана.
- **FPS, 1% Low и история сессий** — встроенная загрузка официального [Intel PresentMon](https://github.com/GameTechDev/PresentMon), сохранение среднего FPS и пиковых нагрузок в историю (с автопометкой вероятной причины вылета и удалением сессий по ПКМ) и авто-бэкап статистики.
- **Скриншоты и утилиты** — скриншот игры, авто-мут игры при `Alt+Tab`, Game Boost (автоприоритет процесса), 3 темы оформления (`Vice Pink`, `Discord Dark`, `Monochrome`), поддержка HiDPI-экранов и интерфейс на русском / английском.
- **Автообновление и установка без прав админа** — устанавливается в `%LocalAppData%` как Discord или Telegram и обновляется в один клик прямо из программы с проверкой `SHA-256`.

### Скриншоты

**Главное окно** — настройка статуса Discord с живым предпросмотром, управление музыкой, статистика сессий и мониторинг ПК:

![Главное окно](assets/main.png)

**Активность в профиле Discord** — автоматический игровой статус с таймером и текущий трек:

<p><img src="assets/discord.png" alt="Статус в Discord" width="360" /></p>

**Компактный оверлей поверх игры** — нагрузка CPU/RAM/GPU, FPS, часы в игре и управление музыкой без сворачивания игры:

<p><img src="assets/overlay.png" alt="Компактный оверлей" width="520" /></p>

### Установка

1. Скачайте последний установщик **`VODKA_GTA_RPC_Setup_v3.1.5.exe`** на странице [**Releases**](https://github.com/feeltilted/vodka-gta-rpc/releases/latest).
2. Запустите файл и выберите язык (Русский / English).
   > Если Windows SmartScreen покажет предупреждение «Система Windows защитила ваш компьютер» — нажмите **«Подробнее» → «Выполнить в любом случае»** (установщик бесплатный и не имеет платной цифровой подписи, весь код открыт в этом репозитории).
3. При желании отметьте галочку **«Установить счётчик FPS и 1% Low (Intel PresentMon)»** прямо в установщике.

### Частые вопросы

- **Не показывается FPS / 1% Low?**
  Для чтения кадров через Intel PresentMon требуются права администратора. Включите счётчик во вкладке *Настройки → Оверлей и система* и нажмите **«Запустить от админа»** (или откройте *Инфо и логи → Диагностика*).
- **Где хранятся настройки и скриншоты?**
  Настройки и статистика: `%AppData%\VODKA GTA RPC\`. Скриншоты: папка *Изображения\VODKA GTA RPC* (быстрые кнопки есть внизу вкладки *Настройки*).
- **Почему на VirusTotal могут быть 1–2 срабатывания (например, DeepInstinct или Arctic Wolf)?**
  Установщик собран на Python (PyInstaller + Inno Setup) без платной цифровой подписи, поэтому отдельные агрессивные ML/облачные сканеры (вроде `DeepInstinct` или `Arctic Wolf`) иногда выдают ложные пометки `MALICIOUS` / `Unsafe`, при этом все основные антивирусы (Windows Defender, Kaspersky, Dr.Web, ESET, BitDefender и др.) показывают полную чистоту. Весь исходный код открыт в `vodka_rpc.py` — вы всегда можете проверить его, сверить `SHA-256` или собрать `.exe` самостоятельно через `build_release.bat`.

### Запуск и сборка из исходников

```bash
pip install -r requirements.txt
python vodka_rpc.py
```

Для сборки собственного установщика Windows установите [Inno Setup 6/7](https://jrsoftware.org/isdl.php) и запустите `build_release.bat`.

---

## 🇬🇧 English

**VODKA GTA RPC** is an independent, lightweight, open-source Windows utility that automatically displays your active gameplay status and currently playing music in **Discord Rich Presence** for any user-selected `.exe` process, paired with a compact system overlay featuring hardware monitoring, FPS, and media controls.

> **Notice:** This repository contains exclusively original Python source code (`vodka_rpc.py`) for a standalone desktop overlay and Discord IPC client. It contains **no** game files, proprietary assets, binaries, download links, or memory-injection/modification code.

### Features

- **Discord Rich Presence** — automatic process detection (tracks `VODKA.exe`, `GTA6.exe`, `LarpCity.exe` by default, plus any custom `.exe` processes), crash-resistant session timer (up to 2 min grace period), Auto-AFK, and instant reconnect when Discord restarts.
- **Music in Discord & Overlay** — reads the active track from Spotify, browsers, and desktop players via Windows SMTC, displays track titles, and provides playback controls right in the overlay.
- **Compact In-Game Overlay** — customizable widgets (`CPU`, `RAM`, `GPU`, `FPS`, `1% Low`, in-game clock, and laptop battery indicator), automatic hide over fullscreen video (YouTube / Twitch), split mouse-wheel volume (music over the cover art, game or Windows everywhere else), `Ctrl + scroll` opacity adjustment, and magnetic snapping to screen edges and top center.
- **FPS, 1% Low & Session History** — built-in download for official [Intel PresentMon](https://github.com/GameTechDev/PresentMon), average FPS and peak hardware stats saved to your play history (with automatic crash-hint notes and right-click session deletion), plus automatic stats backup.
- **Screenshots & Quality of Life** — game screenshots, `Alt+Tab` auto-mute, Game Boost (automatic process priority), 3 themes (`Vice Pink`, `Discord Dark`, `Monochrome`), HiDPI scaling support, and full RU/EN localization.
- **No-Admin Installer & Auto-Updates** — installs cleanly into `%LocalAppData%` without admin privileges and updates in one click via GitHub Releases with `SHA-256` verification.

### Screenshots

**Main window** — Discord status customization with live preview, music controls, session stats, and real-time hardware monitoring:

![Main window](assets/main_en.png)

**Discord profile activity** — automatic game presence with elapsed timer and currently playing track:

<p><img src="assets/discord_en.png" alt="Discord Rich Presence" width="360" /></p>

**Compact in-game overlay** — CPU/RAM/GPU load, FPS, in-game clock, and media controls without Alt-Tabbing:

<p><img src="assets/overlay_en.png" alt="In-game overlay" width="520" /></p>

### Installation

1. Download the latest **`VODKA_GTA_RPC_Setup_v3.1.5.exe`** from the [**Releases**](https://github.com/feeltilted/vodka-gta-rpc/releases/latest) page.
2. Run the installer and pick your preferred language (English / Русский).
   > If Windows SmartScreen displays a warning, click **More info → Run anyway** (this free open-source app does not use a paid code-signing certificate; all source code is open in this repository).
3. Optionally check **Install FPS & 1% Low counter (Intel PresentMon)** during setup.

### FAQ

- **FPS / 1% Low isn't showing up?**
  Intel PresentMon requires Administrator privileges to read frame timings. Enable FPS in *Settings → Overlay & System* and click **Run as Admin** (or check *Info & Logs → Diagnostics*).
- **Where are config files and screenshots saved?**
  Config & stats: `%AppData%\VODKA GTA RPC\`. Screenshots: *Pictures\VODKA GTA RPC* (shortcuts are available at the bottom of *Settings*).
- **Why might VirusTotal show 1–2 flags (such as DeepInstinct or Arctic Wolf)?**
  The installer is packaged from Python (PyInstaller + Inno Setup) without a paid code-signing certificate, so a couple of generic ML/cloud scanners (such as `DeepInstinct` or `Arctic Wolf`) may flag it as `MALICIOUS` / `Unsafe`, while all major antiviruses (Windows Defender, Kaspersky, Dr.Web, ESET, BitDefender, etc.) report it as completely clean. The entire source code is open in `vodka_rpc.py` — you can inspect it anytime, verify its `SHA-256`, or build the `.exe` yourself via `build_release.bat`.

### Running & Building from Source

```bash
pip install -r requirements.txt
python vodka_rpc.py
```

To build the Windows installer yourself, install [Inno Setup 6/7](https://jrsoftware.org/isdl.php) and run `build_release.bat`.

---

## Лицензия и дисклеймер / License & Disclaimer

Distributed under the **MIT License**. See [LICENSE](https://github.com/feeltilted/vodka-gta-rpc/blob/main/LICENSE) for details.

> **RU:** Это полностью независимая утилита мониторинга и Discord Rich Presence, написанная с нуля на Python. Проект не связан с Rockstar Games, Take-Two Interactive, Discord Inc. или какими-либо сторонними проектами, не одобрен ими, не содержит и не распространяет игровые файлы, ассеты, исходный код игр или ссылки на их загрузку, а также не модифицирует память и файлы игр. Утилита работает исключительно через стандартные API Windows (список процессов, системный медиаплеер SMTC) и локальный Discord IPC. Все упоминания торговых марок принадлежат их правообладателям и приводятся исключительно для указания совместимости. Если вы являетесь правообладателем и у вас есть вопросы по содержимому репозитория, пожалуйста, откройте Issue для оперативного рассмотрения.
>
> **EN:** This is a fully independent hardware-monitoring and Discord Rich Presence utility written from scratch in Python. It is not affiliated with, endorsed by, or associated with Rockstar Games, Take-Two Interactive, Discord Inc., or any third-party game project. This repository neither contains nor distributes any game files, copyrighted assets, reverse-engineered code, or download links, and does not read, hook, or modify game memory or files. It operates solely via standard Windows APIs (process listing, Windows SMTC) and local Discord IPC. All trademarks belong to their respective owners and are referenced solely for descriptive compatibility. If you are a rights holder with any concerns regarding this repository, please open an Issue for prompt review.

---

<p align="center">
  <sub>Built with ✦ <a href="https://gemini.google.com">Gemini</a> · Made by <a href="https://github.com/feeltilted">feeltilted</a></sub>
</p>
