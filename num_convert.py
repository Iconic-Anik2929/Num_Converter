import math
import tkinter as tk
from tkinter import ttk, messagebox
DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
def value_of_digit(ch):
    #Return the numeric value of a single character digit (0-9, A-Z).
    ch = ch.upper()
    idx = DIGITS.find(ch)
    if idx == -1:
        raise ValueError(f"Invalid digit '{ch}' for this base")
    return idx

def to_decimal(num_str, base):
#Convert a string number in `base` to a decimal integer,handling an optional fractional part (after a '.').
#Uses manual positional-weight summation (math.pow for the weights).
    num_str = num_str.strip()
    if not num_str:
        raise ValueError("Empty input")
    negative = num_str.startswith("-")
    if negative:
        num_str = num_str[1:]

    if "." in num_str:
        int_part, frac_part = num_str.split(".", 1)
    else:
        int_part, frac_part = num_str, ""

    if int_part == "" and frac_part == "":
        raise ValueError("Empty input")
    
    # Integer part: sum(digit * base^power)
    int_value = 0
    for i, ch in enumerate(reversed(int_part)):
        d = value_of_digit(ch)
        if d >= base:
            raise ValueError(f"Digit '{ch}' not valid in base {base}")
        int_value += d * int(math.pow(base, i))

    # Fractional part: sum(digit * base^-power)
    frac_value = 0.0
    for i, ch in enumerate(frac_part, start=1):
        d = value_of_digit(ch)
        if d >= base:
            raise ValueError(f"Digit '{ch}' not valid in base {base}")
        frac_value += d * math.pow(base, -i)

    result = int_value + frac_value
    return -result if negative else result


def from_decimal(value, base, frac_precision=10):
    """
    Convert a decimal number (int or float) to a string representation
    in `base`, using manual repeated division / multiplication.
    """
    if base < 2 or base > 36:
        raise ValueError("Base must be between 2 and 36")

    negative = value < 0
    value = abs(value)

    int_part = int(math.floor(value))
    frac_part = value - int_part

    # --- integer part: repeated division ---
    if int_part == 0:
        int_digits = "0"
    else:
        digits = []
        n = int_part
        while n > 0:
            digits.append(DIGITS[n % base])
            n = n // base
        int_digits = "".join(reversed(digits))

    # --- fractional part: repeated multiplication ---
    frac_digits = ""
    if frac_part > 0:
        f = frac_part
        for _ in range(frac_precision):
            f *= base
            digit = int(math.floor(f))
            frac_digits += DIGITS[digit]
            f -= digit
            if f <= 1e-12:
                break

    result = int_digits if not frac_digits else f"{int_digits}.{frac_digits}"
    return f"-{result}" if negative else result
#gui
BASE_NAMES = {2: "Binary",8: "Octal",10: "Decimal", 16: "Hexadecimal",}

THEMES = {
    "dark": {
        "bg": "#1e1e2e",
        "panel": "#2a2a3c",
        "fg": "#e8e8f0",
        "subfg": "#9a9ab0",
        "entry_bg": "#33334a",
        "accent": "#7aa2f7",
        "accent_fg": "#ffffff",
        "error": "#f7768e",
        "result_bg": "#26263a",
    },
    "light": {
        "bg": "#f4f4f8",
        "panel": "#ffffff",
        "fg": "#20202a",
        "subfg": "#5a5a6a",
        "entry_bg": "#eeeef3",
        "accent": "#3b5bdb",
        "accent_fg": "#ffffff",
        "error": "#c0392b",
        "result_bg": "#eef0fa",
    },
}
class ConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Number Base Converter")
        self.root.geometry("560x560")
        self.root.minsize(480, 520)

        self.theme_name = "dark"
        self.base_var = tk.StringVar(value="10")
        self.custom_base_var = tk.StringVar(value="")
        self.input_var = tk.StringVar()

        self.result_labels = {}   # base -> value Label widget
        self.result_frames = {}

        self._build_ui()
        self._apply_theme()
    # ---------------- UI construction ----------------
    def _build_ui(self):
        pad = 16

        self.outer = tk.Frame(self.root)
        self.outer.pack(fill="both", expand=True)

        # Header row: title + theme toggle
        self.header = tk.Frame(self.outer)
        self.header.pack(fill="x", padx=pad, pady=(pad, 8))

        self.title_label = tk.Label(
            self.header, text="Number Base Converter",
            font=("Helvetica", 18, "bold")
        )
        self.title_label.pack(side="left")

        self.theme_btn = tk.Button(
            self.header, text="☀ Light Mode", command=self.toggle_theme,
            relief="flat", cursor="hand2", padx=10, pady=4
        )
        self.theme_btn.pack(side="right")

        # Input panel
        self.input_panel = tk.Frame(self.outer)
        self.input_panel.pack(fill="x", padx=pad, pady=8)

        self.input_label = tk.Label(
            self.input_panel, text="Enter number:", font=("Helvetica", 11)
        )
        self.input_label.grid(row=0, column=0, sticky="w", pady=(0, 4))

        self.entry = tk.Entry(
            self.input_panel, textvariable=self.input_var,
            font=("Consolas", 14), relief="flat"
        )
        self.entry.grid(row=1, column=0, columnspan=2, sticky="ew", ipady=6)
        self.entry.bind("<Return>", lambda e: self.convert())

        self.input_panel.grid_columnconfigure(0, weight=1)

        # Base selection row
        self.base_row = tk.Frame(self.outer)
        self.base_row.pack(fill="x", padx=pad, pady=(4, 8))

        self.base_label = tk.Label(self.base_row, text="From base:")
        self.base_label.pack(side="left")

        self.base_combo = ttk.Combobox(
            self.base_row, textvariable=self.base_var, state="readonly",
            width=22,
            values=[
                "2  (Binary)", "8  (Octal)", "10  (Decimal)",
                "16  (Hexadecimal)", "Custom"
            ],
        )
        self.base_combo.current(2)
        self.base_combo.pack(side="left", padx=8)
        self.base_combo.bind("<<ComboboxSelected>>", self._on_base_select)

        self.custom_entry = tk.Entry(
            self.base_row, textvariable=self.custom_base_var, width=6,
            font=("Consolas", 11)
        )
        self.custom_entry.pack(side="left")
        self.custom_entry.pack_forget()  # hidden until "Custom" chosen

        # Buttons row
        self.btn_row = tk.Frame(self.outer)
        self.btn_row.pack(fill="x", padx=pad, pady=(0, 8))

        self.convert_btn = tk.Button(
            self.btn_row, text="Convert", command=self.convert,
            font=("Helvetica", 11, "bold"), relief="flat",
            cursor="hand2", padx=16, pady=6
        )
        self.convert_btn.pack(side="left")

        self.clear_btn = tk.Button(
            self.btn_row, text="Clear", command=self.clear,
            font=("Helvetica", 11), relief="flat",
            cursor="hand2", padx=16, pady=6
        )
        self.clear_btn.pack(side="left", padx=8)

        # Results panel
        self.results_panel = tk.Frame(self.outer)
        self.results_panel.pack(fill="both", expand=True, padx=pad, pady=(4, pad))

        self.results_title = tk.Label(
            self.results_panel, text="Results", font=("Helvetica", 12, "bold")
        )
        self.results_title.pack(anchor="w", pady=(0, 6))

        for base in (2, 8, 10, 16):
            self._make_result_row(base, BASE_NAMES[base])

        # Extra: custom-base output
        self.custom_out_frame = tk.Frame(self.results_panel)
        self.custom_out_frame.pack(fill="x", pady=4)
        self.custom_out_title = tk.Label(
            self.custom_out_frame, text="", font=("Consolas", 10, "bold"), width=14,
            anchor="w"
        )
        self.custom_out_title.pack(side="left")
        self.custom_out_value = tk.Label(
            self.custom_out_frame, text="", font=("Consolas", 13), anchor="w"
        )
        self.custom_out_value.pack(side="left", padx=10)

        self.status_label = tk.Label(self.outer, text="", font=("Helvetica", 10))
        self.status_label.pack(fill="x", padx=pad, pady=(0, 10))

    def _make_result_row(self, base, name):
        frame = tk.Frame(self.results_panel)
        frame.pack(fill="x", pady=4)

        title = tk.Label(
            frame, text=f"{name} (base {base})", font=("Consolas", 10, "bold"),
            width=20, anchor="w"
        )
        title.pack(side="left")

        value = tk.Label(frame, text="—", font=("Consolas", 13), anchor="w")
        value.pack(side="left", padx=10, fill="x", expand=True)

        self.result_frames[base] = (frame, title)
        self.result_labels[base] = value

    # ---------------- behaviour ----------------

    def _on_base_select(self, event=None):
        if self.base_combo.get() == "Custom":
            self.custom_entry.pack(side="left", padx=(6, 0))
        else:
            self.custom_entry.pack_forget()

    def _current_base(self):
        choice = self.base_combo.get()
        if choice.startswith("Custom"):
            txt = self.custom_base_var.get().strip()
            if not txt.isdigit() or not (2 <= int(txt) <= 36):
                raise ValueError("Custom base must be an integer between 2 and 36")
            return int(txt)
        return int(choice.split()[0])

    def convert(self):
        raw = self.input_var.get()
        try:
            base = self._current_base()
            decimal_value = to_decimal(raw, base)

            for b in (2, 8, 10, 16):
                if b == 10:
                    # show decimal cleanly (int if whole number)
                    if decimal_value == int(decimal_value):
                        text = str(int(decimal_value))
                    else:
                        text = f"{decimal_value:.10f}".rstrip("0").rstrip(".")
                else:
                    text = from_decimal(decimal_value, b)
                self.result_labels[b].config(text=text)

            if self.base_combo.get() == "Custom":
                custom_base = base
                self.custom_out_title.config(text=f"Base {custom_base}")
                self.custom_out_value.config(text=from_decimal(decimal_value, custom_base))
            else:
                self.custom_out_title.config(text="")
                self.custom_out_value.config(text="")

            self._set_status(f"Converted successfully  •  Decimal value = {decimal_value}", error=False)

        except ValueError as e:
            self._set_status(f"Error: {e}", error=True)
        except Exception as e:
            self._set_status(f"Unexpected error: {e}", error=True)

    def clear(self):
        self.input_var.set("")
        for b in (2, 8, 10, 16):
            self.result_labels[b].config(text="—")
        self.custom_out_title.config(text="")
        self.custom_out_value.config(text="")
        self.status_label.config(text="")
        self.entry.focus()

    def _set_status(self, text, error=False):
        theme = THEMES[self.theme_name]
        self.status_label.config(text=text, fg=theme["error"] if error else theme["subfg"])

    # ---------------- theming ----------------

    def toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        self._apply_theme()

    def _apply_theme(self):
        t = THEMES[self.theme_name]

        self.root.config(bg=t["bg"])
        self.outer.config(bg=t["bg"])
        self.header.config(bg=t["bg"])
        self.input_panel.config(bg=t["bg"])
        self.base_row.config(bg=t["bg"])
        self.btn_row.config(bg=t["bg"])
        self.results_panel.config(bg=t["bg"])
        self.custom_out_frame.config(bg=t["bg"])

        self.title_label.config(bg=t["bg"], fg=t["fg"])
        self.input_label.config(bg=t["bg"], fg=t["subfg"])
        self.base_label.config(bg=t["bg"], fg=t["subfg"])
        self.results_title.config(bg=t["bg"], fg=t["fg"])
        self.custom_out_title.config(bg=t["bg"], fg=t["accent"])
        self.custom_out_value.config(bg=t["bg"], fg=t["fg"])

        self.entry.config(
            bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"],
            highlightthickness=1, highlightbackground=t["accent"],
            highlightcolor=t["accent"]
        )
        self.custom_entry.config(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])

        self.convert_btn.config(bg=t["accent"], fg=t["accent_fg"],
                                 activebackground=t["accent"], activeforeground=t["accent_fg"])
        self.clear_btn.config(bg=t["panel"], fg=t["fg"],
                               activebackground=t["panel"], activeforeground=t["fg"])
        self.theme_btn.config(
            bg=t["panel"], fg=t["fg"],
            activebackground=t["panel"], activeforeground=t["fg"],
            text="☀ Light Mode" if self.theme_name == "dark" else "🌙 Dark Mode"
        )

        for base, (frame, title) in self.result_frames.items():
            frame.config(bg=t["result_bg"])
            title.config(bg=t["result_bg"], fg=t["accent"])
            self.result_labels[base].config(bg=t["result_bg"], fg=t["fg"])

        self.status_label.config(bg=t["bg"], fg=t["subfg"])

        # ttk combobox styling
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TCombobox",
            fieldbackground=t["entry_bg"], background=t["entry_bg"],
            foreground=t["fg"], arrowcolor=t["fg"]
        )

def main():
    root = tk.Tk()
    app = ConverterApp(root)
    root.mainloop()
if __name__ == "__main__":
    main()
