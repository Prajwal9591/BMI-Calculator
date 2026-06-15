import csv
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox
from tkinter import ttk

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from bmi_config import CATEGORY_COLORS, DEFAULT_RESULT_TEXT, DEFAULT_STATS_TEXT, IMPERIAL_UNITS, METRIC_UNITS, UNIT_OPTIONS
from bmi_database import delete_record, fetch_user_records, fetch_user_trend, save_record
from bmi_logic import calculate_bmi, get_category, get_health_tip, get_healthy_weight_range, validate_inputs
from bmi_utils import format_record_date


class BmiApp:
    """Tkinter BMI calculator application."""

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("BMI Calculator")
        self.root.geometry("1020x720")
        self.root.minsize(980, 680)

        self.unit_system = tk.StringVar(value=METRIC_UNITS)
        self._configure_styles()
        self._build_layout()
        self._bind_events()

    def run(self) -> None:
        self.root.mainloop()

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background="#f2f4f5")
        style.configure("TLabel", background="#f2f4f5", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"))
        style.configure("Small.TLabel", font=("Segoe UI", 9), foreground="#5d646b")
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

    def _build_layout(self) -> None:
        container = ttk.Frame(self.root, padding=18)
        container.pack(fill="both", expand=True)

        top_frame = ttk.Frame(container)
        top_frame.pack(fill="both", expand=True)

        left_frame = ttk.Frame(top_frame, width=360, padding=18)
        left_frame.pack(side="left", fill="y", expand=False)

        right_frame = ttk.Frame(top_frame, padding=18)
        right_frame.pack(side="right", fill="both", expand=True)

        self._build_input_panel(left_frame)
        self._build_graph_panel(right_frame)
        self._build_history_panel(container)

    def _build_input_panel(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="BMI Calculator", style="Header.TLabel").pack(anchor="w", pady=(0, 18))

        self.username_entry = self._add_entry(parent, "Username")

        ttk.Label(parent, text="Units").pack(anchor="w", pady=(0, 6))
        unit_picker = ttk.Combobox(parent, textvariable=self.unit_system, values=UNIT_OPTIONS, state="readonly")
        unit_picker.pack(anchor="w", fill="x", pady=(0, 12))
        unit_picker.bind("<<ComboboxSelected>>", lambda _event: self._update_unit_labels())

        self.weight_label = ttk.Label(parent, text="Weight (kg)")
        self.weight_label.pack(anchor="w", pady=(0, 6))
        self.weight_entry = ttk.Entry(parent, width=32)
        self.weight_entry.pack(anchor="w", fill="x", pady=(0, 12))

        self.height_label = ttk.Label(parent, text="Height (cm)")
        self.height_label.pack(anchor="w", pady=(0, 6))
        self.height_entry = ttk.Entry(parent, width=32)
        self.height_entry.pack(anchor="w", fill="x", pady=(0, 18))

        button_frame = ttk.Frame(parent)
        button_frame.pack(fill="x", pady=(0, 10))

        ttk.Button(button_frame, text="Calculate", command=self.process_bmi).pack(
            side="left", expand=True, fill="x", padx=(0, 6)
        )
        ttk.Button(button_frame, text="Clear", command=self.clear_inputs).pack(
            side="left", expand=True, fill="x", padx=(6, 0)
        )
        ttk.Button(parent, text="View Trends", command=self.plot_trends).pack(fill="x", pady=(0, 10))
        ttk.Button(parent, text="Refresh History", command=self.refresh_history).pack(fill="x", pady=(0, 18))

        self.result_label = tk.Label(
            parent,
            text=DEFAULT_RESULT_TEXT,
            bg="#ffffff",
            relief="solid",
            bd=1,
            font=("Segoe UI", 10),
            padx=12,
            pady=12,
            anchor="center",
            justify="center",
            wraplength=285,
        )
        self.result_label.pack(fill="both", expand=True)

    def _build_graph_panel(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="Trend Graph", style="Header.TLabel").pack(anchor="w", pady=(0, 14))
        self.graph_frame = ttk.Frame(parent, height=330, style="TFrame")
        self.graph_frame.pack(fill="both", expand=True)
        self.graph_frame.configure(relief="ridge")

        self.graph_placeholder = ttk.Label(
            self.graph_frame,
            text="Trend graph placeholder",
            font=("Segoe UI", 12),
            foreground="#6b6f73",
        )
        self.graph_placeholder.place(relx=0.5, rely=0.5, anchor="center")

    def _build_history_panel(self, parent: ttk.Frame) -> None:
        history_frame = ttk.Frame(parent, padding=(0, 14, 0, 0))
        history_frame.pack(fill="both", expand=False)

        header = ttk.Frame(history_frame)
        header.pack(fill="x", pady=(0, 8))
        ttk.Label(header, text="Saved History", style="Header.TLabel").pack(side="left")
        self.stats_label = ttk.Label(header, text=DEFAULT_STATS_TEXT, style="Small.TLabel")
        self.stats_label.pack(side="left", padx=(16, 0))

        actions = ttk.Frame(header)
        actions.pack(side="right")
        ttk.Button(actions, text="Export CSV", command=self.export_history).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Delete Selected", command=self.delete_selected_history).pack(side="left")

        columns = ("date", "weight", "height", "bmi", "category")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=7)
        headings = {
            "date": ("Date", 190),
            "weight": ("Weight kg", 110),
            "height": ("Height cm", 110),
            "bmi": ("BMI", 90),
            "category": ("Category", 130),
        }
        for column, (text, width) in headings.items():
            self.history_tree.heading(column, text=text)
            self.history_tree.column(column, width=width, anchor="center")
        self.history_tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(history_frame, orient="vertical", command=self.history_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.history_tree.configure(yscrollcommand=scrollbar.set)

    def _bind_events(self) -> None:
        self.username_entry.bind("<Return>", lambda _event: self.refresh_history())
        self.weight_entry.bind("<Return>", lambda _event: self.process_bmi())
        self.height_entry.bind("<Return>", lambda _event: self.process_bmi())

    def _add_entry(self, parent: ttk.Frame, label: str) -> ttk.Entry:
        ttk.Label(parent, text=label).pack(anchor="w", pady=(0, 6))
        entry = ttk.Entry(parent, width=32)
        entry.pack(anchor="w", fill="x", pady=(0, 12))
        return entry

    def _username(self) -> str:
        return self.username_entry.get().strip()

    def _update_unit_labels(self) -> None:
        if self.unit_system.get() == IMPERIAL_UNITS:
            self.weight_label.configure(text="Weight (lb)")
            self.height_label.configure(text="Height (in)")
        else:
            self.weight_label.configure(text="Weight (kg)")
            self.height_label.configure(text="Height (cm)")

    def process_bmi(self) -> None:
        username = self._username()
        error, weight, height = validate_inputs(
            username,
            self.weight_entry.get().strip(),
            self.height_entry.get().strip(),
            self.unit_system.get(),
        )
        if error:
            messagebox.showerror("Validation Error", error)
            return

        bmi_value = calculate_bmi(weight, height)
        category = get_category(bmi_value)
        healthy_min, healthy_max = get_healthy_weight_range(height)
        save_record(username, weight, height, bmi_value, category)

        result_text = (
            f"{username}, your BMI is {bmi_value:.2f} ({category}).\n\n"
            f"Healthy weight range for your height: {healthy_min:.1f} - {healthy_max:.1f} kg.\n\n"
            f"{get_health_tip(category)}"
        )
        self.result_label.configure(text=result_text, background=CATEGORY_COLORS.get(category, "#ffffff"))
        self.refresh_history()

    def refresh_history(self) -> None:
        for item_id in self.history_tree.get_children():
            self.history_tree.delete(item_id)

        username = self._username()
        if not username:
            self.stats_label.configure(text=DEFAULT_STATS_TEXT)
            return

        rows = fetch_user_records(username)
        if not rows:
            self.stats_label.configure(text="No saved records for this user yet.")
            return

        for record in rows:
            self.history_tree.insert(
                "",
                "end",
                iid=str(record.id),
                values=(
                    format_record_date(record.date),
                    f"{record.weight:.1f}",
                    f"{record.height:.1f}",
                    f"{record.bmi:.2f}",
                    record.category,
                ),
            )

        bmi_values = [record.bmi for record in rows]
        self.stats_label.configure(
            text=f"{len(rows)} record(s) | Latest BMI: {bmi_values[0]:.2f} | Average BMI: {sum(bmi_values) / len(bmi_values):.2f}"
        )

    def plot_trends(self) -> None:
        username = self._username()
        if not username:
            messagebox.showerror("Input Required", "Please enter a username to view trends.")
            return

        rows = fetch_user_trend(username)
        points = []
        for record_date, bmi in rows:
            try:
                points.append((datetime.fromisoformat(record_date), bmi))
            except ValueError:
                continue

        if not points:
            messagebox.showinfo("No history found", "No history found for this user.")
            return

        for child in self.graph_frame.winfo_children():
            child.destroy()
        self.graph_frame.configure(relief="ridge")

        dates, bmi_values = zip(*points)
        fig, ax = plt.subplots(figsize=(5, 3.4), dpi=100)
        ax.plot(dates, bmi_values, marker="o", linestyle="-", color="#2f82de", label="BMI")
        ax.axhline(18.5, color="#2ca02c", linestyle="--", linewidth=1, label="Normal lower")
        ax.axhline(24.9, color="#ff7f0e", linestyle="--", linewidth=1, label="Normal upper")
        ax.set_title(f"BMI Trends for {username}")
        ax.set_xlabel("Date")
        ax.set_ylabel("BMI")
        ax.grid(alpha=0.25)
        ax.legend(loc="upper left")

        fig.autofmt_xdate()
        canvas = FigureCanvasTkAgg(fig, master=self.graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)

    def export_history(self) -> None:
        username = self._username()
        if not username:
            messagebox.showerror("Input Required", "Please enter a username to export history.")
            return

        rows = fetch_user_records(username)
        if not rows:
            messagebox.showinfo("No history found", "No records available to export for this user.")
            return

        filename = filedialog.asksaveasfilename(
            title="Export BMI History",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"{username}_bmi_history.csv",
        )
        if not filename:
            return

        with open(filename, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(["Date", "Weight (kg)", "Height (cm)", "BMI", "Category"])
            for record in rows:
                writer.writerow(
                    [format_record_date(record.date), record.weight, record.height, record.bmi, record.category]
                )

        messagebox.showinfo("Export Complete", f"Saved history to:\n{filename}")

    def delete_selected_history(self) -> None:
        selected = self.history_tree.selection()
        if not selected:
            messagebox.showinfo("No record selected", "Select a history row to delete.")
            return

        if not messagebox.askyesno("Delete Record", "Delete the selected BMI record?"):
            return

        delete_record(int(selected[0]))
        self.refresh_history()
        self.plot_trends()

    def clear_inputs(self) -> None:
        self.weight_entry.delete(0, tk.END)
        self.height_entry.delete(0, tk.END)
        self.result_label.configure(text=DEFAULT_RESULT_TEXT, background="#ffffff")


def create_main_window() -> tk.Tk:
    app = BmiApp()
    return app.root
