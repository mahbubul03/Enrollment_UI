import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

# ── LOCAL STORAGE CONFIG ────────────────────────────────────────────────────
DESKTOP_PATH = os.path.join(os.path.expanduser("~"), "Desktop")
BASE_FOLDER  = os.path.join(DESKTOP_PATH, "Security Database")

FOLDERS = {
    "Finger": os.path.join(BASE_FOLDER, "Finger"),
    "Face":   os.path.join(BASE_FOLDER, "Face"),
    "Info":   os.path.join(BASE_FOLDER, "Info"),
}

# ── COLORS & FONTS ─────────────────────────────────────────────────────────────
BG        = "#0d0f14"
PANEL     = "#13161e"
ACCENT    = "#00e5ff"
ACCENT2   = "#ff3c6e"
TEXT      = "#e8eaf0"
MUTED     = "#5a6070"
SUCCESS   = "#00e676"
BORDER    = "#1e2330"

FONT_HEAD  = ("Courier New", 22, "bold")
FONT_LABEL = ("Courier New", 10, "bold")
FONT_ENTRY = ("Courier New", 11)
FONT_SMALL = ("Courier New", 9)
FONT_BTN   = ("Courier New", 11, "bold")


# ══════════════════════════════════════════════════════════════════════════════
class ImageSelector(tk.Frame):

    def __init__(self, parent, label, accent_color, **kw):
        super().__init__(parent, bg=PANEL, **kw)
        self.label       = label
        self.accent      = accent_color
        self.image_paths = []
        self.thumb_refs  = []
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=PANEL)
        hdr.pack(fill="x", pady=(0, 6))

        tk.Label(hdr, text=f"[ {self.label} ]", font=FONT_LABEL,
                 fg=self.accent, bg=PANEL).pack(side="left")

        tk.Button(hdr, text="+ ADD", font=("Courier New", 9, "bold"),
                  fg=BG, bg=self.accent, relief="flat",
                  cursor="hand2", command=self._add_images,
                  padx=8, pady=2).pack(side="right")

        self.canvas = tk.Canvas(self, bg=PANEL,
                                highlightthickness=0, height=120)
        self.canvas.pack(fill="x")

        self.inner = tk.Frame(self.canvas, bg=PANEL)
        self.canvas.create_window((0, 0), window=self.inner, anchor="nw")

        self.inner.bind("<Configure>",
                        lambda e: self.canvas.configure(
                            scrollregion=self.canvas.bbox("all")))

        self.count_var = tk.StringVar(value="0 image(s) selected")
        tk.Label(self, textvariable=self.count_var,
                 font=FONT_SMALL, fg=MUTED,
                 bg=PANEL).pack(anchor="w", pady=(4, 0))

    def _add_images(self):
        paths = filedialog.askopenfilenames(
            title=f"Select {self.label} Images",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff *.tif")]
        )
        for p in paths:
            if p not in self.image_paths:
                self.image_paths.append(p)
        self._refresh_thumbs()

    def _refresh_thumbs(self):
        for w in self.inner.winfo_children():
            w.destroy()
        self.thumb_refs.clear()

        for i, path in enumerate(self.image_paths):
            cell = tk.Frame(self.inner, bg=PANEL, padx=4, pady=4)
            cell.grid(row=0, column=i, padx=4)

            try:
                img = Image.open(path).resize((80, 80), Image.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.thumb_refs.append(photo)
                tk.Label(cell, image=photo, bg=BORDER).pack()
            except Exception:
                tk.Label(cell, text="?", width=8, height=4,
                         bg=BORDER, fg=MUTED).pack()

            name = os.path.basename(path)
            name = name[:10] + "…" if len(name) > 11 else name
            tk.Label(cell, text=name,
                     font=FONT_SMALL,
                     fg=MUTED, bg=PANEL).pack()

            tk.Button(cell, text="✕",
                      fg=ACCENT2, bg=PANEL,
                      relief="flat", cursor="hand2",
                      command=lambda x=i: self._remove(x)).pack()

        self.count_var.set(f"{len(self.image_paths)} image(s) selected")

    def _remove(self, idx):
        if 0 <= idx < len(self.image_paths):
            self.image_paths.pop(idx)
        self._refresh_thumbs()

    def get_paths(self):
        return self.image_paths


# ══════════════════════════════════════════════════════════════════════════════
class EnrollmentApp(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Security Database — Enrollment System")
        self.configure(bg=BG)
        self.resizable(False, False)
        self._build_ui()
        self.update_idletasks()
        self._center()

    def _center(self):
        w, h = self.winfo_width(), self.winfo_height()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"+{(sw-w)//2}+{(sh-h)//2}")

    def _build_ui(self):
        bar = tk.Frame(self, bg=PANEL, height=56)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        tk.Label(bar, text="◈  SECURITY DATABASE",
                 font=FONT_HEAD,
                 fg=ACCENT, bg=PANEL).pack(side="left", padx=20, pady=10)

        tk.Frame(self, bg=ACCENT, height=2).pack(fill="x")

        body = tk.Frame(self, bg=BG, padx=24, pady=20)
        body.pack(fill="both", expand=True)

        left = tk.Frame(body, bg=PANEL, padx=20, pady=20, width=300)
        left.pack(side="left", fill="y", padx=(0, 16))
        left.pack_propagate(False)

        tk.Label(left, text="[ PERSONAL INFO ]",
                 font=FONT_LABEL,
                 fg=ACCENT, bg=PANEL).pack(anchor="w", pady=(0, 14))

        self.id_var   = tk.StringVar()
        self.name_var = tk.StringVar()
        self.age_var  = tk.StringVar()

        for label, var in [
            ("SUBJECT ID",  self.id_var),
            ("FULL NAME",   self.name_var),
            ("AGE",         self.age_var),
        ]:
            self._field(left, label, var)

        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        self.fp_sel = ImageSelector(right,
                                    "FINGERPRINT IMAGES", ACCENT)
        self.fp_sel.pack(fill="x", pady=(0, 14), ipadx=14, ipady=10)

        self.face_sel = ImageSelector(right,
                                      "FACE IMAGES", ACCENT2)
        self.face_sel.pack(fill="x", ipadx=14, ipady=10)

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

        bot = tk.Frame(self, bg=PANEL, padx=24, pady=14)
        bot.pack(fill="x")

        self.status_var = tk.StringVar(value="Ready.")
        tk.Label(bot, textvariable=self.status_var,
                 font=FONT_SMALL,
                 fg=MUTED, bg=PANEL).pack(side="left")

        tk.Button(bot, text="💾  SAVE RECORD",
                  font=FONT_BTN,
                  fg=BG, bg=SUCCESS,
                  relief="flat", cursor="hand2",
                  padx=20, pady=8,
                  command=self._save).pack(side="right")

        tk.Button(bot, text="CLEAR",
                  font=FONT_BTN,
                  fg=MUTED, bg=PANEL,
                  relief="flat", cursor="hand2",
                  padx=14, pady=8,
                  command=self._clear).pack(side="right", padx=(0, 10))

    def _field(self, parent, label_text, var):
        tk.Label(parent, text=label_text,
                 font=FONT_LABEL,
                 fg=MUTED, bg=PANEL).pack(anchor="w", pady=(10, 2))
        tk.Entry(parent, textvariable=var,
                 font=FONT_ENTRY,
                 fg=TEXT, bg=BORDER,
                 insertbackground=ACCENT,
                 relief="flat", bd=0).pack(fill="x", ipady=6, ipadx=8)
        tk.Frame(parent, bg=ACCENT, height=1).pack(fill="x")

    def _save(self):
        sid  = self.id_var.get().strip()
        name = self.name_var.get().strip()
        age  = self.age_var.get().strip()
        fps  = self.fp_sel.get_paths()
        faces = self.face_sel.get_paths()

        if not sid or not name or not age:
            messagebox.showwarning("Missing Info",
                                   "Please fill in ID, Name, and Age.")
            return
        if not age.isdigit():
            messagebox.showwarning("Invalid Age",
                                   "Age must be a number.")
            return

        try:
            for folder in FOLDERS.values():
                os.makedirs(folder, exist_ok=True)

            for i, path in enumerate(fps, 1):
                ext = os.path.splitext(path)[1]
                dest = os.path.join(FOLDERS["Finger"],
                                    f"FD_{sid}_{i}{ext}")
                shutil.copy2(path, dest)

            for i, path in enumerate(faces, 1):
                ext = os.path.splitext(path)[1]
                dest = os.path.join(FOLDERS["Face"],
                                    f"FC_{sid}_{i}{ext}")
                shutil.copy2(path, dest)

            info_path = os.path.join(FOLDERS["Info"],
                                     f"IN_{sid}_1.txt")
            with open(info_path, "w",
                      encoding="utf-8") as f:
                f.write(f"ID   : {sid}\n")
                f.write(f"Name : {name}\n")
                f.write(f"Age  : {age}\n")
                f.write(f"Fingerprint Images : {len(fps)}\n")
                f.write(f"Face Images        : {len(faces)}\n")

            messagebox.showinfo("Saved ✓",
                                f"Record for {name} ({sid}) saved successfully!")
            self._clear()
            self.status_var.set(f"Saved: {sid} — {name}")

        except Exception as e:
            messagebox.showerror("Save Error", str(e))
            self.status_var.set(f"Error: {e}")

    def _clear(self):
        self.id_var.set("")
        self.name_var.set("")
        self.age_var.set("")
        self.fp_sel.image_paths.clear()
        self.fp_sel._refresh_thumbs()
        self.face_sel.image_paths.clear()
        self.face_sel._refresh_thumbs()
        self.status_var.set("Form cleared.")


# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = EnrollmentApp()
    app.mainloop()