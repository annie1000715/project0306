import tkinter as tk
import random
import time

WORD_BANKS = {
    "Normal": ["apple", "banana", "milk", "peach", "cap", "ruler"],
    "Hard": ["convenient", "excellent", "foreigner", "department", "ironic"],
    "Nightmare": [
        "practice makes perfect.",
        "accuracy is key.",
        "python is amazing.",
        "stay positive",
        "be cheerful and hopeful",
    ],
}

score = 0
current_round = 0
total_rounds = 0
time_left = 0.0
timer_running = False
current_word = ""
difficulty = "Normal"

total_time_spent = 0.0
total_correct_chars = 0
round_start_time = 0.0
timer_id = None


def set_difficulty(level):
    global difficulty
    difficulty = level
    info_label.config(text=f"{difficulty} 模式", fg="yellow")


def start_game():
    global score, current_round, total_rounds, total_time_spent, total_correct_chars

    try:
        rounds_input = round_entry.get()
        total_rounds = int(rounds_input)
    except ValueError:
        result_label.config(text="請輸入有效數字", fg="red")
        return

    if total_rounds <= 0:
        result_label.config(text="回合數必須大於 0", fg="red")
        return

    score = 0
    current_round = 0
    total_time_spent = 0.0
    total_correct_chars = 0
    score_label.config(text=f"得分: {score}")

    round_entry.config(state="disabled")
    start_btn.config(state="disabled")
    btn_normal.config(state="disabled")
    btn_hard.config(state="disabled")
    btn_nightmare.config(state="disabled")

    next_round()


def next_round():
    global current_round, current_word, time_left, timer_running, round_start_time

    current_round += 1

    if current_round > total_rounds:
        game_over()
        return

    round_info_label.config(text=f"Round: {current_round} / {total_rounds}")
    result_label.config(text="")

    current_word = random.choice(WORD_BANKS[difficulty])
    question_label.config(text=current_word, fg="black")

    answer_entry.config(state="normal")
    answer_entry.delete(0, "end")
    answer_entry.focus()

    if difficulty == "Nightmare":
        time_left = 15.0
    else:
        time_left = 10.0

    timer_label.config(text=f"Time: {time_left:.1f}s", fg="black")

    round_start_time = time.time()

    if not timer_running:
        timer_running = True
        update_timer()


def update_timer():
    global time_left, timer_running, timer_id

    if timer_running:
        if time_left > 0:
            time_left -= 0.1
            color = "red" if time_left <= 3 else "black"
            timer_label.config(text=f"Time: {time_left:.1f}s", fg=color)

            timer_id = root.after(100, update_timer)
        else:
            timer_running = False
            timer_label.config(text="Time: 0.0s", fg="red")
            check_answer(is_timeout=True)


def check_answer(event=None, is_timeout=False):
    global score, timer_running, timer_id, total_time_spent, total_correct_chars

    if not timer_running and not is_timeout:
        return

    timer_running = False
    if timer_id:
        root.after_cancel(timer_id)

    time_spent_this_round = time.time() - round_start_time
    total_time_spent += time_spent_this_round

    user_input = answer_entry.get().strip()
    answer_entry.config(state="disabled")

    if is_timeout:
        result_label.config(text=f"時間到！答案是: {current_word}", fg="red")
    elif user_input == current_word:
        score += 1
        total_correct_chars += len(current_word)
        score_label.config(text=f"得分: {score}")
        result_label.config(text="答對了！", fg="green")
    else:
        result_label.config(text=f"打錯了！答案是: {current_word}", fg="red")

    root.after(1000, next_round)


def game_over():
    answer_entry.delete(0, tk.END)
    answer_entry.config(state="disabled")
    question_label.config(text="GAME OVER", fg="red")

    time_in_minutes = total_time_spent / 60
    wpm = int((total_correct_chars / 5) / time_in_minutes) if time_in_minutes > 0 else 0
    accuracy = int((score / total_rounds) * 100) if total_rounds > 0 else 0

    result_text = f"Final Score: {score}/{total_rounds} ({accuracy}%)\nWPM: {wpm}"
    result_label.config(text=result_text, fg="green", font=("Arial", 14, "bold"))

    timer_label.config(text=f"總花費時間: {total_time_spent:.1f}s", fg="black")

    round_entry.config(state="normal")
    start_btn.config(state="normal")
    btn_normal.config(state="normal")
    btn_hard.config(state="normal")
    btn_nightmare.config(state="normal")


root = tk.Tk()
root.title("Speed Typing Challenge")
root.geometry("600x650")

tk.Label(root, text="Speed Typing Challenge", font=("Arial", 20, "bold")).pack(pady=10)

setting_frame = tk.Frame(root)
setting_frame.pack(pady=5)

tk.Label(setting_frame, text="設定回合數:").pack(side="left")
round_entry = tk.Entry(setting_frame, width=5)
round_entry.insert(0, "5")
round_entry.pack(side="left", padx=5)

diff_frame = tk.Frame(root)
diff_frame.pack(pady=10)

btn_normal = tk.Button(
    diff_frame, text="Normal", command=lambda: set_difficulty("Normal")
)
btn_normal.pack(side="left", padx=2)

btn_hard = tk.Button(diff_frame, text="Hard", command=lambda: set_difficulty("Hard"))
btn_hard.pack(side="left", padx=2)

btn_nightmare = tk.Button(
    diff_frame, text="Nightmare", command=lambda: set_difficulty("Nightmare")
)
btn_nightmare.pack(side="left", padx=2)

info_label = tk.Label(root, text="目前模式: Normal", fg="gray")
info_label.pack()

start_btn = tk.Button(
    root, text="Start Game", command=start_game, bg="#dddddd", width=15
)
start_btn.pack(pady=10)

round_info_label = tk.Label(root, text="Round: 0 / 0", font=("Arial", 12))
round_info_label.pack()

question_label = tk.Label(
    root, font=("Courier", 30, "bold"), fg="green", wraplength=500
)
question_label.pack(pady=20)

timer_label = tk.Label(root, text="Time: 0.0s", font=("Arial", 14))
timer_label.pack(pady=5)

answer_entry = tk.Entry(root, font=("Arial", 16))
answer_entry.pack(pady=5)
answer_entry.bind("<Return>", check_answer)
answer_entry.config(state="disabled")  # 遊戲還沒開始前先鎖定

result_label = tk.Label(root, text="", font=("Arial", 12))
result_label.pack(pady=10)

score_label = tk.Label(root, text="得分: 0", font=("Arial", 14, "bold"))
score_label.pack(pady=20)

root.mainloop()
