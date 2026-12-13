import csv
import json
import os
import random
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

class QuizTrainerApp:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Генератор тестов для самоподготовки")
        self.root.geometry("760x560")
        self.root.minsize(650, 480)
        self.root.configure(bg="#f4f6f9")

        self.all_questions = []
        self.current_pool = []
        self.wrong_questions = []
        self.current_index = 0
        self.score = 0
        self.answered_current = False
        self.start_time = 0.0

        self.selected_option = tk.IntVar(value=-1)
        self.option_buttons = []

        self._setup_styles()
        self._build_start_screen()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TFrame", background="#f4f6f9")
        style.configure("Card.TFrame", background="#ffffff", relief="flat")
        style.configure(
            "Title.TLabel",
            background="#f4f6f9",
            foreground="#1e293b",
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background="#f4f6f9",
            foreground="#64748b",
            font=("Segoe UI", 11),
        )
        style.configure(
            "Question.TLabel",
            background="#ffffff",
            foreground="#0f172a",
            font=("Segoe UI", 13, "bold"),
            wraplength=660,
        )
        style.configure(
            "Status.TLabel",
            background="#f4f6f9",
            foreground="#334155",
            font=("Segoe UI", 10, "bold"),
        )
        style.configure(
            "Primary.TButton",
            font=("Segoe UI", 11, "bold"),
            padding=(16, 10),
            background="#2563eb",
            foreground="#ffffff",
        )
        style.map("Primary.TButton", background=[("active", "#1d4ed8")])

        style.configure(
            "Secondary.TButton",
            font=("Segoe UI", 10),
            padding=(12, 8),
            background="#e2e8f0",
            foreground="#1e293b",
        )
        style.map("Secondary.TButton", background=[("active", "#cbd5e1")])

        style.configure(
            "Green.Horizontal.TProgressbar",
            troughcolor="#e2e8f0",
            background="#16a34a",
            thickness=10,
        )

    def _clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def _build_start_screen(self):
        self._clear_window()

        container = ttk.Frame(self.root, padding=30)
        container.pack(fill="both", expand=True)

        ttk.Label(
            container,
            text="Тренажёр для подготовки к экзаменам",
            style="Title.TLabel",
        ).pack(pady=(20, 8))

        ttk.Label(
            container,
            text="Загрузите файл с вопросами (.json или .csv), чтобы начать тренировку.\n"
                 "Вопросы и варианты ответов перемешиваются автоматически.",
            style="Subtitle.TLabel",
            justify="center",
        ).pack(pady=(0, 30))

        card = ttk.Frame(container, style="Card.TFrame", padding=25)
        card.pack(fill="x", padx=40)

        ttk.Button(
            card,
            text="📂 Загрузить файл с вопросами (JSON / CSV)",
            style="Primary.TButton",
            command=self.load_file,
        ).pack(fill="x", pady=(0, 12))

        ttk.Button(
            card,
            text="📝 Создать пример файла (ПДД / Билеты)",
            style="Secondary.TButton",
            command=self.create_sample_file,
        ).pack(fill="x", pady=(0, 12))

        self.shuffle_vars = tk.BooleanVar(value=True)
        chk = tk.Checkbutton(
            card,
            text="Перемешивать вопросы и варианты ответов",
            variable=self.shuffle_vars,
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            activebackground="#ffffff",
        )
        chk.pack(anchor="w", pady=(8, 0))

        info_text = (
            "Формат CSV: Вопрос; Вариант 1; Вариант 2; Вариант 3; Номер правильного (1-3)\n"
            "Формат JSON: список объектов с ключами 'question', 'options', 'answer'"
        )
        ttk.Label(
            container,
            text=info_text,
            style="Subtitle.TLabel",
            font=("Segoe UI", 9),
            justify="center",
        ).pack(side="bottom", pady=10)

    def create_sample_file(self):
        sample_data = [
            {
                "question": "Разрешён ли разворот на пешеходном переходе?",
                "options": [
                    "Запрещён в любом случае",
                    "Разрешён при отсутствии пешеходов",
                    "Разрешён только в тёмное время суток",
                    "Разрешён, если ширина дороги более 10 метров",
                ],
                "answer": "Запрещён в любом случае",
            },
            {
                "question": "Какая максимальная скорость движения в жилых зонах и на дворовых территориях?",
                "options": ["20 км/ч", "40 км/ч", "50 км/ч", "60 км/ч"],
                "answer": "20 км/ч",
            },
            {
                "question": "Что означает мигающий зелёный сигнал светофора?",
                "options": [
                    "Разрешает движение и информирует, что скоро включится запрещающий сигнал",
                    "Запрещает движение через перекрёсток",
                    "Светофор неисправен, перекрёсток нерегулируемый",
                ],
                "answer": "Разрешает движение и информирует, что скоро включится запрещающий сигнал",
            },
            {
                "question": "Какой тип данных в Python является неизменяемым (immutable)?",
                "options": ["Кортеж (tuple)", "Список (list)", "Словарь (dict)", "Множество (set)"],
                "answer": "Кортеж (tuple)",
            },
            {
                "question": "С какой минимальной остаточной глубиной рисунка протектора запрещена эксплуатация легкового автомобиля (летние шины)?",
                "options": ["1,6 мм", "2,0 мм", "4,0 мм", "0,8 мм"],
                "answer": "1,6 мм",
            },
        ]

        file_path = filedialog.asksaveasfilename(
            title="Сохранить пример вопросов",
            defaultextension=".json",
            initialfile="sample_questions.json",
            filetypes=[("JSON файлы", "*.json")],
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(sample_data, f, ensure_ascii=False, indent=4)
            messagebox.showinfo(
                "Готово",
                f"Пример файла успешно создан:\n{os.path.basename(file_path)}\n\nТеперь вы можете загрузить его.",
            )
        except OSError as e:
            messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить файл:\n{e}")

    def load_file(self):
        file_path = filedialog.askopenfilename(
            title="Выберите файл с вопросами",
            filetypes=[
                ("Поддерживаемые форматы", "*.json *.csv"),
                ("JSON файлы", "*.json"),
                ("CSV файлы", "*.csv"),
            ],
        )
        if not file_path:
            return

        try:
            ext = os.path.splitext(file_path)[1].lower()
            if ext == ".json":
                questions = self._parse_json(file_path)
            elif ext == ".csv":
                questions = self._parse_csv(file_path)
            else:
                raise ValueError("Неподдерживаемый формат файла. Используйте .json или .csv.")

            if not questions:
                raise ValueError("Файл не содержит ни одного корректного вопроса.")

            self.all_questions = questions
            self.start_quiz(self.all_questions)

        except Exception as e:
            messagebox.showerror("Ошибка загрузки файла", str(e))

    def _parse_json(self, path: str) -> list:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, list):
            raise ValueError("JSON должен содержать список вопросов [...].")

        parsed = []
        for idx, item in enumerate(data, start=1):
            if not isinstance(item, dict):
                raise ValueError(f"Элемент №{idx} не является словарём.")
            q_text = str(item.get("question", "")).strip()
            options = item.get("options", [])
            answer = str(item.get("answer", "")).strip()

            if not q_text or not isinstance(options, list) or len(options) < 2:
                raise ValueError(f"Ошибка в вопросе №{idx}: проверьте текст и варианты ответов.")

            clean_options = [str(opt).strip() for opt in options if str(opt).strip()]
            if answer not in clean_options:
                raise ValueError(
                    f"Ошибка в вопросе №{idx}: правильный ответ '{answer}' отсутствует среди вариантов."
                )

            parsed.append(
                {
                    "question": q_text,
                    "options": clean_options,
                    "answer": answer,
                }
            )
        return parsed

    def _parse_csv(self, path: str) -> list:
        parsed = []
        with open(path, "r", encoding="utf-8-sig") as f:
            sample = f.read(1024)
            f.seek(0)
            delimiter = ";" if sample.count(";") >= sample.count(",") else ","
            reader = csv.reader(f, delimiter=delimiter)

            for row_num, row in enumerate(reader, start=1):
                if not row or all(not cell.strip() for cell in row):
                    continue
                if len(row) < 4:
                    raise ValueError(
                        f"Строка {row_num} в CSV слишком короткая. Нужно минимум: Вопрос; Вариант1; Вариант2; Номер_ответа"
                    )

                q_text = row[0].strip()
                raw_options = [cell.strip() for cell in row[1:-1] if cell.strip()]
                correct_marker = row[-1].strip()

                if row_num == 1 and not correct_marker.isdigit() and correct_marker not in raw_options:
                    continue

                if len(raw_options) < 2:
                    raise ValueError(f"Строка {row_num}: должно быть минимум 2 варианта ответа.")

                if correct_marker.isdigit():
                    ans_idx = int(correct_marker) - 1
                    if not (0 <= ans_idx < len(raw_options)):
                        raise ValueError(
                            f"Строка {row_num}: номер правильного ответа ({correct_marker}) вне диапазона вариантов."
                        )
                    answer = raw_options[ans_idx]
                elif correct_marker in raw_options:
                    answer = correct_marker
                else:
                    raise ValueError(
                        f"Строка {row_num}: не удалось сопоставить правильный ответ '{correct_marker}'."
                    )

                parsed.append(
                    {
                        "question": q_text,
                        "options": raw_options,
                        "answer": answer,
                    }
                )
        return parsed

    def start_quiz(self, questions_source: list):
        self.current_pool = []
        for q in questions_source:
            opts = list(q["options"])
            if self.shuffle_vars.get():
                random.shuffle(opts)
            self.current_pool.append(
                {
                    "question": q["question"],
                    "options": opts,
                    "answer": q["answer"],
                }
            )

        if self.shuffle_vars.get():
            random.shuffle(self.current_pool)

        self.wrong_questions = []
        self.current_index = 0
        self.score = 0
        self.start_time = time.time()

        self._build_quiz_screen()
        self._render_question()

    def _build_quiz_screen(self):
        self._clear_window()

        main_frame = ttk.Frame(self.root, padding=25)
        main_frame.pack(fill="both", expand=True)

        top_bar = ttk.Frame(main_frame)
        top_bar.pack(fill="x", pady=(0, 8))

        self.lbl_progress = ttk.Label(top_bar, text="Вопрос 1 из 10", style="Status.TLabel")
        self.lbl_progress.pack(side="left")

        self.lbl_score = ttk.Label(top_bar, text="Правильно: 0", style="Status.TLabel")
        self.lbl_score.pack(side="right")

        self.progress_bar = ttk.Progressbar(
            main_frame,
            style="Green.Horizontal.TProgressbar",
            orient="horizontal",
            mode="determinate",
        )
        self.progress_bar.pack(fill="x", pady=(0, 20))

        self.q_card = ttk.Frame(main_frame, style="Card.TFrame", padding=25)
        self.q_card.pack(fill="both", expand=True)

        self.lbl_question = ttk.Label(self.q_card, text="", style="Question.TLabel")
        self.lbl_question.pack(anchor="w", pady=(0, 20))

        self.options_container = tk.Frame(self.q_card, bg="#ffffff")
        self.options_container.pack(fill="both", expand=True)

        self.lbl_feedback = tk.Label(
            self.q_card,
            text="",
            bg="#ffffff",
            font=("Segoe UI", 11, "bold"),
            wraplength=660,
            justify="left",
        )
        self.lbl_feedback.pack(anchor="w", pady=(15, 0))

        bottom_bar = ttk.Frame(main_frame)
        bottom_bar.pack(fill="x", pady=(20, 0))

        ttk.Button(
            bottom_bar,
            text="← В меню",
            style="Secondary.TButton",
            command=self._confirm_exit_to_menu,
        ).pack(side="left")

        self.btn_action = ttk.Button(
            bottom_bar,
            text="Ответить",
            style="Primary.TButton",
            command=self._handle_action_button,
        )
        self.btn_action.pack(side="right")

    def _render_question(self):
        self.answered_current = False
        self.selected_option.set(-1)
        self.lbl_feedback.config(text="")
        self.btn_action.config(text="Ответить")

        total = len(self.current_pool)
        q_data = self.current_pool[self.current_index]

        self.lbl_progress.config(text=f"Вопрос {self.current_index + 1} из {total}")
        self.lbl_score.config(text=f"Правильно: {self.score}")
        self.progress_bar["maximum"] = total
        self.progress_bar["value"] = self.current_index

        self.lbl_question.config(text=q_data["question"])

        for widget in self.options_container.winfo_children():
            widget.destroy()
        self.option_buttons.clear()

        for idx, opt_text in enumerate(q_data["options"]):
            rb = tk.Radiobutton(
                self.options_container,
                text=opt_text,
                variable=self.selected_option,
                value=idx,
                font=("Segoe UI", 11),
                bg="#ffffff",
                fg="#1e293b",
                activebackground="#f1f5f9",
                selectcolor="#e0e7ff",
                wraplength=630,
                justify="left",
                anchor="w",
                padx=10,
                pady=8,
                cursor="hand2",
            )
            rb.pack(fill="x", pady=4)
            self.option_buttons.append(rb)

    def _handle_action_button(self):
        if not self.answered_current:
            self._check_answer()
        else:
            self.current_index += 1
            if self.current_index < len(self.current_pool):
                self._render_question()
            else:
                self._build_result_screen()

    def _check_answer(self):
        chosen_idx = self.selected_option.get()
        if chosen_idx == -1:
            messagebox.showwarning("Внимание", "Пожалуйста, выберите один из вариантов ответа.")
            return

        self.answered_current = True
        q_data = self.current_pool[self.current_index]
        chosen_text = q_data["options"][chosen_idx]
        correct_text = q_data["answer"]

        for idx, rb in enumerate(self.option_buttons):
            rb.config(state="disabled")
            opt_val = q_data["options"][idx]
            if opt_val == correct_text:
                rb.config(bg="#dcfce7", disabledforeground="#166534")
            elif idx == chosen_idx and chosen_text != correct_text:
                rb.config(bg="#fee2e2", disabledforeground="#991b1b")

        if chosen_text == correct_text:
            self.score += 1
            self.lbl_score.config(text=f"Правильно: {self.score}")
            self.lbl_feedback.config(text="✔ Верно!", fg="#16a34a")
        else:
            self.wrong_questions.append(q_data)
            self.lbl_feedback.config(
                text=f"✘ Ошибка. Правильный ответ: {correct_text}",
                fg="#dc2626",
            )

        self.progress_bar["value"] = self.current_index + 1

        if self.current_index + 1 < len(self.current_pool):
            self.btn_action.config(text="Следующий вопрос →")
        else:
            self.btn_action.config(text="Завершить тест")

    def _confirm_exit_to_menu(self):
        if messagebox.askyesno("Выход", "Прервать текущий тест и вернуться в главное меню?"):
            self._build_start_screen()

    def _build_result_screen(self):
        self._clear_window()

        total = len(self.current_pool)
        percent = round((self.score / total) * 100, 1) if total else 0
        elapsed = int(time.time() - self.start_time)
        mins, secs = divmod(elapsed, 60)

        container = ttk.Frame(self.root, padding=30)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="Тест завершён!", style="Title.TLabel").pack(pady=(20, 10))

        card = ttk.Frame(container, style="Card.TFrame", padding=30)
        card.pack(fill="x", padx=50, pady=15)

        if percent >= 90:
            verdict = "Отличный результат! Материал усвоен."
            color = "#16a34a"
        elif percent >= 70:
            verdict = "Хороший результат, но есть над чем поработать."
            color = "#d97706"
        else:
            verdict = "Рекомендуется повторить материал и пройти тест ещё раз."
            color = "#dc2626"

        tk.Label(
            card,
            text=f"{percent}%",
            font=("Segoe UI", 36, "bold"),
            fg=color,
            bg="#ffffff",
        ).pack()

        tk.Label(
            card,
            text=verdict,
            font=("Segoe UI", 12, "bold"),
            fg="#1e293b",
            bg="#ffffff",
        ).pack(pady=(5, 20))

        stats_text = (
            f"Правильных ответов: {self.score} из {total}\n"
            f"Ошибок допущено: {len(self.wrong_questions)}\n"
            f"Затраченное время: {mins} мин {secs} сек"
        )
        tk.Label(
            card,
            text=stats_text,
            font=("Segoe UI", 11),
            fg="#475569",
            bg="#ffffff",
            justify="center",
        ).pack()

        btn_frame = ttk.Frame(container)
        btn_frame.pack(pady=20)

        if self.wrong_questions:
            ttk.Button(
                btn_frame,
                text=f"🔁 Работа над ошибками ({len(self.wrong_questions)})",
                style="Primary.TButton",
                command=lambda: self.start_quiz(self.wrong_questions),
            ).pack(fill="x", pady=6)

        ttk.Button(
            btn_frame,
            text="🔄 Пройти весь тест заново",
            style="Secondary.TButton",
            command=lambda: self.start_quiz(self.all_questions),
        ).pack(fill="x", pady=6)

        ttk.Button(
            btn_frame,
            text="📂 Загрузить другой файл",
            style="Secondary.TButton",
            command=self._build_start_screen,
        ).pack(fill="x", pady=6)


if __name__ == "__main__":
    root = tk.Tk()
    app = QuizTrainerApp(root)
    root.mainloop()