import os
import sys
import time
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from ctypes import cdll, c_char_p, c_int, c_ulonglong

from csv_external_sort import sort_csv


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

gen_dll_path = os.path.join(BASE_DIR, "generate.dll")
sort_dll_path = os.path.join(BASE_DIR, "csv_external_sort.dll")

gen = cdll.LoadLibrary(gen_dll_path)
gen.generate_csv.argtypes = [c_char_p, c_ulonglong]
gen.generate_csv.restype = None

sort_lib = cdll.LoadLibrary(sort_dll_path)
sort_lib.sortCSV.argtypes = [c_char_p, c_char_p, c_int]
sort_lib.sortCSV.restype = c_int


class StyledButton:
    def __init__(self, parent, text, command, width=22, height=2, bg="#d8ecff"):
        self.default_bg = bg
        self.button = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 10, "bold"),
            bg=bg,
            fg="#1f2a44",
            activebackground="#bcdcff",
            activeforeground="#1f2a44",
            relief="flat",
            cursor="hand2",
            bd=0,
            width=width,
            height=height
        )

        self.button.bind("<Enter>", self.on_enter)
        self.button.bind("<Leave>", self.on_leave)

    def on_enter(self, event):
        self.button.config(bg="#bcdcff")

    def on_leave(self, event):
        self.button.config(bg=self.default_bg)

    def grid(self, *args, **kwargs):
        self.button.grid(*args, **kwargs)

    def pack(self, *args, **kwargs):
        self.button.pack(*args, **kwargs)

    def config(self, *args, **kwargs):
        self.button.config(*args, **kwargs)


class FilmSortGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Внешняя сортировка файлов - Фильмы")
        self.root.geometry("920x760")
        self.root.configure(bg="#f5f7fb")

        self.default_font = ("Segoe UI", 10)
        self.title_font = ("Segoe UI", 11, "bold")

        self.current_page = 0
        self.lines_per_page = 20

        self.input_file_path = tk.StringVar(value="films.csv")
        self.output_file_path = tk.StringVar(value="sorted_films.csv")
        self.sort_key = tk.StringVar(value="Название")
        self.file_size_var = tk.StringVar(value="1024")
        self.status_var = tk.StringVar(value="Готово к работе")

        self.create_widgets()
        self.root.after(200, self.show_file_preview)

    def styled_frame(self, parent, title):
        return tk.LabelFrame(
            parent,
            text=title,
            font=self.title_font,
            bg="#f5f7fb",
            fg="#2b3a55",
            padx=15,
            pady=15,
            bd=2
        )

    def styled_label(self, parent, text):
        return tk.Label(
            parent,
            text=text,
            font=self.default_font,
            bg="#f5f7fb",
            fg="#2b3a55"
        )

    def styled_entry(self, parent, variable=None, width=20):
        return tk.Entry(
            parent,
            textvariable=variable,
            width=width,
            font=self.default_font,
            relief="solid",
            bd=1,
            bg="white",
            fg="#1f1f1f"
        )

    def create_widgets(self):
        main_frame = tk.Frame(self.root, bg="#f5f7fb")
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)

        header = tk.Frame(main_frame, bg="#e9f2ff", bd=1, relief="solid")
        header.pack(fill="x", pady=(0, 10))

        tk.Label(
            header,
            text="Лабораторная работа 5.1",
            font=("Segoe UI", 13, "bold"),
            bg="#e9f2ff",
            fg="#23406a"
        ).pack(anchor="w", padx=12, pady=(10, 2))

        tk.Label(
            header,
            text="Внешняя сортировка большого CSV-файла с данными о фильмах",
            font=self.default_font,
            bg="#e9f2ff",
            fg="#23406a"
        ).pack(anchor="w", padx=12, pady=(0, 10))

        gen_frame = self.styled_frame(main_frame, "Генерация тестового файла")
        gen_frame.pack(fill="x", pady=8)

        self.styled_label(gen_frame, "Размер файла (МБ):").grid(row=0, column=0, sticky="w", padx=5)
        self.styled_entry(gen_frame, self.file_size_var, width=18).grid(row=0, column=1, padx=5)

        self.gen_btn = StyledButton(
            gen_frame,
            "Сгенерировать",
            self.generate_file,
            width=20,
            height=1,
            bg="#d9f0d2"
        )
        self.gen_btn.grid(row=0, column=2, padx=10)

        self.gen_progress_label = tk.Label(
            gen_frame,
            text="0%",
            font=self.default_font,
            bg="#f5f7fb",
            fg="#23406a",
            width=8
        )
        self.gen_progress_label.grid(row=0, column=3, padx=5)

        self.gen_time_label = tk.Label(
            gen_frame,
            text="",
            font=self.default_font,
            bg="#f5f7fb",
            fg="#2f7d32"
        )
        self.gen_time_label.grid(row=0, column=4, padx=5)

        file_frame = self.styled_frame(main_frame, "Выбор файлов")
        file_frame.pack(fill="x", pady=8)

        self.styled_label(file_frame, "Входной файл:").grid(row=0, column=0, sticky="w")
        self.styled_entry(file_frame, self.input_file_path, width=55).grid(row=0, column=1, padx=8)
        StyledButton(
            file_frame,
            "Обзор",
            self.select_input_file,
            width=12,
            height=1
        ).grid(row=0, column=2)

        self.styled_label(file_frame, "Выходной файл:").grid(row=1, column=0, sticky="w", pady=8)
        self.styled_entry(file_frame, self.output_file_path, width=55).grid(row=1, column=1, padx=8)
        StyledButton(
            file_frame,
            "Обзор",
            self.select_output_file,
            width=12,
            height=1
        ).grid(row=1, column=2)

        sort_frame = self.styled_frame(main_frame, "Параметры сортировки")
        sort_frame.pack(fill="x", pady=8)

        self.styled_label(sort_frame, "Поле сортировки:").grid(row=0, column=0, sticky="w")

        sort_keys = ["Название", "Жанр", "Год", "Рейтинг", "Режиссер", "Страна"]

        combo = tk.OptionMenu(sort_frame, self.sort_key, *sort_keys)
        combo.config(
            font=self.default_font,
            bg="#d8ecff",
            activebackground="#bcdcff",
            relief="flat",
            width=16,
            cursor="hand2"
        )
        combo["menu"].config(font=self.default_font)
        combo.grid(row=0, column=1, padx=10)

        self.sort_cpp_btn = StyledButton(
            sort_frame,
            "Сортировать (C++)",
            lambda: self.run_sort("cpp"),
            width=20,
            height=1,
            bg="#ffe3b8"
        )
        self.sort_cpp_btn.grid(row=0, column=2, padx=5)

        self.sort_python_btn = StyledButton(
            sort_frame,
            "Сортировать (Python)",
            lambda: self.run_sort("python"),
            width=20,
            height=1,
            bg="#ffd9d9"
        )
        self.sort_python_btn.grid(row=0, column=3, padx=5)

        status_frame = self.styled_frame(main_frame, "Состояние")
        status_frame.pack(fill="x", pady=8)

        tk.Label(
            status_frame,
            textvariable=self.status_var,
            font=self.default_font,
            bg="#f5f7fb",
            fg="#23406a",
            anchor="w",
            justify="left",
            wraplength=820
        ).pack(fill="x")

        view_frame = self.styled_frame(main_frame, "Просмотр файла")
        view_frame.pack(fill="both", expand=True, pady=8)

        self.text_area = scrolledtext.ScrolledText(
            view_frame,
            width=100,
            height=12,
            font=("Consolas", 10),
            bg="white",
            fg="#222222",
            insertbackground="#222222",
            relief="solid",
            bd=1,
            wrap=tk.NONE
        )
        self.text_area.pack(fill="both", expand=True, pady=(10, 15), padx=5)

        bottom_frame = tk.Frame(view_frame, bg="#f5f7fb")
        bottom_frame.pack(pady=(0, 10))

        StyledButton(bottom_frame, "<<", self.first_page, width=4, height=1).pack(side="left", padx=3)
        StyledButton(bottom_frame, "<", self.prev_page, width=4, height=1).pack(side="left", padx=3)

        self.page_label = tk.Label(
            bottom_frame,
            text="Строки: 1-20",
            font=self.default_font,
            bg="#f5f7fb",
            fg="#23406a"
        )
        self.page_label.pack(side="left", padx=10)

        StyledButton(bottom_frame, ">", self.next_page, width=4, height=1).pack(side="left", padx=3)
        StyledButton(bottom_frame, ">>", self.last_page, width=4, height=1).pack(side="left", padx=3)
    def format_time(self, seconds):
        if seconds < 60:
            return f"{seconds:.2f} сек"
        if seconds < 3600:
            minutes = int(seconds // 60)
            left = seconds % 60
            return f"{minutes} мин {left:.2f} сек"
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours} ч {minutes} мин"

    def resolve_path(self, filepath):
        if not filepath:
            return ""
        if os.path.isabs(filepath):
            return filepath
        return os.path.join(BASE_DIR, filepath)

    def get_existing_preview_file(self):
        output_file = self.resolve_path(self.output_file_path.get())
        input_file = self.resolve_path(self.input_file_path.get())

        if os.path.exists(output_file):
            return output_file

        if os.path.exists(input_file):
            return input_file

        return ""

    def select_input_file(self):
        filename = filedialog.askopenfilename(
            title="Выберите CSV файл",
            filetypes=[("CSV файлы", "*.csv"), ("Все файлы", "*.*")]
        )
        if filename:
            self.input_file_path.set(filename)
            self.show_file_preview()

    def select_output_file(self):
        filename = filedialog.asksaveasfilename(
            title="Сохранить файл как",
            defaultextension=".csv",
            filetypes=[("CSV файлы", "*.csv"), ("Все файлы", "*.*")]
        )
        if filename:
            self.output_file_path.set(filename)
            self.show_file_preview()

    def generate_file(self):
        threading.Thread(target=self._generate_process, daemon=True).start()

    def _generate_process(self):
        try:
            self.root.after(0, lambda: self.gen_btn.config(state=tk.DISABLED))
            self.root.after(0, lambda: self.gen_progress_label.config(text="0%"))
            self.root.after(0, lambda: self.gen_time_label.config(text=""))

            size_mb = int(self.file_size_var.get())
            output_file = self.resolve_path(self.input_file_path.get())

            if not output_file.lower().endswith(".csv"):
                output_file += ".csv"
                self.input_file_path.set(output_file)

            self.set_status("Идет генерация файла с фильмами...")
            start_time = time.time()
            target_bytes = size_mb * 1024 * 1024

            def run_dll():
                gen.generate_csv(
                    output_file.encode("mbcs" if sys.platform == "win32" else "utf-8"),
                    size_mb
                )

            dll_thread = threading.Thread(target=run_dll, daemon=True)
            dll_thread.start()

            while dll_thread.is_alive():
                try:
                    if os.path.exists(output_file):
                        current_size = os.path.getsize(output_file)
                        progress = min(100, int(current_size * 100 / target_bytes))
                        self.root.after(0, lambda p=progress: self.gen_progress_label.config(text=f"{p}%"))
                except Exception:
                    pass
                time.sleep(0.1)

            dll_thread.join()

            elapsed = time.time() - start_time
            self.root.after(0, lambda: self.gen_progress_label.config(text="100%"))
            self.root.after(0, lambda: self.gen_time_label.config(text=f"Время: {self.format_time(elapsed)}"))
            self.set_status("Генерация завершена")
            self.root.after(0, self.show_file_preview)
            messagebox.showinfo("Успех", f"Файл успешно создан\nВремя: {self.format_time(elapsed)}")
        except Exception as error:
            self.set_status("Ошибка во время генерации")
            messagebox.showerror("Ошибка", str(error))
        finally:
            self.root.after(0, lambda: self.gen_btn.config(state=tk.NORMAL))

    def run_sort(self, impl_type):
        threading.Thread(target=lambda: self._sort_process(impl_type), daemon=True).start()

    def _sort_process(self, impl_type):
        try:
            input_file = self.resolve_path(self.input_file_path.get())
            output_file = self.resolve_path(self.output_file_path.get())

            if not os.path.exists(input_file):
                messagebox.showerror("Ошибка", "Входной файл не найден")
                return

            key_map = {
                "Название": 0,
                "Жанр": 1,
                "Год": 2,
                "Рейтинг": 3,
                "Режиссер": 4,
                "Страна": 5
            }

            key_index = key_map[self.sort_key.get()]

            self.root.after(0, lambda: self.sort_cpp_btn.config(state=tk.DISABLED))
            self.root.after(0, lambda: self.sort_python_btn.config(state=tk.DISABLED))

            if impl_type == "python":
                self.set_status("Идет сортировка через Python...")
                stats = sort_csv(input_file, output_file, key_index)
                text = (
                    f"Python сортировка завершена. "
                    f"Разбиение: {self.format_time(stats['split_time'])}. "
                    f"Слияние: {self.format_time(stats['merge_time'])}. "
                    f"Всего: {self.format_time(stats['total_time'])}."
                )
            else:
                self.set_status("Идет сортировка через C++...")
                result = sort_lib.sortCSV(
                    input_file.encode("mbcs" if sys.platform == "win32" else "utf-8"),
                    output_file.encode("mbcs" if sys.platform == "win32" else "utf-8"),
                    key_index
                )

                if result != 0:
                    raise Exception("Ошибка C++ сортировки")

                text = "C++ сортировка завершена успешно"

            self.set_status(text)
            self.root.after(0, self.show_file_preview)
            messagebox.showinfo("Успех", text)
        except Exception as error:
            self.set_status("Ошибка во время сортировки")
            messagebox.showerror("Ошибка", str(error))
        finally:
            self.root.after(0, lambda: self.sort_cpp_btn.config(state=tk.NORMAL))
            self.root.after(0, lambda: self.sort_python_btn.config(state=tk.NORMAL))

    def load_page(self):
        filepath = self.get_existing_preview_file()

        if not filepath:
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, "Файл для просмотра пока не найден.")
            self.page_label.config(text="Строки: 0-0")
            return

        try:
            self.text_area.delete(1.0, tk.END)

            start = self.current_page * self.lines_per_page
            end = start + self.lines_per_page

            with open(filepath, "r", encoding="utf-8-sig") as file:
                for i, line in enumerate(file):
                    if i < start:
                        continue
                    if i >= end:
                        break
                    self.text_area.insert(tk.END, line)

            self.page_label.config(text=f"Строки: {start + 1}-{end}")
        except Exception as error:
            messagebox.showerror("Ошибка", str(error))

    def next_page(self):
        self.current_page += 1
        self.load_page()

    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.load_page()

    def count_lines(self, filepath):
        with open(filepath, "r", encoding="utf-8-sig") as file:
            return sum(1 for _ in file)

    def first_page(self):
        self.current_page = 0
        self.load_page()

    def last_page(self):
        filepath = self.get_existing_preview_file()

        if not filepath:
            return

        total = self.count_lines(filepath)
        pages = max(0, (total - 1) // self.lines_per_page)
        self.current_page = pages
        self.load_page()

    def show_file_preview(self):
        self.current_page = 0
        self.load_page()

    def set_status(self, text):
        self.root.after(0, lambda: self.status_var.set(text))


def main():
    root = tk.Tk()
    app = FilmSortGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
