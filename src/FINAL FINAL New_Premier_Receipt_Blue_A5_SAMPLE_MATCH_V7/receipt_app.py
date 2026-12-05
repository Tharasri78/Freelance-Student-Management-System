import os, sys, json, sqlite3, tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageTk, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A5, landscape
from reportlab.lib.utils import ImageReader

APP_TITLE = "New Premier Training Centre - Receipt"

def get_template_path() -> Path:
    """Returns absolute path to Receipt Final-Blue.png artwork template."""
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        base = Path(sys._MEIPASS)
        p1 = base / "Receipt Final-Blue.png"
        if p1.exists(): return p1
        p2 = base / "src" / "receipt_app" / "Receipt Final-Blue.png"
        if p2.exists(): return p2
    base = Path(__file__).resolve().parent
    return base / "Receipt Final-Blue.png"

def get_shared_db_path() -> Path:
    """Returns path to the shared Student Management SQLite database file."""
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        base = Path(local_app_data) / "NewPremierCNC" / "StudentData" / "database.sqlite"
        if base.exists():
            return base
    base_home = Path.home() / "NewPremierCNC" / "StudentData" / "database.sqlite"
    if base_home.exists():
        return base_home
    return Path.home() / "NewPremierReceipt" / "receipts.db"

TEMPLATE = get_template_path()
DATA_DIR = Path.home() / "NewPremierReceipt"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_FILE = get_shared_db_path()

BLUE = (7, 78, 145)
WHITE = (255, 255, 255)

def words(n):
    try:
        n = int(round(float(n)))
    except Exception:
        return "Rupees Zero Only"
    o = ["","One","Two","Three","Four","Five","Six","Seven","Eight","Nine","Ten","Eleven","Twelve","Thirteen","Fourteen","Fifteen","Sixteen","Seventeen","Eighteen","Nineteen"]
    t = ["","","Twenty","Thirty","Forty","Fifty","Sixty","Seventy","Eighty","Ninety"]
    def u(x):
        p = []
        if x >= 100:
            p += [o[x//100], "Hundred"]; x %= 100
            if x: p += ["and"]
        if x >= 20:
            p += [t[x//10]]; x %= 10
            if x: p += [o[x]]
        elif x: p += [o[x]]
        return " ".join(p)
    if n <= 0: return "Rupees Zero Only"
    p = []
    a, n = divmod(n, 10000000)
    if a: p += [u(a), "Crore"]
    a, n = divmod(n, 100000)
    if a: p += [u(a), "Lakh"]
    a, n = divmod(n, 1000)
    if a: p += [u(a), "Thousand"]
    if n: p += [u(n)]
    return "Rupees " + " ".join(p) + " Only"

def fnt(size, bold=True):
    if sys.platform.startswith("win"):
        d = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        for name in (["arialbd.ttf", "calibrib.ttf"] if bold else ["arial.ttf", "calibri.ttf"]):
            p = d / name
            if p.exists(): return ImageFont.truetype(str(p), size)
    p = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    return ImageFont.truetype(str(p), size) if p.exists() else ImageFont.load_default()

def fit(draw, text, maxw, size, minsize=20):
    while size > minsize:
        ff = fnt(size, True)
        if draw.textbbox((0, 0), text, font=ff)[2] <= maxw: return ff
        size -= 1
    return fnt(minsize, True)

def compose_receipt_image(data: dict) -> Image.Image:
    """Composes receipt image using NEW application's visual design & coordinates."""
    template_path = get_template_path()
    img = Image.open(template_path).convert("RGB")
    d = ImageDraw.Draw(img)

    receipt_no = str(data.get("receipt_no", "")).strip()
    date = str(data.get("date", data.get("payment_date", ""))).strip()
    
    student_name = " ".join(str(data.get("student", data.get("student_name", data.get("name", "")))).strip().upper().split())
    raw_addr = str(data.get("student_address", data.get("address", ""))).strip().upper()
    student_addr = " ".join(raw_addr.split())

    if student_addr and not student_name.endswith(student_addr):
        student = f"{student_name}, {student_addr}"
    else:
        student = student_name

    raw_amt = str(data.get("amount", "0")).replace(",", "").replace("₹", "").strip()
    try:
        amt_val = float(raw_amt) if raw_amt else 0.0
    except Exception:
        amt_val = 0.0

    sw = str(data.get("amount_words", "")).strip()
    if not sw or sw == "Rupees Zero Only":
        sw = words(amt_val)

    tw = str(data.get("towards", data.get("remarks", data.get("purpose", "ADMISSION FEE – CNC TRAINING COURSE")))).strip().upper()
    if not tw:
        tw = "ADMISSION FEE – CNC TRAINING COURSE"

    pm = str(data.get("payment_mode", "CASH")).strip().upper()

    # 1. Receipt No.
    if receipt_no:
        ff = fit(d, receipt_no, 235, 27, 22)
        d.text((283, 350), receipt_no, font=ff, fill=BLUE)

    # 2. Date
    if date:
        ff = fit(d, date, 170, 27, 22)
        d.text((1208, 350), date, font=ff, fill=BLUE)

    # 3. Received with thanks from
    if student:
        name_font = fnt(30)
        first_max = 390
        second_max = 800
        line1 = ""
        rest = []
        for word in student.split():
            candidate = (line1 + " " + word).strip()
            if not line1 or d.textbbox((0, 0), candidate, font=name_font)[2] <= first_max:
                line1 = candidate
            else:
                rest.append(word)
        line2 = " ".join(rest)

        d.text((529, 448), line1, font=name_font, fill=BLUE)
        if line2:
            f2 = name_font
            if d.textbbox((0, 0), line2, font=f2)[2] > second_max:
                f2 = fit(d, line2, second_max, 30, 24)
            d.text((103, 507), line2, font=f2, fill=BLUE)

    # 4. Amount received
    at = f"{amt_val:,.0f}/-"
    ff = fit(d, at, 300, 37, 26)
    bb = d.textbbox((0, 0), at, font=ff)
    d.text((1350 - (bb[2] - bb[0]), 525), at, font=ff, fill=BLUE)

    # 5. Sum of Rupees
    if sw.lower().startswith("rupees "):
        sw = sw[7:]
    ff = fit(d, sw, 850, 30, 21)
    d.text((500, 605), sw, font=ff, fill=BLUE)

    # 6. Towards
    ff = fit(d, tw, 1080, 30, 21)
    d.text((268, 699), tw, font=ff, fill=BLUE)

    # 7. Payment Mode
    ff = fit(d, pm, 260, 30, 21)
    d.text((393, 828), pm, font=ff, fill=BLUE)

    return img

def generate_receipt_pdf_file(data: dict, output_path: str) -> str:
    img = compose_receipt_image(data)
    pw, ph = landscape(A5)
    pdf = canvas.Canvas(output_path, pagesize=(pw, ph))
    pdf.drawImage(ImageReader(img), 0, 0, width=pw, height=ph, preserveAspectRatio=False, mask="auto")
    pdf.showPage()
    pdf.save()
    return output_path

class AutocompleteEntry(tk.Entry):
    def __init__(self, parent, textvariable, search_fn, on_select_fn, width=33, **kwargs):
        super().__init__(parent, textvariable=textvariable, width=width, **kwargs)
        self.var = textvariable
        self.search_fn = search_fn
        self.on_select_fn = on_select_fn
        self.popup = None
        self.listbox = None
        self._lookup = {}
        self._selecting = False

        self.bind("<KeyRelease>", self.on_key_release)
        self.bind("<Down>", self.on_down)
        self.bind("<Up>", self.on_up)
        self.bind("<Return>", self.on_return)
        self.bind("<Escape>", self.hide_popup)
        self.bind("<FocusOut>", self.on_focus_out)

    def on_key_release(self, event):
        if event.keysym in ("Up", "Down", "Return", "Escape", "Tab"):
            return
        typed = self.var.get()
        if not typed.strip():
            self.hide_popup()
            if self.on_select_fn:
                self.on_select_fn(None)
            return

        matches = self.search_fn(typed)
        if not matches:
            self.hide_popup()
            if self.on_select_fn:
                self.on_select_fn(None)
            return

        self.show_popup(matches)

    def show_popup(self, matches):
        if not self.popup or not self.popup.winfo_exists():
            self.popup = tk.Toplevel(self.winfo_toplevel())
            self.popup.wm_overrideredirect(True)
            self.popup.attributes("-topmost", True)
            
            frame = tk.Frame(self.popup, bg="#0562b9", bd=1)
            frame.pack(fill="both", expand=True)

            self.listbox = tk.Listbox(
                frame,
                font=("Arial", 9),
                bg="#ffffff",
                fg="#1e293b",
                selectbackground="#0562b9",
                selectforeground="#ffffff",
                activestyle="none",
                relief="flat",
                bd=0,
                cursor="hand2",
            )
            self.listbox.pack(fill="both", expand=True)
            self.listbox.bind("<Button-1>", self.on_listbox_click)
            self.listbox.bind("<ButtonRelease-1>", self.on_listbox_click)

        # Position popup directly under Entry
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height() + 2
        w = max(self.winfo_width(), 340)
        h = min(180, len(matches) * 24 + 6)
        self.popup.geometry(f"{w}x{h}+{x}+{y}")

        self.listbox.delete(0, tk.END)
        self._lookup = {}
        for idx, row in enumerate(matches):
            st_id = str(row[0] or "")
            name = str(row[1] or "")
            addr = str(row[2] or "").replace("\n", ", ").strip()

            if addr:
                display_str = f"{name} — {addr}"
            else:
                display_str = f"{name} ({st_id})" if st_id else name

            self.listbox.insert(tk.END, display_str)
            self._lookup[idx] = {
                "student_id": st_id,
                "name": name,
                "address": addr,
                "display_str": display_str
            }

    def hide_popup(self, event=None):
        if self.popup and self.popup.winfo_exists():
            try:
                self.popup.destroy()
            except Exception:
                pass
            self.popup = None
            self.listbox = None

    def on_focus_out(self, event):
        if self._selecting:
            return
        self.after(250, self.hide_popup)

    def on_down(self, event):
        if self.listbox and self.popup and self.popup.winfo_exists():
            cur = self.listbox.curselection()
            idx = 0 if not cur else min(self.listbox.size() - 1, cur[0] + 1)
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(idx)
            self.listbox.see(idx)
            return "break"

    def on_up(self, event):
        if self.listbox and self.popup and self.popup.winfo_exists():
            cur = self.listbox.curselection()
            if cur:
                idx = max(0, cur[0] - 1)
                self.listbox.selection_clear(0, tk.END)
                self.listbox.selection_set(idx)
                self.listbox.see(idx)
            return "break"

    def on_return(self, event):
        if self.listbox and self.popup and self.popup.winfo_exists():
            cur = self.listbox.curselection()
            if cur:
                self.select_index(cur[0])
                return "break"

    def on_listbox_click(self, event):
        if self.listbox:
            self._selecting = True
            idx = self.listbox.nearest(event.y)
            if 0 <= idx < self.listbox.size():
                self.select_index(idx)
            self._selecting = False

    def select_index(self, idx):
        if idx in self._lookup:
            info = self._lookup[idx]
            self.var.set(info["name"])
            if self.on_select_fn:
                self.on_select_fn(info)
        self.hide_popup()

class App:
    def __init__(self, root, db_path=None, initial_data=None):
        self.root = root
        root.title(APP_TITLE); root.geometry("1280x800"); root.minsize(1100, 700); root.configure(bg="#eef3f9")
        
        self.db_path = Path(db_path) if db_path else DB_FILE
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(self.db_path))
        self.db.execute("""CREATE TABLE IF NOT EXISTS receipts(
        id INTEGER PRIMARY KEY AUTOINCREMENT, receipt_no TEXT, date TEXT, student_id TEXT, student TEXT,
        amount REAL, amount_words TEXT, towards TEXT, payment_mode TEXT, created_at TEXT)""")
        try:
            self.db.execute("ALTER TABLE receipts ADD COLUMN student_id TEXT")
        except Exception:
            pass
        self.db.commit()

        self.template = Image.open(get_template_path()).convert("RGB")
        
        init_dict = initial_data or {}

        self.student_id = tk.StringVar(value=str(init_dict.get("student_id", "")))
        
        receipt_val = str(init_dict.get("receipt_no", "")).strip()
        if not receipt_val:
            receipt_val = self.next_no()
        self.receipt_no = tk.StringVar(value=receipt_val)

        date_val = str(init_dict.get("payment_date", init_dict.get("date", ""))).strip()
        if not date_val:
            date_val = datetime.now().strftime("%d-%m-%Y")
        self.date = tk.StringVar(value=date_val)

        student_val = str(init_dict.get("student_name", init_dict.get("student", init_dict.get("name", "")))).strip()
        self.student = tk.StringVar(value=student_val)
        self.student_address = str(init_dict.get("student_address", init_dict.get("address", ""))).strip()

        amt_val = str(init_dict.get("amount", "")).strip()
        self.amount = tk.StringVar(value=amt_val)

        words_val = str(init_dict.get("amount_words", "")).strip()
        if not words_val:
            try:
                words_val = words(float(amt_val)) if amt_val else "Rupees Zero Only"
            except Exception:
                words_val = "Rupees Zero Only"
        self.words = tk.StringVar(value=words_val)

        towards_val = str(init_dict.get("towards", init_dict.get("remarks", init_dict.get("course", "ADMISSION FEE – CNC TRAINING COURSE")))).strip().upper()
        if not towards_val:
            towards_val = "ADMISSION FEE – CNC TRAINING COURSE"
        self.towards = tk.StringVar(value=towards_val)

        payment_val = str(init_dict.get("payment_mode", "CASH")).strip().upper()
        if not payment_val:
            payment_val = "CASH"
        self.payment = tk.StringVar(value=payment_val)

        self.build()
        self.update()

    def search_students_db(self, query: str):
        if not self.db:
            return []
        try:
            pattern = f"%{query.strip()}%"
            cursor = self.db.cursor()
            cursor.execute("""
                SELECT student_id, name, address FROM students
                WHERE name LIKE ? OR student_id LIKE ? OR address LIKE ?
                ORDER BY name ASC LIMIT 25
            """, (pattern, pattern, pattern))
            return cursor.fetchall()
        except Exception:
            return []

    def on_student_info_selected(self, info):
        if info:
            if info.get("student_id"):
                self.student_id.set(info["student_id"])
            if "address" in info:
                self.student_address = info["address"]
        else:
            self.student_address = ""
        self.update()

    def next_no(self):
        r = self.db.execute("SELECT receipt_no FROM receipts ORDER BY id DESC LIMIT 1").fetchone()
        if not r or not r[0]: return "NPC/26-27/1001"
        try:
            a, b, c = r[0].rsplit("/", 2); return f"{a}/{b}/{int(c)+1}"
        except: return "NPC/26-27/1001"

    def build(self):
        h = tk.Frame(self.root, bg="#0562b9", height=82); h.pack(fill="x")
        tk.Label(h, text="NEW PREMIER TRAINING CENTRE", font=("Arial", 25, "bold"), fg="white", bg="#0562b9").pack(anchor="w", padx=25, pady=(12, 0))
        tk.Label(h, text="CNC Training Fee Receipt", font=("Arial", 11), fg="white", bg="#0562b9").pack(anchor="w", padx=26, pady=(2, 10))
        body = tk.Frame(self.root, bg="#eef3f9"); body.pack(fill="both", expand=True, padx=12, pady=12)
        left = tk.LabelFrame(body, text="  RECEIPT DETAILS  ", font=("Arial", 10, "bold"), bg="#f8fafc", fg="#174b7a", padx=14, pady=10); left.pack(side="left", fill="y", padx=(0, 10))
        
        fs = [
            ("Student ID", self.student_id),
            ("Receipt No.", self.receipt_no),
            ("Date", self.date),
            ("Received with thanks from", self.student),
            ("AMOUNT RECEIVED", self.amount),
            ("Sum of Rupees", self.words),
            ("Towards", self.towards),
            ("Payment Mode", self.payment)
        ]
        
        for i, (lab, var) in enumerate(fs):
            tk.Label(left, text=lab, bg="#f8fafc", fg="#1e293b", font=("Arial", 10, "bold" if lab == "AMOUNT RECEIVED" else "normal")).grid(row=i, column=0, sticky="w", pady=6)
            if lab == "Received with thanks from":
                w = AutocompleteEntry(left, textvariable=var, search_fn=self.search_students_db, on_select_fn=self.on_student_info_selected, width=33)
                self.student_entry = w
            elif lab == "Towards":
                w = ttk.Combobox(left, textvariable=var, width=31, values=["ADMISSION FEE – CNC TRAINING COURSE", "CNC TRAINING FEE", "VMC TRAINING FEE", "COURSE FEE", "MONTHLY FEE", "OTHER"])
                w.bind("<KeyRelease>", lambda e: self.update())
                w.bind("<<ComboboxSelected>>", lambda e: self.update())
            elif lab == "Payment Mode":
                w = ttk.Combobox(left, textvariable=var, width=31, values=["CASH", "ONLINE", "UPI", "BANK TRANSFER", "CARD", "CHEQUE"])
                w.bind("<KeyRelease>", lambda e: self.update())
                w.bind("<<ComboboxSelected>>", lambda e: self.update())
            else:
                w = tk.Entry(left, textvariable=var, width=33)
                w.bind("<KeyRelease>", lambda e: self.update())
            w.grid(row=i, column=1, sticky="ew", padx=(10, 0), pady=6)
            if lab == "AMOUNT RECEIVED":
                w.bind("<KeyRelease>", lambda e: self.refresh())

        for r, (txt, cmd) in enumerate([("UPDATE PREVIEW", self.update), ("SAVE RECEIPT", self.save), ("PRINT / SAVE A5 PDF", self.pdf), ("NEW RECEIPT", self.new)], 9):
            tk.Button(left, text=txt, command=cmd, height=2, bg="#e8f0f8", fg="#064f98", font=("Arial", 10, "bold"), relief="groove").grid(row=r, column=0, columnspan=2, sticky="ew", pady=4)

        right = tk.LabelFrame(body, text="  LIVE RECEIPT PREVIEW  ", font=("Arial", 10, "bold"), bg="#f8fafc", fg="#174b7a", padx=10, pady=10); right.pack(side="left", fill="both", expand=True)
        self.preview = tk.Label(right, bg="#dfe8f2"); self.preview.pack(fill="both", expand=True)
        self.status = tk.Label(self.root, text="Ready", anchor="w", bg="#d8e6f4", fg="#174b7a", padx=12); self.status.pack(fill="x", side="bottom")
        self.root.bind("<Configure>", self.resize)

    def refresh(self):
        try:
            v = self.amount.get().replace(",", "").replace("₹", "").strip()
            self.words.set(words(float(v)) if v else "Rupees Zero Only")
        except: self.words.set("")

    def money(self):
        try: return float(self.amount.get().replace(",", "").replace("₹", "").strip())
        except: return 0

    def compose(self):
        data = {
            "receipt_no": self.receipt_no.get(),
            "date": self.date.get(),
            "student_id": self.student_id.get(),
            "student": self.student.get(),
            "student_address": getattr(self, "student_address", ""),
            "amount": self.amount.get(),
            "amount_words": self.words.get(),
            "towards": self.towards.get(),
            "payment_mode": self.payment.get()
        }
        return compose_receipt_image(data)

    def update(self):
        self.refresh(); self.current = self.compose()
        pw = max(500, self.preview.winfo_width() - 20); ph = max(350, self.preview.winfo_height() - 20)
        s = min(pw / 1491, ph / 1055); disp = self.current.resize((int(1491 * s), int(1055 * s)), Image.Resampling.LANCZOS)
        self.tk = ImageTk.PhotoImage(disp); self.preview.configure(image=self.tk)
        self.status.configure(text="Preview updated • A5 Landscape • 210 × 148 mm")

    def resize(self, e=None):
        if hasattr(self, "timer"): self.root.after_cancel(self.timer)
        self.timer = self.root.after(120, self.update)

    def save(self):
        if not self.student.get().strip(): messagebox.showwarning("Missing name", "Please enter the student's name."); return
        if self.money() <= 0: messagebox.showwarning("Missing amount", "Please enter the amount received."); return
        self.refresh()
        
        full_student_str = self.student.get().strip()
        addr = getattr(self, "student_address", "").strip()
        if addr and not full_student_str.upper().endswith(addr.upper()):
            full_student_str = f"{full_student_str}, {addr}"

        self.db.execute("""INSERT INTO receipts(receipt_no, date, student_id, student, amount, amount_words, towards, payment_mode, created_at)
        VALUES(?,?,?,?,?,?,?,?,?)""", (self.receipt_no.get(), self.date.get(), self.student_id.get().strip(), full_student_str, self.money(), self.words.get(), self.towards.get(), self.payment.get(), datetime.now().isoformat(timespec="seconds")))
        self.db.commit()
        self.status.configure(text=f"Receipt {self.receipt_no.get()} saved.")
        messagebox.showinfo("Saved", "Receipt saved successfully.")

    def pdf(self):
        try:
            self.current = self.compose()
            name = "Receipt_" + self.receipt_no.get().replace("/", "-") + ".pdf"
            p = filedialog.asksaveasfilename(title="Save A5 Receipt PDF", defaultextension=".pdf", initialfile=name, filetypes=[("PDF files", "*.pdf")])
            if not p: return
            pw, ph = landscape(A5); c = canvas.Canvas(p, pagesize=(pw, ph))
            c.drawImage(ImageReader(self.current), 0, 0, width=pw, height=ph, preserveAspectRatio=False, mask="auto")
            c.showPage(); c.save()
            if messagebox.askyesno("A5 PDF Ready", "A5 PDF saved successfully.\n\nPrint it now?"):
                try: os.startfile(p, "print")
                except: messagebox.showinfo("Print", "Open the PDF and choose A5 Landscape.")
        except Exception as e: messagebox.showerror("PDF Error", str(e))

    def new(self):
        self.student_id.set("")
        self.student_address = ""
        self.receipt_no.set(self.next_no()); self.date.set(datetime.now().strftime("%d-%m-%Y"))
        self.student.set(""); self.amount.set(""); self.words.set("Rupees Zero Only")
        self.towards.set("ADMISSION FEE – CNC TRAINING COURSE"); self.payment.set("CASH"); self.update()

def launch_receipt_gui(db_path=None, initial_data=None):
    root = tk.Tk()
    app = App(root, db_path=db_path, initial_data=initial_data)
    root.mainloop()

if __name__ == "__main__":
    db_p = None
    data = None
    if len(sys.argv) > 1:
        import argparse
        parser = argparse.ArgumentParser()
        parser.add_argument("--db", help="Path to SQLite database file")
        parser.add_argument("--data", help="JSON string with initial student/payment data")
        args, _ = parser.parse_known_args()
        if args.db: db_p = args.db
        if args.data:
            try: data = json.loads(args.data)
            except Exception: pass
    launch_receipt_gui(db_path=db_p, initial_data=data)
