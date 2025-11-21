import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import json
import os

# --------------------- DATA LEVEL ---------------------

SOAL_LEVEL1 = [
    {"kata": "sampiyan", "pilihan": ["anda", "dia", "kami", "mereka"], "jawab": "anda"},
    {"kata": "arep", "pilihan": ["ingin", "makan", "minum", "lari"], "jawab": "ingin"},
    {"kata": "ngakan", "pilihan": ["makan", "belajar", "tidur", "minum"], "jawab": "makan"},
    {"kata": "lerres", "pilihan": ["benar", "salah", "marah", "malu"], "jawab": "benar"},
    {"kata": "kasokan", "pilihan": ["senang", "sedih", "bingung", "lelah"], "jawab": "senang"},
]

SOAL_LEVEL2 = [
    {"target": "Sampiyan arep ngakan apa?", "kata": ["sampiyan", "arep", "ngakan", "apa?"]},
    {"target": "Engkok tak bantu sampiyan", "kata": ["engkok", "tak", "bantu", "sampiyan"]},
    {"target": "Mator sakalangkong", "kata": ["mator", "sakalangkong"]},
]

PAIRS_LEVEL3 = [
    ("sampiyan", "anda"),
    ("ngakan", "makan"),
    ("arep", "ingin"),
    ("bhunga", "senang"),
    ("mator", "terima kasih"),
]

SAVEFILE = "doulinggo_score.json"

# ------------------ UTIL SCORE ------------------

def load_score():
    if os.path.exists(SAVEFILE):
        try:
            with open(SAVEFILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {"name": "-", "score": 0}
    return {"name": "-", "score": 0}

def save_score(name, score):
    with open(SAVEFILE, "w", encoding="utf-8") as f:
        json.dump({"name": name, "score": score}, f, ensure_ascii=False)

# ------------------ GAME CLASS -------------------

class DouLinggo(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Engghi Bhunten (Belajar Basa Madura Halus)")
        self.geometry("700x480")
        self.config(bg="#FFF8E7")

        # ---------------- game state ----------------
        self.score = 0
        self.level = 1
        self.time_left = 60
        self.running = False
        self.timer_job = None
        self.highscore = load_score()

        # index tracker untuk level 1 & 2
        self.l1_index = 0
        self.l2_index = 0
        self.remaining_pairs = len(PAIRS_LEVEL3)

        # ---------------- UI ----------------
        self.header = tk.Label(self, text="Engghi Bhunten", font=("Arial", 22, "bold"), bg="#FFF8E7")
        self.header.pack(pady=10)

        self.status = tk.Label(self, text="", font=("Arial", 12), bg="#FFF8E7")
        self.status.pack()

        self.frame = tk.Frame(self, bg="#FFF8E7")
        self.frame.pack(expand=True, fill="both")

        self.show_menu()

    # ---------------- TIMER ----------------
    def update_status(self):
        self.status.config(text=f"Skor: {self.score} | Level: {self.level} | Waktu: {self.time_left}s")

    def stop_timer(self):
        self.running = False
        if self.timer_job is not None:
            try:
                self.after_cancel(self.timer_job)
            except Exception:
                pass
            self.timer_job = None

    def timer(self):
        if not self.running:
            return
        if self.time_left > 0:
            self.time_left -= 1
            self.update_status()
            self.timer_job = self.after(1000, self.timer)
        else:
            self.stop_timer()
            messagebox.showinfo("Waktu Habis", "Waktu habis! Lanjut level berikutnya.")
            self.after(200, self.play_next_level)

    # ---------------- UI HELPERS ----------------
    def clear(self):
        for widget in self.frame.winfo_children():
            widget.destroy()

    def show_menu(self):
        self.stop_timer()
        self.clear()
        tk.Label(self.frame, text="Sugeng Rawuh neng Dou Linggo!",
                 font=("Arial", 14), bg="#FFF8E7").pack(pady=20)

        tk.Button(self.frame, text="Mulai Main", width=20, command=self.start).pack(pady=10)
        tk.Label(self.frame, text=f"Highscore: {self.highscore.get('name','-')} — {self.highscore.get('score',0)}",
                 font=("Arial", 11), bg="#FFF8E7").pack(pady=10)

    # ---------------- GAME FLOW ----------------
    def start(self):
        self.score = 0
        self.level = 1
        self.l1_index = 0
        self.l2_index = 0
        self.remaining_pairs = len(PAIRS_LEVEL3)
        self.time_left = 60
        self.update_status()
        self.play_level()

    def play_level(self):
        self.clear()
        self.stop_timer()
        if self.level == 1:
            self.level1()
        elif self.level == 2:
            self.level2()
        elif self.level == 3:
            self.level3()
        else:
            self.finish()
            return
        self.time_left = 60
        self.update_status()
        self.running = True
        self.timer()

    def play_next_level(self):
        self.stop_timer()
        self.play_level()

    # ---------------- LEVEL 1 ----------------
    def level1(self):
        self.clear()
        self.q = SOAL_LEVEL1[self.l1_index]
        tk.Label(self.frame, text=f"Arti kata: '{self.q['kata']}'", font=("Arial", 16), bg="#FFF8E7").pack(pady=20)
        for pilihan in self.q["pilihan"]:
            tk.Button(self.frame, text=pilihan, width=25,
                      command=lambda p=pilihan: self.answer_level1(p)).pack(pady=5)

    def answer_level1(self, pilih):
        self.stop_timer()
        if pilih == self.q["jawab"]:
            self.score += 10
            messagebox.showinfo("Benar!", "Sampiyan bener!")
        else:
            self.score -= 3
            messagebox.showwarning("Salah!", f"Jawaban benar: {self.q['jawab']}")

        self.l1_index += 1
        if self.l1_index < len(SOAL_LEVEL1):
            self.level1()
        else:
            self.level = 2
            self.play_level()

    # ---------------- LEVEL 2 ----------------
    def level2(self):
        self.clear()
        self.q2 = SOAL_LEVEL2[self.l2_index]
        self.susun = []
        tk.Label(self.frame, text="Susun kalimat berikut:", font=("Arial", 15), bg="#FFF8E7").pack(pady=10)

        kata = self.q2["kata"][:]
        random.shuffle(kata)

        self.label_susun = tk.Label(self.frame, text="(Kosong)", font=("Arial", 13), bg="#FFF8E7")
        self.label_susun.pack(pady=10)

        btn_frame = tk.Frame(self.frame, bg="#FFF8E7")
        btn_frame.pack(pady=6)
        for k in kata:
            tk.Button(btn_frame, text=k, command=lambda w=k: self.add_word(w)).pack(side="left", padx=5)

        tk.Button(self.frame, text="Kirim", command=self.check_level2).pack(pady=20)

    def add_word(self, word):
        self.susun.append(word)
        self.label_susun.config(text=" ".join(self.susun))

    def normalize(self, text):
        txt = text.lower()
        allowed = [c for c in txt if c.isalnum() or c.isspace()]
        return " ".join("".join(allowed).split()).strip()

    def check_level2(self):
        self.stop_timer()
        jawab = " ".join(self.susun)
        if self.normalize(jawab) == self.normalize(self.q2["target"]):
            self.score += 15
            messagebox.showinfo("Benar!", "Susunan panjenengan bener!")
        else:
            self.score -= 5
            messagebox.showwarning("Salah!", f"Jawaban benar: {self.q2['target']}")

        self.l2_index += 1
        if self.l2_index < len(SOAL_LEVEL2):
            self.level2()
        else:
            self.level = 3
            self.play_level()

    # ---------------- LEVEL 3 ----------------
    def level3(self):
        self.clear()
        tk.Label(self.frame, text="Cocokkan arti kata!", font=("Arial", 15), bg="#FFF8E7").pack(pady=10)
        self.remaining_pairs = len(PAIRS_LEVEL3)

        for a, b in PAIRS_LEVEL3:
            tk.Button(self.frame, text=f"{a} = {b}",
                      command=lambda a=a, b=b: self.match(a, b)).pack(pady=5)

    def match(self, a, b):
        self.stop_timer()
        self.score += 5
        self.remaining_pairs -= 1
        if self.remaining_pairs <= 0:
            self.level = 4
            self.after(150, self.play_next_level)
        else:
            self.running = True
            self.timer()

    # ---------------- FINISH ----------------
    def finish(self):
        self.stop_timer()
        self.clear()
        tk.Label(self.frame, text=f"Selamet! Skor akhir: {self.score}", font=("Arial", 17), bg="#FFF8E7").pack(pady=30)

        if self.score > self.highscore.get("score", 0):
            nama = simpledialog.askstring("Highscore!", "Tulis nama panjenengan:")
            if not nama:
                nama = "anonim"
            save_score(nama, self.score)
            self.highscore = {"name": nama, "score": self.score}

        tk.Button(self.frame, text="Main Lagi", command=self.start).pack(pady=10)
        tk.Button(self.frame, text="Keluar", command=self.destroy).pack()

# --------------------- RUN ---------------------
if __name__ == "__main__":
    DouLinggo().mainloop()
