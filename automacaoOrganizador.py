import os
import shutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import time
import math

DOWNLOADS_FOLDER = None
observer = None
animating = False
angle = 0          

CATEGORIES = {
    "Imagens": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".svg"],
    "Documentos": [".pdf", ".doc", ".docx", ".txt", ".xls", ".xlsx", ".ppt", ".pptx"],
    "Vídeos": [".mp4", ".mkv", ".flv", ".avi", ".mov", ".wmv"],
    "Áudios": [".mp3", ".wav", ".aac", ".flac"],
    "Compactados": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Programas": [".exe", ".msi", ".bat", ".sh"]}

def escolher_pasta():
    global DOWNLOADS_FOLDER
    pasta = filedialog.askdirectory(title="Selecione a pasta para organizar")
    if pasta:  # só altera se o usuário escolher algo
        DOWNLOADS_FOLDER = pasta
        lbl_pasta.config(text=f"Pasta selecionada:\n{DOWNLOADS_FOLDER}")
    else:
        messagebox.showwarning("Aviso", "Nenhuma pasta foi selecionada!")

# Cria pasta se não Existir 
def ensure_folder(path):
    if not os.path.exists(path):
        os.makedirs(path)
        
# Espera até que o arquivo esteja totalmente baixado
def wait_for_complete(file_path):
    prev_size = -1
    while True:
        if not os.path.exists(file_path):
            return False
        size = os.path.getsize(file_path)
        if size == prev_size:
            break
        prev_size = size
        time.sleep(0.5)
    return True
        
# Move arquivo para a categoria correspondente
def move_file(file_path):
    
    # Ignora arquivos temporários
    if file_path.endswith((".tmp", ".crdownload")):
        log(f"[IGNORADO] Arquivo temporário: {file_path}")
        return

    # Espera o download terminar
    if not wait_for_complete(file_path):
        log(f"[ERRO] Arquivo não encontrado ou deletado: {file_path}")
        return

    try:
    
        file_ext = os.path.splitext(file_path)[1].lower()
        
        nome = os.path.basename(file_path)
        
        for category, extensions in CATEGORIES.items():
            if file_ext in extensions:
                dest_folder = os.path.join(DOWNLOADS_FOLDER, category)
                ensure_folder(dest_folder)
                shutil.move(file_path, os.path.join(dest_folder, os.path.basename(file_path)))
                log(f"[MOVIDO] {nome} -> {dest_folder}")
                return
        # Caso não caia em nenhuma categoria
        dest_folder = os.path.join(DOWNLOADS_FOLDER, "Outros")
        ensure_folder(dest_folder)
        shutil.move(file_path, os.path.join(dest_folder, os.path.basename(file_path)))
        print(f"[MOVIDO] {nome} --> {dest_folder}")
    except FileNotFoundError:
        log(f"[ERRO] Arquivo não encontrado ao mover: {file_path}")
        
def organize_existing_files():
    for filename in os.listdir(DOWNLOADS_FOLDER):
        file_path = os.path.join(DOWNLOADS_FOLDER, filename)
        if os.path.isfile(file_path):
            move_file(file_path)
    else :
            log("[ORGANIZADO] Arquivos existentes organizados.")
            
def monitoramento():
    global observer, animating
    if observer is None:
        # Inicia o monitoramento
        event_handler = DownloadHandler()
        observer = Observer()
        observer.schedule(event_handler, DOWNLOADS_FOLDER, recursive=False)
        observer.start()
        btn_monitorar.config(text="Parar Monitoramento")
        log("Monitorando a pasta de Downloads...")
        animating = True
        animate_balls()
    else:
        # Para o monitoramento
        observer.stop()
        observer.join()
        observer = None
        btn_monitorar.config(text="Iniciar Monitoramento")
        log("Monitoramento parado.")
        canvas_anim.delete("all")
        animating = False
        
def log(message):
    text_log.insert(tk.END, message + "\n")
    text_log.see(tk.END)  
                
class DownloadHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            time.sleep(10) 
            move_file(event.src_path)
                
# Hover nos botões
def on_enter(e, btn, hover_color):
    btn['bg'] = cor5  

def on_leave(e, btn, default_color):
    btn['bg'] = cor4
    
# --- Função da animação ---
def animate_balls():
    global angle
    canvas_anim.delete("all")

    cx, cy = 90, 90  # centro do círculo
    r = 60           # raio da órbita
    ball_r = 12      # raio das bolinhas

    for i in range(3):
        theta = math.radians(angle + i * 120)  # separadas em 120°
        x = cx + r * math.cos(theta)
        y = cy + r * math.sin(theta)
        canvas_anim.create_oval(x-ball_r, y-ball_r, x+ball_r, y+ball_r, fill=cor5)

    angle = (angle + 5) % 360  # gira continuamente

    if animating:
        root.after(45, animate_balls)  # chama de novo a cada 50ms
          
# Cores
cor1 = "#2b2c30"
cor2 = "#35313b"
cor3 = "#453745"
cor4 = "#613c4c"
cor5 = "#ff1457"
   
root = tk.Tk()
root.title("Organizador de Arquivos")
root.geometry("750x350")

frame_main = tk.Frame(root)
frame_main.pack(fill=tk.BOTH, expand=True)

frame_log = tk.Text(frame_main)

scrollbar = tk.Scrollbar(frame_log, command=frame_log.yview)
frame_log.configure(yscrollcommand=scrollbar.set, font=("Arial", 12))
text_log = frame_log

# Frame dos botões à esquerda
frame_buttons = tk.Frame(frame_main, width=200)
frame_buttons.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
frame_log.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

btn_style = {"width": 22, "bg": cor4, "fg": "#ffffff", "activebackground": cor3, "activeforeground": "#FFFFFF", "borderwidth": 0, "pady": 5, "padx": 13}
frame_main.configure(bg=cor2)
frame_buttons.configure(bg=cor2)

lbl_pasta = tk.Label(frame_buttons, text="Nenhuma pasta selecionada", wraplength=200, justify="left")
lbl_pasta.pack(pady=10)

btn_escolher = tk.Button(frame_buttons, text="Escolher Pasta", command=escolher_pasta)
btn_escolher.pack(pady=5)

btn_orgExistentes = tk.Button(frame_buttons, text="Organizar arquivos já existentes", command=organize_existing_files, font=("Arial", 12), **btn_style)
btn_monitorar = tk.Button(frame_buttons, text="Iniciar monitoramento", command=monitoramento, font=("Arial", 12), **btn_style)

btn_orgExistentes.pack(pady=10)
btn_monitorar.pack(pady=10)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
frame_log.pack(side=tk.LEFT, expand=True)

# Animação
canvas_anim = tk.Canvas(frame_buttons, width=180, height=180, bg=cor2, highlightthickness=0, bd=0)
canvas_anim.pack(pady=20)

# Hover nos botões
buttons = [btn_orgExistentes, btn_monitorar]
for btn in buttons:
    btn.bind("<Enter>", lambda e, b=btn: on_enter(e, b, cor5))
    btn.bind("<Leave>", lambda e, b=btn: on_leave(e, b, cor4))

root.mainloop()
