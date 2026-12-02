from customtkinter import *
from tkinter import messagebox
from concurrent.futures import ThreadPoolExecutor
import tkinter.font as tkfont
from PIL import Image
from urllib.request import urlopen, Request
from urllib.error import HTTPError, URLError
from io import BytesIO
from urllib.parse import urlparse, parse_qs
import webbrowser
import json
import os
import re

try:
    from config import API_KEY
except ImportError:
    API_KEY = ""

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(APP_DIR, "watch_later.json")

set_appearance_mode("dark")
set_default_color_theme("dark-blue")

YT_BLACK = "#0F0F0F"
YT_DARK = "#181818"
YT_PANEL = "#212121"
YT_HOVER = "#383838"

# Rossi
YT_RED = "#B00000"
YT_RED_HOVER = "#8B0000"
YT_DARK_RED = "#700000"
YT_DARK_RED_HOVER = "#500000"

# Verdi
YT_GREEN = "#145A32"
YT_GREEN_HOVER = "#0E4425"

# Grigi e testi
YT_WHITE = "#FFFFFF"
YT_GRAY = "#AAAAAA"
YT_LIGHT_GRAY = "#D6D6D6"
YT_LIGHTER = "#EAEAEA"

root = CTk()
root.title("Youtube Guarda Più Tardi")
root.geometry("900x700")
root.configure(fg_color=YT_BLACK)

def center_window(window, width=None, height=None):
    window.update_idletasks()

    # Se le dimensioni non vengono passate,
    # usa quelle effettive della finestra
    if width is None:
        width = window.winfo_width()

    if height is None:
        height = window.winfo_height()

    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()

    x = (screen_width - width) // 2
    y = (screen_height - height) // 2

    window.geometry(f"{width}x{height}+{x}+{y}")

# Centra la finestra principale dopo che Tkinter
# ha completato la costruzione e il rendering
root.after(100, lambda: center_window(root, 900, 700))

def make_all_bold(window):
    for widget in window.winfo_children():

        try:
            current_font = widget.cget("font")

            font_info = tkfont.Font(
                root=window,
                font=current_font
            )

            family = font_info.actual("family")
            size = font_info.actual("size")

            widget.configure(
                font=(family, size, "bold")
            )
        except Exception:
            pass

        make_all_bold(widget)

# =========================================================
# TEMA YOUTUBE
# =========================================================

pending_video = None
videos = []
folders = []
selected_folder = "Home"

# =========================================================
# GESTIONE DATI
# =========================================================

def load_data():
    global folders

    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

                # Compatibilità con il vecchio formato JSON (lista di video)
                if isinstance(data, list):
                    folders = []
                    for video in data:
                        video.setdefault("folder", "")
                    return data

                # Nuovo formato JSON
                if isinstance(data, dict):
                    folders = data.get("folders", [])
                    video_list = data.get("videos", [])

                    for video in video_list:
                        video.setdefault("folder", "")

                    return video_list

        except (json.JSONDecodeError, OSError) as error:
            print(f"Errore lettura archivio: {error}")

    folders = []
    return []


def save_data(video_list):
    data = {
        "folders": folders,
        "videos": video_list
    }

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

# =========================================================
# CARTELLE
# =========================================================

folder_label_map = {}

def get_folder_options():
    global folder_label_map

    folder_label_map = {
        "Home": "Home"
    }

    options = ["Home"]

    for folder in folders:
        count = sum(
            1 for video in videos
            if video.get("folder", "") == folder
        )

        label = f"{folder} ({count})"

        folder_label_map[label] = folder
        options.append(label)

    return options

def refresh_folder_menu():
    options = get_folder_options()

    folder_menu.configure(values=options)

    selected_label = next(
        (
            label for label, name in folder_label_map.items()
            if name == selected_folder
        ),
        "Home"
    )

    folder_menu.set(selected_label)
    folder_menu.update_idletasks()

def select_folder(folder_name):
    global selected_folder

    selected_folder = folder_label_map.get(
        folder_name,
        folder_name
    )

    refresh_folder_menu()

    load_videos(videos_container, videos)

def create_folder():
    global selected_folder

    dialog = CTkInputDialog(
        text="Inserisci il nome della nuova cartella:",
        title="Crea cartella"
    )
    dialog.bind("<Return>", lambda event: dialog._ok_event())
    make_all_bold(dialog)

    center_window(dialog, 300, 150)
    dialog.bind("<Return>", lambda event: dialog._ok_event())

    folder_name = dialog.get_input()

    if not folder_name:
        return

    folder_name = folder_name.strip()

    if not folder_name:
        return

    if folder_name == "Home":
        status_label.configure(
            text="Questo nome è riservato.",
            text_color="orange"
        )
        return

    if folder_name in folders:
        status_label.configure(
            text="Esiste già una cartella con questo nome.",
            text_color="orange"
        )
        return

    folders.append(folder_name)
    selected_folder = folder_name

    save_data(videos)
    refresh_folder_menu()
    load_videos(videos_container, videos)

    status_label.configure(
        text=f"Cartella '{folder_name}' creata.",
        text_color="#00C800"
    )


def rename_folder():
    global selected_folder

    if selected_folder == "Home":
        status_label.configure(
            text="Seleziona prima una cartella da rinominare.",
            text_color="orange"
        )
        return

    dialog = CTkInputDialog(
        text="Inserisci il nuovo nome della cartella:",
        title="Rinomina cartella"
    )
    dialog.bind("<Return>", lambda event: dialog._ok_event())
    make_all_bold(dialog)

    center_window(dialog, 300, 150)
    dialog.bind("<Return>", lambda event: dialog._ok_event())

    new_name = dialog.get_input()

    if not new_name:
        return

    new_name = new_name.strip()

    if not new_name:
        return

    if new_name == "Home":
        status_label.configure(
            text="Questo nome è riservato.",
            text_color="orange"
        )
        return

    if new_name in folders and new_name != selected_folder:
        status_label.configure(
            text="Esiste già una cartella con questo nome.",
            text_color="orange"
        )
        return

    old_name = selected_folder

    folders[folders.index(old_name)] = new_name

    for video in videos:
        if video.get("folder", "") == old_name:
            video["folder"] = new_name

    selected_folder = new_name

    save_data(videos)
    refresh_folder_menu()
    load_videos(videos_container, videos)

    status_label.configure(
        text=f"Cartella rinominata in '{new_name}'.",
        text_color="#00C800"
    )

def delete_folder():
    global selected_folder

    if selected_folder == "Home":
        status_label.configure(
            text="Seleziona prima una playlist da eliminare.",
            text_color="orange"
        )
        return

    folder_to_delete = selected_folder

    confirm = messagebox.askyesno(
        "Elimina Playlist",
        "Sicuro di voler eliminare la Playlist e TUTTI i suoi video?",
        parent=root
    )

    if not confirm:
        return

    # Rimuove tutti i video appartenenti alla playlist
    videos[:] = [
        video for video in videos
        if video.get("folder", "") != folder_to_delete
    ]

    # Rimuove la playlist
    folders.remove(folder_to_delete)

    # Torna alla Home
    selected_folder = "Home"

    save_data(videos)

    refresh_folder_menu()
    load_videos(videos_container, videos)

    status_label.configure(
        text=f"Playlist '{folder_to_delete}' eliminata.",
        text_color="#00C800"
    )

# =========================================================
# YOUTUBE
# =========================================================

def extract_video_id(url):
    """Estrae l'ID da URL watch, youtu.be, shorts, embed o live."""
    parsed = urlparse(url.strip())
    host = parsed.netloc.lower().split(":")[0]

    if host in ("youtu.be", "www.youtu.be"):
        video_id = parsed.path.strip("/").split("/")[0]

    elif host.endswith("youtube.com") or host.endswith("youtube-nocookie.com"):
        if parsed.path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [""])[0]
        else:
            parts = [part for part in parsed.path.split("/") if part]
            video_id = parts[1] if len(parts) >= 2 and parts[0] in (
                "shorts", "embed", "live", "v"
            ) else ""

    else:
        video_id = ""

    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id or ""):
        raise ValueError(
            "URL YouTube non riconosciuto. Incolla il link completo di un video."
        )

    return video_id


def format_duration(iso_duration):
    """Converte ISO 8601 in H:MM:SS o M:SS."""
    match = re.fullmatch(
        r"P(?:(\d+)D)?T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?",
        iso_duration
    )

    if not match:
        return iso_duration

    days, hours, minutes, seconds = (
        int(value or 0) for value in match.groups()
    )

    total_seconds = (((days * 24) + hours) * 60 + minutes) * 60 + seconds
    h, remainder = divmod(total_seconds, 3600)
    m, s = divmod(remainder, 60)

    if h:
        return f"{h}:{m:02d}:{s:02d}"

    return f"{m}:{s:02d}"


def get_video_information(url):
    if not API_KEY or API_KEY == "INSERISCI_LA_TUA_API_KEY":
        raise RuntimeError(
            "API Key mancante. Inserisci la tua chiave nel file config.py."
        )

    video_id = extract_video_id(url)

    api_url = (
        "https://www.googleapis.com/youtube/v3/videos"
        f"?part=snippet,contentDetails&id={video_id}&key={API_KEY}"
    )

    request = Request(api_url, headers={"User-Agent": "WatchLater/1.0"})

    try:
        with urlopen(request, timeout=15) as response:
            result = json.loads(response.read().decode("utf-8"))

    except HTTPError as error:
        try:
            details = json.loads(error.read().decode("utf-8"))
            message = details.get("error", {}).get("message", str(error))
        except Exception:
            message = str(error)

        raise RuntimeError(f"Errore YouTube API: {message}") from error

    except URLError as error:
        raise RuntimeError(
            f"Errore di connessione: {error.reason}"
        ) from error

    except TimeoutError as error:
        raise RuntimeError(
            "La richiesta a YouTube è scaduta. Riprova."
        ) from error

    items = result.get("items", [])

    if not items:
        raise ValueError(
            "Video non trovato o non accessibile tramite l'API. "
            "Controlla il link e riprova."
        )

    item = items[0]
    snippet = item["snippet"]
    content = item["contentDetails"]

    thumbnails = snippet.get("thumbnails", {})
    thumbnail_url = ""

    for quality in ("maxres", "standard", "high", "medium", "default"):
        if quality in thumbnails:
            thumbnail_url = thumbnails[quality]["url"]
            break

    if not thumbnail_url:
        raise RuntimeError(
            "YouTube non ha restituito una miniatura per questo video."
        )

    return {
        "title": snippet.get("title", "Titolo non disponibile"),
        "channel": snippet.get("channelTitle", "Canale non disponibile"),
        "duration": format_duration(content.get("duration", "")),
        "thumbnail_url": thumbnail_url,
        "video_url": f"https://www.youtube.com/watch?v={video_id}",
        "folder": ""
    }


# =========================================================
# MINIATURE E APERTURA VIDEO
# =========================================================

# =========================================================
# MINIATURE - CACHE E DOWNLOAD IN BACKGROUND
# =========================================================

# Cache delle miniature già caricate
thumbnail_cache = {}

# URL delle miniature attualmente in download
thumbnail_loading = set()

# Widget in attesa della stessa miniatura
thumbnail_waiters = {}

# URL delle miniature che hanno fallito il download
thumbnail_failed = set()

# Massimo 4 download contemporanei
thumbnail_executor = ThreadPoolExecutor(max_workers=4)

def load_thumbnail_async(url, thumbnail_button):
    # Se l'URL è vuoto, non eseguire alcuna richiesta
    if not url:
        thumbnail_button.configure(
            text="Miniatura\nnon disponibile"
        )
        return

    # Se la miniatura è già in cache, riutilizzala
    if url in thumbnail_cache:
        thumbnail_button.configure(
            image=thumbnail_cache[url],
            text=""
        )

        thumbnail_button.image = thumbnail_cache[url]
        return

    # Se il download è già fallito, evita di ripeterlo
    if url in thumbnail_failed:
        thumbnail_button.configure(
            text="Miniatura\nnon disponibile"
        )
        return

    if url in thumbnail_loading:
        thumbnail_waiters.setdefault(url, []).append(thumbnail_button)
        return

    thumbnail_loading.add(url)

    thumbnail_waiters[url] = [thumbnail_button]

    thumbnail_button.configure(
        text="Caricamento..."
    )

    # -----------------------------------------------------
    # DOWNLOAD E PREPARAZIONE IMMAGINE (THREAD SECONDARIO)
    # -----------------------------------------------------

    def download_thumbnail():
        image = None

        try:
            request = Request(
                url,
                headers={"User-Agent": "Mozilla/5.0"}
            )

            with urlopen(request, timeout=10) as response:
                image_data = response.read()

            image = Image.open(
                BytesIO(image_data)
            ).convert("RGB")

            image.thumbnail((120, 68))

        except Exception as error:
            print(f"Errore caricamento miniatura: {error}")

        # Il risultato viene consegnato al thread principale
        try:
            root.after(
                0,
                lambda: finish_thumbnail(
                    url,
                    image,
                    thumbnail_button
                )
            )
        except Exception:
            pass

    thumbnail_executor.submit(download_thumbnail)

def finish_thumbnail(url, image, thumbnail_button):
    thumbnail_loading.discard(url)

    waiting_buttons = thumbnail_waiters.pop(url, [])

    # Se il download è fallito
    if image is None:
        thumbnail_failed.add(url)

        for button in waiting_buttons:
            try:
                if button.winfo_exists():
                    button.configure(
                        text="Miniatura\nnon disponibile"
                    )
            except Exception:
                pass

        return

    # Creazione CTkImage nel thread principale
    thumbnail = CTkImage(
        light_image=image,
        dark_image=image,
        size=(120, 68)
    )

    # Salva nella cache
    thumbnail_cache[url] = thumbnail

    # Aggiorna tutti i widget che attendono questa miniatura
    for button in waiting_buttons:
        try:
            if button.winfo_exists():
                button.configure(
                    image=thumbnail,
                    text=""
                )

                button.image = thumbnail

        except Exception:
            pass

def open_video(url):
    webbrowser.open(url)

# =========================================================
# VISUALIZZAZIONE VIDEO
# =========================================================

def load_videos(videos_container, video_list):
    for widget in videos_container.winfo_children():
        widget.destroy()

    # HOME: non mostra e non carica alcun video
    if selected_folder == "Home":
        return

    # Mostra solamente i video della playlist selezionata
    filtered_videos = [
        (idx, video)
        for idx, video in enumerate(video_list)
        if video.get("folder", "") == selected_folder
    ]

    if not filtered_videos:
        CTkLabel(
            videos_container,
            text="Questa playlist è vuota.",
            font=("Arial", 14),
            text_color=YT_LIGHTER
        ).pack(pady=20)
        return

    for idx, video in filtered_videos:

        video_frame = CTkFrame(
            videos_container,
            fg_color=YT_DARK,
            corner_radius=10
        )
        video_frame.pack(fill="x", padx=5, pady=5)

        # -------------------------------------------------
        # THUMBNAIL
        # -------------------------------------------------

        thumbnail_button = CTkButton(
            video_frame,
            text="Caricamento...",
            command=lambda url=video["video_url"]: open_video(url),
            width=120,
            height=68,
            corner_radius=0,
            border_width=0,
            fg_color=YT_DARK_RED,
            hover_color=YT_DARK_RED_HOVER,
            text_color=YT_WHITE
        )

        thumbnail_button.pack(
            side="left",
            padx=5,
            pady=5
        )

        # Avvia il caricamento senza bloccare la GUI
        load_thumbnail_async(
            video.get("thumbnail_url", ""),
            thumbnail_button
        )

        # -------------------------------------------------
        # INFORMAZIONI VIDEO
        # -------------------------------------------------

        info_frame = CTkFrame(
            video_frame,
            fg_color=YT_DARK
        )

        info_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

        # Titolo - ora è una Label e non un Button
        CTkLabel(
            info_frame,
            text=video.get("title", "Titolo"),
            anchor="w",
            text_color=YT_WHITE,
            wraplength=500
        ).pack(fill="x")

        # Canale
        CTkLabel(
            info_frame,
            text=video.get("channel", ""),
            anchor="w"
        ).pack(fill="x")

        # Durata
        CTkLabel(
            info_frame,
            text=video.get("duration", ""),
            anchor="w"
        ).pack(fill="x")

        # -------------------------------------------------
        # PULSANTI MODIFICA / ELIMINA
        # -------------------------------------------------

        buttons_frame = CTkFrame(video_frame)
        buttons_frame.pack(
            side="right",
            padx=5
        )

        edit_btn = CTkButton(
            buttons_frame,
            text="Modifica",
            command=lambda vid=idx: edit_video(
                vid, video_list, videos_container
            ),
            width=80,
            fg_color=YT_HOVER,
            hover_color="#505050",
            text_color=YT_LIGHTER
        )

        edit_btn.pack(
            side="top",
            pady=2
        )

        delete_btn = CTkButton(
            buttons_frame,
            text="Elimina",
            command=lambda vid=idx: delete_video(
                vid, video_list, videos_container
            ),
            width=80,
            fg_color=YT_HOVER,
            hover_color="#505050",
            text_color=YT_LIGHTER
        )

        delete_btn.pack(
            side="bottom",
            pady=2
        )

    videos_container.update_idletasks()

def delete_video(video_id, video_list, videos_container):
    video_list.pop(video_id)
    save_data(video_list)
    load_videos(videos_container, video_list)


# =========================================================
# MODIFICA VIDEO ARCHIVIATO
# =========================================================

def update_video(video_id, entries, folder_var, error_label, video_list, videos_container, edit_window):
    global selected_folder

    folder_value = folder_var.get()

    # "Tutti i video" non è una cartella reale
    if folder_value == "Home":
        folder_value = ""

    updated_video = {
        "title": entries["title"].get().strip(),
        "channel": entries["channel"].get().strip(),
        "duration": entries["duration"].get().strip(),
        "thumbnail_url": entries["thumbnail_url"].get().strip(),
        "video_url": entries["video_url"].get().strip(),
        "folder": folder_value
    }

    required_fields = [
        updated_video["title"],
        updated_video["channel"],
        updated_video["duration"],
        updated_video["thumbnail_url"],
        updated_video["video_url"]
    ]

    if not all(required_fields):
        error_label.configure(text="Compila tutti i campi.")
        return

    # Aggiorna il video
    video_list[video_id] = updated_video

    # Salva nel JSON
    save_data(video_list)

    # Vai direttamente alla cartella di destinazione
    if folder_value:
        selected_folder = folder_value
    else:
        selected_folder = "Home"

    # Aggiorna menu e visualizzazione
    refresh_folder_menu()
    load_videos(videos_container, video_list)

    # Chiudi la finestra
    edit_window.destroy()

def edit_video(video_id, video_list, videos_container):
    edit_window = CTkToplevel(root)
    edit_window.title("Modifica Video")
    edit_window.geometry("600x470")
    center_window(edit_window, 600, 470)
    edit_window.grab_set()
    edit_window.bind(
        "<Return>",
        lambda event: update_button.invoke()
    )

    input_frame = CTkFrame(edit_window)
    input_frame.pack(fill="x", padx=10, pady=10)

    entries = {}

    fields = {
        "title": "Titolo Video",
        "channel": "Nome Canale",
        "duration": "Durata",
        "thumbnail_url": "URL Immagine Anteprima",
        "video_url": "URL Video"
    }

    for key, placeholder in fields.items():
        entry = CTkEntry(input_frame, placeholder_text=placeholder)
        entry.pack(fill="x", padx=5, pady=3)
        entry.insert(0, video_list[video_id].get(key, ""))
        entries[key] = entry

    CTkLabel(
        input_frame,
        text="Sposta nella cartella:"
    ).pack(anchor="w", padx=5, pady=(10, 2))

    # Se il video non ha una cartella,
    # mostra "Tutti i video" anziché una voce vuota
    current_folder = video_list[video_id].get("folder", "")

    if not current_folder:
        current_folder = "Home"

    folder_var = StringVar(value=current_folder)

    # La prima voce non sarà più vuota
    folder_options = ["Home"] + folders

    folder_menu_edit = CTkOptionMenu(
        input_frame,
        variable=folder_var,
        values=folder_options,
        fg_color=YT_DARK_RED,
        button_color=YT_DARK_RED,
        button_hover_color=YT_DARK_RED_HOVER,
        dropdown_fg_color=YT_PANEL,
        dropdown_hover_color=YT_DARK_RED,
        text_color=YT_WHITE,
        dropdown_text_color=YT_WHITE
    )
    folder_menu_edit.pack(fill="x", padx=5, pady=5)

    error_label = CTkLabel(
        input_frame,
        text="",
        text_color="red"
    )
    error_label.pack(pady=3)

    buttons_frame = CTkFrame(input_frame)
    buttons_frame.pack(fill="x", padx=5, pady=8)

    update_button = CTkButton(
    buttons_frame,
    text="Aggiorna",
    command=lambda: update_video(
        video_id,
        entries,
        folder_var,
        error_label,
        video_list,
        videos_container,
        edit_window
    ),
    fg_color=YT_GREEN,
    hover_color=YT_GREEN_HOVER,
    text_color=YT_WHITE)

    update_button.pack(pady=5)

    # Invio = Aggiorna
    edit_window.bind(
        "<Return>",
        lambda event: update_button.invoke()
    )

    # Se si utilizza un bind("<Enter>") e bind("<Leave>"), si può applicare questo per adattare "video_frame" al nome effettivo del contenitore della thumbnail
    # def on_thumbnail_enter(event):
    # video_frame.configure(fg_color=YT_DARK_RED)

    # def on_thumbnail_leave(event):
    #     video_frame.configure(fg_color=YT_DARK)

    CTkButton(
        buttons_frame,
        text="Annulla",
        command=edit_window.destroy,
        fg_color=YT_RED,
        hover_color=YT_RED_HOVER,
        text_color=YT_WHITE

    ).pack(pady=5)

    make_all_bold(root)

# =========================================================
# MODIFICA VIDEO APPENA RECUPERATO
# =========================================================

def update_pending_preview():
    title_preview.configure(text=pending_video["title"])
    channel_preview.configure(text=pending_video["channel"])
    duration_preview.configure(
        text=f"Durata: {pending_video['duration']}"
    )


def edit_pending_video():
    global pending_video

    if not pending_video:
        return

    edit_window = CTkToplevel(root)
    edit_window.title("Modifica dati del video")
    edit_window.geometry("600x380")
    center_window(edit_window, 600, 380)
    edit_window.resizable(False, False)
    edit_window.transient(root)
    edit_window.grab_set()

    input_frame = CTkFrame(edit_window)
    input_frame.pack(fill="both", expand=True, padx=10, pady=10)

    entries = {}

    fields = {
        "title": "Titolo Video",
        "channel": "Nome Canale",
        "duration": "Durata",
        "thumbnail_url": "URL Immagine Anteprima",
        "video_url": "URL Video"
    }

    for key, placeholder in fields.items():
        entry = CTkEntry(
            input_frame,
            placeholder_text=placeholder,
            height=35
        )
        entry.pack(fill="x", padx=8, pady=5)
        entry.insert(0, pending_video.get(key, ""))
        entries[key] = entry

    message_label = CTkLabel(input_frame, text="", text_color="red")
    message_label.pack(pady=5)

    def save_pending_changes():
        global pending_video

        updated_video = {
            key: entry.get().strip()
            for key, entry in entries.items()
        }

        if not all(updated_video.values()):
            message_label.configure(
                text="Compila tutti i campi prima di salvare."
            )
            return

        try:
            video_id = extract_video_id(updated_video["video_url"])
            updated_video["video_url"] = (
                f"https://www.youtube.com/watch?v={video_id}"
            )
        except ValueError as error:
            message_label.configure(text=str(error))
            return

        pending_video = updated_video

        update_pending_preview()

        status_label.configure(
            text="Modifiche applicate all'anteprima. Premi Aggiungi Video per salvare.",
            text_color="#00C800"
        )

        edit_window.destroy()

    buttons_frame = CTkFrame(input_frame, fg_color="transparent")
    buttons_frame.pack(fill="x", pady=10)

    save_button = CTkButton(
    buttons_frame,
    text="Salva modifiche",
    command=save_pending_changes,
    fg_color=YT_GREEN,
    hover_color=YT_GREEN_HOVER,
    text_color=YT_WHITE
    )
    save_button.pack(side="left", expand=True, padx=5)
    edit_window.bind(
        "<Return>",
        lambda event: save_button.invoke()
    )

    CTkButton(
        buttons_frame,
        text="Annulla",
        command=edit_window.destroy,
        fg_color=YT_RED,
        hover_color=YT_RED_HOVER,
        text_color=YT_WHITE
    ).pack(side="left", expand=True, padx=5)

    make_all_bold(root)

# =========================================================
# RECUPERO VIDEO API
# =========================================================

def fetch_video():
    global pending_video

    url = url_entry.get().strip()

    if not url:
        status_label.configure(
            text="Incolla prima un URL YouTube.",
            text_color="orange"
        )
        return

    fetch_button.configure(state="disabled", text="Attendi...")
    add_button.configure(state="disabled")
    edit_pending_button.configure(state="disabled")

    status_label.configure(
        text="Recupero informazioni da YouTube...",
        text_color=("gray20", "gray80")
    )

    root.update_idletasks()

    try:
        pending_video = get_video_information(url)

        # Assegna la cartella attualmente selezionata,
        # se non si sta visualizzando l'archivio generale.
        if selected_folder != "Home":
            pending_video["folder"] = selected_folder
        else:
            pending_video["folder"] = ""

        update_pending_preview()

        add_button.configure(state="normal")
        edit_pending_button.configure(state="normal")

        status_label.configure(
            text="Informazioni recuperate correttamente.",
            text_color="#00C800"
        )

    except Exception as error:
        pending_video = None

        title_preview.configure(text="")
        channel_preview.configure(text="")
        duration_preview.configure(text="")

        add_button.configure(state="disabled")
        edit_pending_button.configure(state="disabled")

        status_label.configure(
            text=str(error),
            text_color="red"
        )

    finally:
        fetch_button.configure(
            state="normal",
            text="Recupera informazioni"
        )

# =========================================================
# AGGIUNTA VIDEO
# =========================================================

def add_video():
    global pending_video

    if not pending_video:
        return

    # Obbliga l'utente a selezionare una playlist
    if selected_folder == "Home":
        status_label.configure(
            text="Crea e seleziona una playlist prima di aggiungere un video.",
            text_color="orange"
        )
        return

    if selected_folder not in folders:
        status_label.configure(
            text="La playlist selezionata non esiste.",
            text_color="orange"
        )
        return

    # Assegna la destinazione obbligatoria
    pending_video["folder"] = selected_folder

    videos.append(pending_video.copy())

    save_data(videos)

    refresh_folder_menu()
    load_videos(videos_container, videos)

    pending_video = None

    url_entry.delete(0, "end")

    title_preview.configure(text="")
    channel_preview.configure(text="")
    duration_preview.configure(text="")

    add_button.configure(state="disabled")
    edit_pending_button.configure(state="disabled")

    status_label.configure(
        text="Video aggiunto alla playlist!",
        text_color="#00C800"
    )

# =========================================================
# INTERFACCIA
# =========================================================

videos = load_data()

main_frame = CTkFrame(
    root,
    fg_color=YT_BLACK
)
main_frame.pack(fill="both", expand=True, padx=10, pady=10)

input_frame = CTkFrame(
    main_frame,
    fg_color=YT_DARK
)
input_frame.pack(fill="x", padx=5, pady=5)

# URL
url_entry = CTkEntry(
    input_frame,
    placeholder_text="Incolla l'URL del video YouTube",
    height=36
)
url_entry.pack(fill="x", padx=8, pady=(8, 5))

# Recupero API
fetch_button = CTkButton(
    input_frame,
    text="Recupera informazioni",
    command=fetch_video,
    fg_color=YT_RED,
    hover_color=YT_RED_HOVER,
    text_color=YT_WHITE
)
fetch_button.pack(pady=5)
root.bind("<Return>", lambda event: fetch_video())

# Anteprima
preview_frame = CTkFrame(
    input_frame,
    fg_color=YT_PANEL
)
preview_frame.pack(fill="x", padx=8, pady=5)

title_preview = CTkLabel(
    preview_frame,
    text="",
    anchor="w",
    wraplength=700
)
title_preview.pack(fill="x", padx=8, pady=(8, 2))

channel_preview = CTkLabel(
    preview_frame,
    text="",
    anchor="w"
)
channel_preview.pack(fill="x", padx=8, pady=2)

duration_preview = CTkLabel(
    preview_frame,
    text="",
    anchor="w"
)
duration_preview.pack(fill="x", padx=8, pady=(2, 8))

status_label = CTkLabel(
    input_frame,
    text="",
    wraplength=740
)
status_label.pack(fill="x", padx=8, pady=3)

# Pulsanti aggiungi e modifica
action_buttons_frame = CTkFrame(
    input_frame,
    fg_color="transparent"
)
action_buttons_frame.pack(pady=(5, 10))

add_button = CTkButton(
    action_buttons_frame,
    text="Aggiungi Video",
    command=add_video,
    state="disabled",
    fg_color=YT_RED,
    hover_color=YT_RED_HOVER,
    text_color=YT_WHITE
)
add_button.pack(side="left", padx=5)

edit_pending_button = CTkButton(
    action_buttons_frame,
    text="Modifica",
    command=edit_pending_video,
    state="disabled",
    fg_color=YT_HOVER,
    hover_color="#505050",
    text_color=YT_LIGHTER
)
edit_pending_button.pack(side="left", padx=5)


# =========================================================
# SEZIONE CARTELLE
# =========================================================

folders_frame = CTkFrame(
    main_frame,
    fg_color=YT_DARK
)
folders_frame.pack(fill="x", padx=5, pady=(5, 0))

folder_menu = CTkOptionMenu(
    folders_frame,
    values=get_folder_options(),
    command=select_folder,
    fg_color=YT_DARK_RED,
    button_color=YT_DARK_RED,
    button_hover_color=YT_DARK_RED_HOVER,
    dropdown_fg_color=YT_PANEL,
    dropdown_hover_color=YT_DARK_RED,
    text_color=YT_WHITE,
    dropdown_text_color=YT_WHITE
)
folder_menu.pack(side="left", padx=5, pady=8)

folder_menu.set("Home")

create_folder_button = CTkButton(
    folders_frame,
    text="Crea cartella",
    command=create_folder,
    width=100,
    fg_color=YT_HOVER,
    hover_color="#505050",
    text_color=YT_LIGHTER
)
create_folder_button.pack(side="left", padx=5, pady=8)

rename_folder_button = CTkButton(
    folders_frame,
    text="Rinomina",
    command=rename_folder,
    width=80,
    fg_color=YT_HOVER,
        hover_color="#505050",
        text_color=YT_LIGHTER
)
rename_folder_button.pack(side="left", padx=5, pady=8)

delete_folder_button = CTkButton(
    folders_frame,
    text="Elimina cartella",
    command=delete_folder,
    width=100,
    fg_color=YT_HOVER,
    hover_color="#505050",
    text_color="#FF7777"
)
delete_folder_button.pack(side="left", padx=5, pady=8)


# =========================================================
# ARCHIVIO VIDEO
# =========================================================

videos_container = CTkScrollableFrame(
    main_frame,
    fg_color=YT_BLACK
)
videos_container.pack(fill="both", expand=True, padx=5, pady=5)

load_videos(videos_container, videos)

make_all_bold(root)

root.mainloop()
