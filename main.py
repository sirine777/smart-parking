import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import cv2
from PIL import Image, ImageTk
from database import ParkingDB
from vision import VisionSystem

BG = "#071426"
PANEL = "#102541"
PANEL2 = "#132d50"
CYAN = "#22d3ee"
BLUE = "#2585ff"
VIOLET = "#8b5cf6"
WHITE = "#edf6ff"
MUTED = "#91a8c5"
GREEN = "#22c55e"
RED = "#fb5575"

class SmartParkingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SMART PARKING | Intelligent Management System")
        self.root.geometry("1440x900")
        self.root.minsize(1120, 720)
        self.root.configure(bg=BG)

        self.db = ParkingDB()
        self.vision = VisionSystem()
        self.camera_running = False
        self.latest_frame = None
        self.detected_car = False
        self.current_plate = tk.StringVar()
        self.status_text = tk.StringVar(value="Système prêt — connectez une caméra")
        self.clock_text = tk.StringVar()

        self.setup_style()
        self.build_ui()
        self.refresh_all()
        self.update_clock()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#0b1c33", foreground=WHITE,
                        fieldbackground="#0b1c33", rowheight=32,
                        borderwidth=0, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#19365b", foreground=WHITE,
                        font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#164e83")],
                  foreground=[("selected", "white")])

    def label(self, parent, text, size=10, color=WHITE, weight="normal"):
        return tk.Label(parent, text=text, bg=parent.cget("bg"), fg=color,
                        font=("Segoe UI", size, weight))

    def panel(self, parent, bg=PANEL, **kwargs):
        return tk.Frame(parent, bg=bg, highlightthickness=1,
                        highlightbackground="#24466f", **kwargs)

    def make_button(self, parent, text, command, color=BLUE, width=14):
        return tk.Button(parent, text=text, command=command, bg=color, fg="white",
                         activebackground=color, activeforeground="white",
                         relief="flat", bd=0, cursor="hand2",
                         font=("Segoe UI", 10, "bold"), padx=12, pady=10, width=width)

    def build_ui(self):
        header = tk.Frame(self.root, bg="#091a31", height=78)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="◈", fg=CYAN, bg="#091a31",
                 font=("Segoe UI", 30, "bold")).pack(side="left", padx=(24, 12))
        title_box = tk.Frame(header, bg="#091a31")
        title_box.pack(side="left", pady=12)
        tk.Label(title_box, text="SMART PARKING", bg="#091a31", fg=WHITE,
                 font=("Segoe UI", 19, "bold")).pack(anchor="w")
        tk.Label(title_box, text="INTELLIGENT PARKING MANAGEMENT SYSTEM",
                 bg="#091a31", fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(header, textvariable=self.clock_text, bg="#091a31", fg=CYAN,
                 font=("Consolas", 12, "bold")).pack(side="right", padx=28)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True)
        sidebar = tk.Frame(body, bg="#091a31", width=205)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="P  ◉", bg="#091a31", fg=CYAN,
                 font=("Segoe UI", 34, "bold")).pack(pady=(26, 4))
        tk.Label(sidebar, text="PARKING CONTROL", bg="#091a31", fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(pady=(0, 28))
        for item in ["▦  Tableau de bord", "▣  Véhicules", "⇄  Pointage",
                     "◷  Historique", "▥  Statistiques", "⚙  Paramètres"]:
            tk.Button(sidebar, text=item, anchor="w", bg="#102541", fg=WHITE,
                      activebackground="#164e83", activeforeground="white",
                      relief="flat", bd=0, padx=18, pady=13,
                      font=("Segoe UI", 10), cursor="hand2").pack(fill="x", padx=12, pady=4)
        tk.Label(sidebar, text="VERSION 1.0  •  TUNISIE", bg="#091a31",
                 fg="#6684a8", font=("Segoe UI", 8)).pack(side="bottom", pady=18)

        content = tk.Frame(body, bg=BG)
        content.pack(side="left", fill="both", expand=True, padx=20, pady=16)

        stats = tk.Frame(content, bg=BG)
        stats.pack(fill="x", pady=(0, 14))
        self.stat_values = []
        stat_defs = [("VÉHICULES PRÉSENTS", "0", CYAN),
                     ("ENTRÉES AUJOURD'HUI", "0", GREEN),
                     ("SORTIES AUJOURD'HUI", "0", VIOLET),
                     ("DURÉE MOYENNE", "0 min", "#f5b942")]
        for name, value, accent in stat_defs:
            card = self.panel(stats)
            card.pack(side="left", fill="x", expand=True, padx=(0, 10))
            tk.Label(card, text=name, bg=PANEL, fg=MUTED,
                     font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=15, pady=(13, 3))
            val = tk.Label(card, text=value, bg=PANEL, fg=accent,
                           font=("Segoe UI", 21, "bold"))
            val.pack(anchor="w", padx=15, pady=(0, 13))
            self.stat_values.append(val)

        mainrow = tk.Frame(content, bg=BG)
        mainrow.pack(fill="both", expand=True)
        camera_panel = self.panel(mainrow)
        camera_panel.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(camera_panel, text="  ●  CAMÉRA EN DIRECT", bg=PANEL, fg=CYAN,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=14, pady=12)
        self.camera_view = tk.Label(camera_panel, text="CAMÉRA DÉCONNECTÉE\n\nCliquez sur « Démarrer caméra »",
                                    bg="#030b16", fg=MUTED,
                                    font=("Segoe UI", 14), justify="center")
        self.camera_view.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        cam_controls = tk.Frame(camera_panel, bg=PANEL)
        cam_controls.pack(fill="x", padx=12, pady=(0, 12))
        self.make_button(cam_controls, "▶ Démarrer caméra", self.start_camera, GREEN, 18).pack(side="left", padx=(0, 8))
        self.make_button(cam_controls, "■ Arrêter", self.stop_camera, RED, 12).pack(side="left")
        self.make_button(cam_controls, "◎ Capturer", self.capture_frame, VIOLET, 12).pack(side="right")

        right = tk.Frame(mainrow, bg=BG, width=360)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        ocr_panel = self.panel(right)
        ocr_panel.pack(fill="x", pady=(0, 12))
        tk.Label(ocr_panel, text="RECONNAISSANCE DE PLAQUE", bg=PANEL, fg=CYAN,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=15, pady=(15, 10))
        tk.Label(ocr_panel, text="Numéro d'immatriculation", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=15)
        entry = tk.Entry(ocr_panel, textvariable=self.current_plate, bg="#061326",
                         fg=WHITE, insertbackground=WHITE, relief="flat",
                         font=("Segoe UI", 17, "bold"), justify="center")
        entry.pack(fill="x", padx=15, pady=9, ipady=10)
        tk.Label(ocr_panel, text="Exemple : 123 تونس 4567", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=15, pady=(0, 10))
        self.make_button(ocr_panel, "✧ Lire la plaque (OCR)", self.run_ocr, VIOLET, 24).pack(fill="x", padx=15, pady=(0, 8))
        actions = tk.Frame(ocr_panel, bg=PANEL)
        actions.pack(fill="x", padx=15, pady=(0, 15))
        self.make_button(actions, "↘ ENTRÉE", self.register_entry, GREEN, 12).pack(side="left", expand=True, fill="x", padx=(0, 5))
        self.make_button(actions, "↗ SORTIE", self.register_exit, BLUE, 12).pack(side="left", expand=True, fill="x", padx=(5, 0))

        status_panel = self.panel(right)
        status_panel.pack(fill="both", expand=True)
        tk.Label(status_panel, text="ÉTAT DU SYSTÈME", bg=PANEL, fg=CYAN,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=15, pady=(15, 8))
        tk.Label(status_panel, textvariable=self.status_text, bg=PANEL, fg=WHITE,
                 wraplength=300, justify="left", font=("Segoe UI", 9)).pack(anchor="w", padx=15, pady=8)
        tk.Label(status_panel, text="CAPACITÉ PARKING", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=15, pady=(18, 4))
        self.capacity_label = tk.Label(status_panel, text="0 / 50 places occupées",
                                       bg=PANEL, fg=WHITE, font=("Segoe UI", 13, "bold"))
        self.capacity_label.pack(anchor="w", padx=15, pady=(0, 15))

        history = self.panel(content)
        history.pack(fill="both", expand=False, pady=(15, 0))
        top = tk.Frame(history, bg=PANEL)
        top.pack(fill="x", padx=14, pady=12)
        tk.Label(top, text="HISTORIQUE DES POINTAGES", bg=PANEL, fg=CYAN,
                 font=("Segoe UI", 11, "bold")).pack(side="left")
        self.make_button(top, "↻ Actualiser", self.refresh_all, PANEL2, 12).pack(side="right")
        columns = ("id", "plate", "entry", "exit", "duration", "status")
        self.table = ttk.Treeview(history, columns=columns, show="headings", height=7)
        headings = [("id", "N°", 45), ("plate", "PLAQUE", 150),
                    ("entry", "DATE D'ENTRÉE", 175), ("exit", "DATE DE SORTIE", 175),
                    ("duration", "DURÉE", 90), ("status", "STATUT", 100)]
        for col, label, width in headings:
            self.table.heading(col, text=label)
            self.table.column(col, width=width, anchor="center")
        self.table.pack(fill="x", padx=12, pady=(0, 12))

    def update_clock(self):
        self.clock_text.set(datetime.now().strftime("%d/%m/%Y   %H:%M:%S"))
        self.root.after(1000, self.update_clock)

    def start_camera(self):
        if self.camera_running:
            return
        if not self.vision.open_camera(0):
            messagebox.showerror("Caméra", "Impossible d'ouvrir la caméra. Vérifiez qu'elle est connectée.")
            return
        self.camera_running = True
        self.status_text.set("Caméra connectée. Initialisation du détecteur YOLO...")
        self.root.after(100, self.load_ai_and_update)

    def load_ai_and_update(self):
        # Model loading may download weights the first time.
        self.status_text.set("Chargement du modèle de détection YOLO (premier lancement peut être long)...")
        self.vision.load_detector()
        self.status_text.set(self.vision.ai_message)
        self.update_camera()

    def update_camera(self):
        if not self.camera_running:
            return
        frame = self.vision.read_frame()
        if frame is not None:
            self.latest_frame = frame.copy()
            annotated, found = self.vision.detect_cars(frame)
            self.detected_car = found
            rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(rgb)
            image.thumbnail((820, 440))
            photo = ImageTk.PhotoImage(image)
            self.camera_view.configure(image=photo, text="")
            self.camera_view.image = photo
        self.root.after(30, self.update_camera)

    def stop_camera(self):
        self.camera_running = False
        self.vision.close_camera()
        self.camera_view.configure(image="", text="CAMÉRA DÉCONNECTÉE\n\nCliquez sur « Démarrer caméra »")
        self.camera_view.image = None
        self.status_text.set("Caméra arrêtée.")

    def capture_frame(self):
        if self.latest_frame is None:
            messagebox.showwarning("Capture", "Démarrez la caméra avant de capturer une image.")
            return
        cv2.imwrite("capture_parking.jpg", self.latest_frame)
        self.status_text.set("Image enregistrée : capture_parking.jpg")

    def run_ocr(self):
        if self.latest_frame is None:
            messagebox.showwarning("OCR", "Démarrez la caméra ou saisissez la plaque manuellement.")
            return
        self.status_text.set("Lecture OCR en cours...")
        self.root.update_idletasks()
        plate = self.vision.read_plate(self.latest_frame)
        if plate:
            self.current_plate.set(plate)
            self.status_text.set(f"Texte détecté : {plate}. Vérifiez la plaque avant validation.")
        else:
            self.status_text.set("Aucune plaque lisible. Saisissez le numéro manuellement.")
            messagebox.showinfo("OCR", "Aucun texte fiable détecté. Vous pouvez saisir la plaque manuellement.")

    def get_plate(self):
        plate = " ".join(self.current_plate.get().strip().split())
        if len(plate) < 3:
            messagebox.showwarning("Plaque", "Saisissez ou détectez un numéro de plaque valide.")
            return None
        return plate

    def register_entry(self):
        plate = self.get_plate()
        if not plate:
            return
        ok, msg = self.db.register_entry(plate)
        self.status_text.set(msg)
        if not ok:
            messagebox.showwarning("Pointage entrée", msg)
        self.refresh_all()

    def register_exit(self):
        plate = self.get_plate()
        if not plate:
            return
        ok, msg = self.db.register_exit(plate)
        self.status_text.set(msg)
        if not ok:
            messagebox.showwarning("Pointage sortie", msg)
        else:
            messagebox.showinfo("Pointage sortie", msg)
        self.refresh_all()

    def refresh_all(self):
        occupied, entries, exits, avg = self.db.stats()
        self.stat_values[0].configure(text=str(occupied))
        self.stat_values[1].configure(text=str(entries))
        self.stat_values[2].configure(text=str(exits))
        self.stat_values[3].configure(text=f"{avg} min")
        self.capacity_label.configure(text=f"{occupied} / 50 places occupées")
        for item in self.table.get_children():
            self.table.delete(item)
        for row in self.db.all_records():
            duration = f"{row[4]} min" if row[4] is not None else "En cours"
            entry = row[2] or "-"
            exit_time = row[3] or "-"
            self.table.insert("", "end", values=(row[0], row[1], entry, exit_time, duration, row[5]))

    def on_close(self):
        self.stop_camera()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = SmartParkingApp(root)
    root.mainloop()
