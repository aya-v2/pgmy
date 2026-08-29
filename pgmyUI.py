#!/usr/bin/env python3
"""
PGMY - PostgreSQL to MySQL / MariaDB Schema Converter
Desktop GUI (Tkinter) - Zero external dependencies.
"""

import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from pgmy import convert_postgres_to_mysql


class PgToMysqlGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PGMY - PostgreSQL to MySQL / MariaDB Converter")
        self.geometry("960x680")
        self.minsize(750, 520)

        # Set Window Icon if exists
        icon_path = Path(__file__).parent / "img" / "icon.png"
        if icon_path.exists():
            try:
                self.icon_image = tk.PhotoImage(file=str(icon_path))
                self.iconphoto(False, self.icon_image)
            except Exception:
                pass

        # Theme & Styling
        self.style = ttk.Style(self)
        if "clam" in self.style.theme_names():
            self.style.theme_use("clam")

        self._build_ui()

    def _build_ui(self):
        # Header banner / toolbar
        top_frame = ttk.Frame(self, padding=(12, 10))
        top_frame.pack(fill=tk.X)

        # Action Buttons
        ttk.Button(top_frame, text="Open Postgres .sql", command=self.load_file).pack(side=tk.LEFT, padx=4)
        ttk.Button(top_frame, text="Save MySQL .sql", command=self.save_file).pack(side=tk.LEFT, padx=4)
        ttk.Button(top_frame, text="Convert Now", command=self.convert).pack(side=tk.LEFT, padx=4)
        ttk.Button(top_frame, text="Copy Output", command=self.copy_output).pack(side=tk.LEFT, padx=4)
        ttk.Button(top_frame, text="Clear All", command=self.clear_all).pack(side=tk.RIGHT, padx=4)

        # Split Pane for Editors
        paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

        # Left: PostgreSQL Input
        left_frame = ttk.LabelFrame(paned, text=" PostgreSQL Schema (Input) ", padding=6)
        self.input_text = tk.Text(
            left_frame,
            wrap=tk.NONE,
            font=("Consolas", 10),
            bg="#ffffff",
            fg="#0f172a",
            insertbackground="#2563eb",
            undo=True
        )
        in_scroll_y = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.input_text.yview)
        in_scroll_x = ttk.Scrollbar(left_frame, orient=tk.HORIZONTAL, command=self.input_text.xview)
        self.input_text.configure(yscrollcommand=in_scroll_y.set, xscrollcommand=in_scroll_x.set)
        
        in_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        in_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.input_text.pack(fill=tk.BOTH, expand=True)
        paned.add(left_frame, weight=1)

        # Right: MySQL Output
        right_frame = ttk.LabelFrame(paned, text=" MySQL / MariaDB Schema (Output) ", padding=6)
        self.output_text = tk.Text(
            right_frame,
            wrap=tk.NONE,
            font=("Consolas", 10),
            bg="#f8fafc",
            fg="#0f172a",
            insertbackground="#2563eb"
        )
        out_scroll_y = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.output_text.yview)
        out_scroll_x = ttk.Scrollbar(right_frame, orient=tk.HORIZONTAL, command=self.output_text.xview)
        self.output_text.configure(yscrollcommand=out_scroll_y.set, xscrollcommand=out_scroll_x.set)
        
        out_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        out_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.output_text.pack(fill=tk.BOTH, expand=True)
        paned.add(right_frame, weight=1)

        # Status Bar
        self.status_var = tk.StringVar(value="Ready. Open a .sql file or paste PostgreSQL DDL schema.")
        status_bar = ttk.Label(self, textvariable=self.status_var, relief=tk.SUNKEN, padding=(8, 4))
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    def load_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("SQL Files", "*.sql"), ("All Files", "*.*")])
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                self.input_text.delete("1.0", tk.END)
                self.input_text.insert(tk.END, content)
                self.status_var.set(f"Loaded: {Path(file_path).name} ({len(content)} characters)")
            except Exception as e:
                messagebox.showerror("Error", f"Could not read file:\n{e}")

    def convert(self):
        sql_input = self.input_text.get("1.0", tk.END).strip()
        if not sql_input:
            messagebox.showwarning("Empty Input", "Please enter or load some PostgreSQL SQL first.")
            return

        try:
            converted = convert_postgres_to_mysql(sql_input, "input.sql")
            self.output_text.delete("1.0", tk.END)
            self.output_text.insert(tk.END, converted)
            self.status_var.set(f"Conversion completed successfully! Generated {len(converted)} characters.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to convert:\n{e}")
            self.status_var.set("Conversion failed.")

    def save_file(self):
        output_content = self.output_text.get("1.0", tk.END).strip()
        if not output_content:
            messagebox.showwarning("Empty Output", "There is no converted SQL to save.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".sql",
            initialfile="pgmy_schema_mysql.sql",
            filetypes=[("SQL Files", "*.sql"), ("All Files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(output_content)
                self.status_var.set(f"Saved to: {Path(file_path).name}")
                messagebox.showinfo("Saved", f"File saved successfully:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file:\n{e}")

    def copy_output(self):
        output_content = self.output_text.get("1.0", tk.END).strip()
        if output_content:
            self.clipboard_clear()
            self.clipboard_append(output_content)
            self.status_var.set("Copied MySQL output to clipboard!")

    def clear_all(self):
        self.input_text.delete("1.0", tk.END)
        self.output_text.delete("1.0", tk.END)
        self.status_var.set("Cleared.")


if __name__ == "__main__":
    app = PgToMysqlGUI()
    app.mainloop()
