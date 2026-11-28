from pathlib import Path
import random
import tkinter as tk
from tkinter import messagebox

# Built-in jokes, so the app still works if randomJokes.txt can't be found
DEFAULT_JOKES = [
    ("Don't fart in an apple store.", "Why? Because they don't have windows."),
    ("Why did the chicken cross the road?", "To get to the other side."),
    ("What do you call a fake noodle?", "An impasta."),
    ("Why don't scientists trust atoms?", "Because they make up everything!"),
    ("Why did the math book look sad?", "Because it had too many problems."),
    ("What do you call a bear with no teeth?", "A gummy bear."),
    ("Why can't you give Elsa a balloon?", "Because she will let it go."),
    ("What do you call cheese that isn't yours?", "Nacho cheese."),
    ("Why did the bicycle fall over?", "Because it was two-tired."),
    ("What do you call a sleeping dinosaur?", "A dino-snore."),
    ("Why did the scarecrow win an award?", "Because he was outstanding in his field!"),
]

# ---------- colours ----------
BG = "#1E242B"
ACCENT = "#38BDF8"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
BUTTON = "#334155"
BUTTON_HOVER = "#475569"


# turns one 'setup?punchline' line into a pair, or None if the line is not valid
def parse_joke(line):
    """Turns one line of the form 'Setup?Punchline' into a (setup, punchline) pair.
    Returns None if the line is not a valid joke."""
    line = line.strip()
    if "?" not in line:
        return None
    setup_part, punchline_part = line.split("?", 1)
    setup = (setup_part + "?").strip()
    punchline = punchline_part.strip()
    if setup and punchline:
        return setup, punchline
    return None


# searches the usual folders for randomJokes.txt, falling back to the built-in jokes
def load_jokes(filename="randomJokes.txt"):
    """Loads jokes from randomJokes.txt if it can be found, otherwise uses the built-in jokes."""
    script_dir = Path(__file__).resolve().parent
    candidate_paths = [
        script_dir / filename,
        script_dir / "resources" / filename,
        Path.cwd() / filename,
        Path.cwd() / "resources" / filename,
    ]

    for path in candidate_paths:
        if not path.is_file():
            continue
        jokes = []
        try:
            with path.open("r", encoding="utf-8") as file:
                for raw_line in file:
                    joke = parse_joke(raw_line)
                    if joke:
                        jokes.append(joke)
        except OSError:
            continue
        if jokes:
            return jokes

    return DEFAULT_JOKES.copy()


# main application class that holds the window, the jokes and the button actions
class AlexaJokeApp:
    # builds the window, loads the jokes and creates every widget
    def __init__(self, root):
        self.root = root
        self.root.title("Alexa Joke Assistant")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self.centre_window(560, 400)

        self.jokes = load_jokes()
        self.current_joke = None
        self.remaining_jokes = []

        self.main_frame = tk.Frame(self.root, bg=BG, padx=25, pady=25)
        self.main_frame.pack(fill="both", expand=True)

        # Header
        self.title_label = tk.Label(
            self.main_frame,
            text="ALEXA JOKE ASSISTANT",
            font=("Segoe UI", 16, "bold"),
            fg=ACCENT,
            bg=BG,
        )
        self.title_label.pack(pady=(0, 12))

        # Joke setup
        self.setup_label = tk.Label(
            self.main_frame,
            text='Click "Alexa tell me a Joke" to get started.',
            font=("Segoe UI", 12, "bold"),
            fg=TEXT,
            bg=BG,
            wraplength=500,
            justify="center",
        )
        self.setup_label.pack(pady=(10, 8))

        # Punchline
        self.punchline_label = tk.Label(
            self.main_frame,
            text="",
            font=("Segoe UI", 11, "italic"),
            fg=MUTED,
            bg=BG,
            wraplength=500,
            justify="center",
        )
        self.punchline_label.pack(pady=(0, 10))

        # Counter showing how far through the current round of jokes we are
        self.counter_label = tk.Label(
            self.main_frame,
            text="",
            font=("Segoe UI", 9),
            fg=MUTED,
            bg=BG,
        )
        self.counter_label.pack(pady=(0, 10))

        # Main button
        self.alexa_btn = tk.Button(
            self.main_frame,
            text="Alexa tell me a Joke",
            font=("Segoe UI", 11, "bold"),
            bg=ACCENT,
            fg="#0F172A",
            activebackground="#0284C7",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=18,
            pady=8,
            cursor="hand2",
            command=self.tell_joke,
        )
        self.alexa_btn.pack(pady=(0, 12))

        # Second row of buttons
        btn_row = tk.Frame(self.main_frame, bg=BG)
        btn_row.pack(pady=(0, 12))

        self.punchline_btn = self.make_button(
            btn_row, "Show Punchline", self.show_punchline)
        self.punchline_btn.grid(row=0, column=0, padx=6)

        self.next_btn = self.make_button(btn_row, "Next Joke", self.tell_joke)
        self.next_btn.grid(row=0, column=1, padx=6)

        # Quit button
        self.quit_btn = tk.Button(
            self.main_frame,
            text="Quit",
            font=("Segoe UI", 10),
            bg="#475569",
            fg=TEXT,
            activebackground="#EF4444",
            activeforeground="#FFFFFF",
            relief="flat",
            width=12,
            pady=5,
            cursor="hand2",
            command=self.root.destroy,
        )
        self.quit_btn.pack()

        # Keyboard shortcuts: Enter = next joke, Space = show punchline
        self.root.bind("<Return>", lambda event: self.tell_joke())
        self.root.bind("<space>", lambda event: self.show_punchline())

    # ---------- helpers ----------
    # places the window in the middle of the screen
    def centre_window(self, width, height):
        """Opens the window in the middle of the screen."""
        x = (self.root.winfo_screenwidth() - width) // 2
        y = (self.root.winfo_screenheight() - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    # creates one of the smaller grey buttons with a hover effect
    def make_button(self, parent, text, command):
        """Creates one of the smaller grey buttons with a hover effect."""
        btn = tk.Button(
            parent,
            text=text,
            font=("Segoe UI", 10, "bold"),
            bg=BUTTON,
            fg=TEXT,
            activebackground=BUTTON_HOVER,
            activeforeground="#FFFFFF",
            relief="flat",
            width=15,
            pady=6,
            cursor="hand2",
            command=command,
        )
        btn.bind("<Enter>", lambda event: btn.config(bg=BUTTON_HOVER))
        btn.bind("<Leave>", lambda event: btn.config(bg=BUTTON))
        return btn

    # ---------- actions ----------
    # shows the next joke setup from a shuffled list, so nothing repeats until all are used
    def tell_joke(self):
        """Shows the setup of the next joke. Every joke is used once before any repeats."""
        if not self.remaining_jokes:
            self.remaining_jokes = self.jokes.copy()
            random.shuffle(self.remaining_jokes)

        self.current_joke = self.remaining_jokes.pop()
        self.setup_label.config(text=self.current_joke[0])
        self.punchline_label.config(text="")

        shown = len(self.jokes) - len(self.remaining_jokes)
        self.counter_label.config(text=f"Joke {shown} of {len(self.jokes)}")

    # reveals the punchline, or asks the user to request a joke first
    def show_punchline(self):
        """Shows the punchline of the current joke."""
        if not self.current_joke:
            messagebox.showinfo(
                "Alexa Joke Assistant", 'Click "Alexa tell me a Joke" first!')
            return
        self.punchline_label.config(text=self.current_joke[1])


if __name__ == "__main__":
    root = tk.Tk()
    app = AlexaJokeApp(root)
    root.mainloop()