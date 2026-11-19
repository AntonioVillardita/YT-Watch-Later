from customtkinter import *
from PIL import Image, ImageTk
from urllib.request import urlopen
from io import BytesIO
import webbrowser
import json
import os

root = CTk()
root.title("Watch Later")
root.geometry("800x600")

def load_data():
    if os.path.exists('watch_later.json'):
        with open('watch_later.json', 'r') as f:
            return json.load(f)
    return []

def save_data(videos):
    with open('watch_later.json', 'w') as f:
        json.dump(videos, f, indent=4)

def load_thumbnail(url):
    try:
        response = urlopen(url)
        img_data = response.read()
        img = Image.open(BytesIO(img_data))
        return CTkImage(light_image=img, dark_image=img, size=(120, 68))
    except Exception as e:
        print(f"Errore caricamento miniatura: {e}")
        return None

def open_video(url):
    webbrowser.open(url)

def update_video(video_id, entries, videos, videos_container, edit_window):
    updated_video = {
        'title': entries['title'].get(),
        'channel': entries['channel'].get(),
        'duration': entries['duration'].get(),
        'thumbnail_url': entries['thumbnail_url'].get(),
        'video_url': entries['video_url'].get()
    }
    
    if all(updated_video.values()):
        videos[video_id] = updated_video  # Aggiorna il video nella lista
        save_data(videos)  # Salva nel file JSON
        load_videos(videos_container, videos)  # Ricarica la visualizzazione
        edit_window.destroy()  # Chiude la finestra di modifica

def edit_video(video_id, videos, videos_container):
    # Crea la finestra
    edit_window = CTkToplevel()
    edit_window.title("Modifica Video")
    edit_window.geometry("600x400")
    edit_window.grab_set()  # Rende la finestra modale
    
    # Input frame
    input_frame = CTkFrame(edit_window)
    input_frame.pack(fill="x", padx=10, pady=10)
    
    # Input fields
    entries = {}
    fields = {
        'title': 'Titolo Video',
        'channel': 'Nome Canale',
        'duration': 'Durata',
        'thumbnail_url': 'URL Immagine Anteprima',
        'video_url': 'URL Video'
    }
    
    # Crea e prepopola i campi
    for key, placeholder in fields.items():
        entries[key] = CTkEntry(input_frame, placeholder_text=placeholder)
        entries[key].pack(fill="x", padx=5, pady=2)
        entries[key].insert(0, videos[video_id][key])
    
    # Buttons frame
    buttons_frame = CTkFrame(input_frame)
    buttons_frame.pack(fill="x", padx=5, pady=5)
    
    # Update button
    update_button = CTkButton(
        buttons_frame,
        text="Aggiorna",
        command=lambda: update_video(video_id, entries, videos, videos_container, edit_window)
    )
    update_button.pack(pady=5)
    
    # Cancel button
    cancel_button = CTkButton(
        buttons_frame,
        text="Annulla",
        command=edit_window.destroy
    )
    cancel_button.pack(pady=5)

def delete_video(video_id, videos, videos_container):
    videos.pop(video_id)
    save_data(videos)
    load_videos(videos_container, videos)

def load_videos(videos_container, videos):
    # Clear existing videos
    for widget in videos_container.winfo_children():
        widget.destroy()
    
    for idx, video in enumerate(videos):
        # Create video frame
        video_frame = CTkFrame(videos_container)
        video_frame.pack(fill="x", padx=5, pady=5)
        
        # Load and display thumbnail
        thumbnail = load_thumbnail(video['thumbnail_url'])
        if thumbnail:
            thumbnail_button = CTkButton(
                video_frame,
                image=thumbnail,
                text="",
                command=lambda url=video['video_url']: open_video(url),
                width=120,
                height=68,
                corner_radius=0,        # Rimuove gli angoli arrotondati del pulsante
                fg_color="transparent",  # Elimina lo sfondo vuoto del pulsante
                border_width=0
            )
            thumbnail_button.image = thumbnail
            thumbnail_button.pack(side="left", padx=5, pady=5)
        
        # Video info
        info_frame = CTkFrame(video_frame)
        info_frame.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        
        title_button = CTkButton(
            info_frame,
            text=video['title'],
            command=lambda url=video['video_url']: open_video(url),
            anchor="w"
        )
        title_button.pack(fill="x")
        
        CTkLabel(info_frame, text=video['channel'], anchor="w").pack(fill="x")
        CTkLabel(info_frame, text=video['duration'], anchor="w").pack(fill="x")
        
        # Buttons frame
        buttons_frame = CTkFrame(video_frame)
        buttons_frame.pack(side="right", padx=5)
        
        # Edit button
        edit_btn = CTkButton(
        buttons_frame,
        text="Modifica",
        command=lambda vid=idx: edit_video(vid, videos, videos_container),
        width=80
        )
        edit_btn.pack(side="top", pady=2)
        
        # Delete button
        delete_btn = CTkButton(
            buttons_frame,
            text="Elimina",
            command=lambda vid=idx: delete_video(vid, videos, videos_container),
            width=80
        )
        delete_btn.pack(side="bottom", pady=2)

def add_video(entries, videos, videos_container):
    new_video = {
        'title': entries['title'].get(),
        'channel': entries['channel'].get(),
        'duration': entries['duration'].get(),
        'thumbnail_url': entries['thumbnail_url'].get(),
        'video_url': entries['video_url'].get()
    }
    
    if all(new_video.values()):
        videos.append(new_video)
        save_data(videos)
        
        for entry in entries.values():
            entry.delete(0, 'end')
        
        load_videos(videos_container, videos)

videos = load_data()

main_frame = CTkFrame(root)
main_frame.pack(fill="both", expand=True, padx=10, pady=10)

input_frame = CTkFrame(main_frame)
input_frame.pack(fill="x", padx=5, pady=5)

entries = {}
fields = {
    'title': 'Titolo Video',
    'channel': 'Nome Canale',
    'duration': 'Durata (es. 10:30)',
    'thumbnail_url': 'URL Immagine Anteprima',
    'video_url': 'URL Video'
}

for key, placeholder in fields.items():
    entries[key] = CTkEntry(input_frame, placeholder_text=placeholder)
    entries[key].pack(fill="x", padx=5, pady=2)

videos_container = CTkScrollableFrame(main_frame)
videos_container.pack(fill="both", expand=True, padx=5, pady=5)

add_button = CTkButton(
    input_frame,
    text="Aggiungi Video",
    command=lambda: add_video(entries, videos, videos_container)
)
add_button.pack(pady=5)

load_videos(videos_container, videos)

root.mainloop()
