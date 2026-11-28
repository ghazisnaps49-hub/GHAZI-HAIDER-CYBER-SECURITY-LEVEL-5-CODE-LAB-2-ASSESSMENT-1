import random
import tkinter as tk
from tkinter import ttk, messagebox

# ---------- quiz settings ----------
TOTAL_QUESTIONS = 10
POINTS_FIRST_TRY = 10
POINTS_SECOND_TRY = 5

# ---------- colours ----------
BG = "#1E293B"
TEXT = "#F8FAFC"
MUTED = "#CBD5E1" 
DIM = "#94A3B8"
BLUE = "#38BDF8"


# main application class that holds the quiz state and every screen
class MathsQuizApp:
  """Tkinter GUI application for the 10-question Arithmetic Maths Quiz."""

  # sets up the window, the quiz state variables and the main container frame
  def __init__(self, root):
    self.root = root
    self.root.title("Arithmetic Maths Quiz")
    self.root.resizable(False, False)
    self.root.configure(bg=BG)
    self.centre_window(480, 420)

    # Quiz state variables
    self.difficulty = None
    self.question_num = 0
    self.total_questions = TOTAL_QUESTIONS
    self.score = 0
    self.attempt = 1
    self.correct_count = 0
    self.num1 = 0
    self.num2 = 0
    self.operation = "+"

    # One container frame is reused for the Menu, Quiz and Results screens
    self.container = tk.Frame(self.root, bg=BG)
    self.container.pack(expand=True, fill="both", padx=25, pady=25)

    self.displayMenu()

  # ---------- helpers ----------
  # places the window in the middle of the screen
  def centre_window(self, width, height):
    """Opens the window in the middle of the screen."""
    x = (self.root.winfo_screenwidth() - width) // 2
    y = (self.root.winfo_screenheight() - height) // 2
    self.root.geometry(f"{width}x{height}+{x}+{y}")

  # wipes the container frame so the next screen can be drawn in its place
  def clear_container(self):
    """Removes all widgets from the main container frame."""
    for widget in self.container.winfo_children():
      widget.destroy()

  # ---------- menu ----------
  # draws the difficulty menu shown at the start and after each quiz
  def displayMenu(self):
    """Displays the difficulty level menu at the beginning of the quiz."""
    self.clear_container()

    title_lbl = tk.Label(
      self.container,
      text="DIFFICULTY LEVEL",
      font=("Arial", 18, "bold"),
      fg=TEXT,
      bg=BG
    )
    title_lbl.pack(pady=(10, 8))

    sub_lbl = tk.Label(
      self.container,
      text=f"Select a difficulty level to start the {self.total_questions}-question quiz:",
      font=("Arial", 10),
      fg=MUTED,
      bg=BG
    )
    sub_lbl.pack(pady=(0, 20))

    levels = [
      ("1. Easy (Single-digit numbers)", "easy", "#16A34A", "#15803D"),
      ("2. Moderate (Double-digit numbers)", "moderate", "#2563EB", "#1D4ED8"),
      ("3. Advanced (4-digit numbers)", "advanced", "#DC2626", "#B91C1C")
    ]

    for label_text, level_key, colour, hover in levels:
      btn = tk.Button(
        self.container,
        text=label_text,
        font=("Arial", 11, "bold"),
        fg="white",
        bg=colour,
        activebackground=hover,
        activeforeground="white",
        width=32,
        pady=8,
        bd=0,
        cursor="hand2",
        command=lambda lvl=level_key: self.start_quiz(lvl)
      )
      btn.pack(pady=6)

    hint_lbl = tk.Label(
      self.container,
      text="Each question is worth 10 points, or 5 on the second try.",
      font=("Arial", 9),
      fg=DIM,
      bg=BG
    )
    hint_lbl.pack(pady=(14, 0))

  # ---------- question generation ----------
  # resets the score and counters for the chosen level and loads question 1
  def start_quiz(self, level):
    """Resets the counters for the chosen difficulty and loads question 1."""
    self.difficulty = level
    self.question_num = 1
    self.score = 0
    self.correct_count = 0
    self.attempt = 1
    self.generate_next_problem()

  # picks two random operands that suit the chosen difficulty
  def randomInt(self, level):
    """Returns two random operands that suit the chosen difficulty level."""
    if level == "easy":
      return random.randint(0, 9), random.randint(0, 9)
    elif level == "moderate":
      return random.randint(10, 99), random.randint(10, 99)
    else:
      return random.randint(1000, 9999), random.randint(1000, 9999)

  # randomly chooses addition or subtraction
  def decideOperation(self):
    """Randomly decides whether the problem is addition or subtraction."""
    return random.choice(["+", "-"])

  # creates a new question, resets the attempt counter and displays it
  def generate_next_problem(self):
    """Generates the operands and operation for the current question and shows it."""
    self.attempt = 1
    self.num1, self.num2 = self.randomInt(self.difficulty)
    self.operation = self.decideOperation()
    self.displayProblem(self.num1, self.num2, self.operation)

  # ---------- question screen ----------
  # draws the question screen with the progress bar, score and answer box
  def displayProblem(self, num1, num2, operation):
    """Displays the arithmetic question and a box for the user's answer."""
    self.clear_container()

    header_frame = tk.Frame(self.container, bg=BG)
    header_frame.pack(fill="x", pady=(0, 6))

    progress_lbl = tk.Label(
      header_frame,
      text=f"Question {self.question_num} of {self.total_questions}",
      font=("Arial", 11, "bold"),
      fg=DIM,
      bg=BG
    )
    progress_lbl.pack(side="left")

    score_lbl = tk.Label(
      header_frame,
      text=f"Score: {self.score} / 100",
      font=("Arial", 11, "bold"),
      fg=BLUE,
      bg=BG
    )
    score_lbl.pack(side="right")

    bar = ttk.Progressbar(
      self.container,
      maximum=self.total_questions,
      value=self.question_num - 1,
      length=400
    )
    bar.pack(pady=(0, 10))

    level_lbl = tk.Label(
      self.container,
      text=f"Level: {self.difficulty.capitalize()}",
      font=("Arial", 9),
      fg=DIM,
      bg=BG
    )
    level_lbl.pack()

    problem_lbl = tk.Label(
      self.container,
      text=f"{num1} {operation} {num2} =",
      font=("Arial", 26, "bold"),
      fg=TEXT,
      bg=BG
    )
    problem_lbl.pack(pady=(10, 10))

    self.answer_entry = tk.Entry(
      self.container,
      font=("Arial", 16),
      justify="center",
      width=14
    )
    self.answer_entry.pack(pady=8)
    self.answer_entry.focus_set()
    self.answer_entry.bind("<Return>", lambda event: self.handle_submission())

    submit_btn = tk.Button(
      self.container,
      text="Submit Answer",
      font=("Arial", 11, "bold"),
      fg="white",
      bg="#0284C7",
      activebackground="#0369A1",
      activeforeground="white",
      width=18,
      pady=7,
      bd=0,
      cursor="hand2",
      command=self.handle_submission
    )
    submit_btn.pack(pady=10)

    self.feedback_lbl = tk.Label(
      self.container,
      text=f"Attempt 1 of 2 ({POINTS_FIRST_TRY} pts)",
      font=("Arial", 10),
      fg=MUTED,
      bg=BG
    )
    self.feedback_lbl.pack(pady=(4, 0))

  # ---------- checking answers ----------
  # checks the answer, adds the points and shows the matching message box
  def isCorrect(self, user_answer, correct_answer):
    """Checks the answer, updates the score and shows a suitable message.
    Returns True if the answer was right, otherwise False."""
    if user_answer == correct_answer:
      points = POINTS_FIRST_TRY if self.attempt == 1 else POINTS_SECOND_TRY
      self.score += points
      self.correct_count += 1
      messagebox.showinfo("Correct!", f"Spot on! +{points} points.")
      return True

    if self.attempt == 1:
      self.feedback_lbl.config(
        text=f"Incorrect! Try one more time ({POINTS_SECOND_TRY} pts).",
        fg="#FBBF24"
      )
      messagebox.showwarning(
        "Incorrect",
        f"Wrong answer. You have 1 more chance for {POINTS_SECOND_TRY} points!"
      )
    else:
      messagebox.showerror(
        "Incorrect",
        f"Wrong again! The correct answer was {correct_answer}."
      )
    return False

  # validates the typed answer, then manages the attempts and moving on
  def handle_submission(self):
    """Validates the typed answer, checks it, and manages attempts and progress."""
    raw_val = self.answer_entry.get().strip()

    # Only whole numbers are accepted. A bad entry does not use up an attempt.
    try:
      user_ans = int(raw_val)
    except ValueError:
      messagebox.showwarning("Invalid Input", "Please enter a valid whole number.")
      self.answer_entry.delete(0, tk.END)
      self.answer_entry.focus_set()
      return

    if self.operation == "+":
      correct_ans = self.num1 + self.num2
    else:
      correct_ans = self.num1 - self.num2

    if self.isCorrect(user_ans, correct_ans):
      self.advance_quiz()
    elif self.attempt == 1:
      self.attempt = 2
      self.answer_entry.delete(0, tk.END)
      self.answer_entry.focus_set()
    else:
      self.advance_quiz()

  # loads the next question, or shows the results after the last one
  def advance_quiz(self):
    """Moves to the next question, or shows the results after the last one."""
    if self.question_num < self.total_questions:
      self.question_num += 1
      self.generate_next_problem()
    else:
      self.displayResults()

  # ---------- results ----------
  # turns the final score into a letter rank
  def calculate_rank(self, final_score):
    """Returns a letter rank based on the final score out of 100."""
    if final_score > 90:
      return "A+"
    elif final_score >= 80:
      return "A"
    elif final_score >= 70:
      return "B"
    elif final_score >= 60:
      return "C"
    elif final_score >= 50:
      return "D"
    else:
      return "F"

  # draws the final score, the rank and the play again and exit buttons
  def displayResults(self):
    """Shows the final score, the rank and a play-again prompt."""
    self.clear_container()

    rank = self.calculate_rank(self.score)

    done_lbl = tk.Label(
      self.container,
      text="QUIZ COMPLETE!",
      font=("Arial", 18, "bold"),
      fg=TEXT,
      bg=BG
    )
    done_lbl.pack(pady=(12, 10))

    score_lbl = tk.Label(
      self.container,
      text=f"Final Score: {self.score} / 100",
      font=("Arial", 15, "bold"),
      fg=BLUE,
      bg=BG
    )
    score_lbl.pack(pady=4)

    count_lbl = tk.Label(
      self.container,
      text=f"Questions answered correctly: {self.correct_count} of {self.total_questions}",
      font=("Arial", 10),
      fg=MUTED,
      bg=BG
    )
    count_lbl.pack(pady=2)

    rank_lbl = tk.Label(
      self.container,
      text=f"Rank Achieved: {rank}",
      font=("Arial", 14, "bold"),
      fg="#4ADE80",
      bg=BG
    )
    rank_lbl.pack(pady=8)

    prompt_lbl = tk.Label(
      self.container,
      text="Would you like to play again?",
      font=("Arial", 11),
      fg=MUTED,
      bg=BG
    )
    prompt_lbl.pack(pady=(14, 12))

    btn_frame = tk.Frame(self.container, bg=BG)
    btn_frame.pack()

    replay_btn = tk.Button(
      btn_frame,
      text="Play Again",
      font=("Arial", 11, "bold"),
      fg="white",
      bg="#16A34A",
      activebackground="#15803D",
      activeforeground="white",
      width=13,
      pady=7,
      bd=0,
      cursor="hand2",
      command=self.displayMenu
    )
    replay_btn.pack(side="left", padx=8)

    quit_btn = tk.Button(
      btn_frame,
      text="Exit",
      font=("Arial", 11, "bold"),
      fg="white",
      bg="#DC2626",
      activebackground="#B91C1C",
      activeforeground="white",
      width=13,
      pady=7,
      bd=0,
      cursor="hand2",
      command=self.root.destroy
    )
    quit_btn.pack(side="left", padx=8)


if __name__ == "__main__":
  root = tk.Tk()
  app = MathsQuizApp(root)
  root.mainloop()