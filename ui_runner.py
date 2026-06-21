import tkinter as tk
from tkinter import ttk, messagebox
from pvp_ranking_fetcher import PVPRankingFetcher
from pokedex_tab import PokedexTab

class PVPUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Pokémon GO PVP Search Generator")

        self.fetcher = PVPRankingFetcher()

        # Create notebook for tabs
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.notebook = ttk.Notebook(root)
        self.notebook.grid(row=0, column=0, sticky="nsew")

        # Create Search tab
        self.search_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.search_tab, text="Search Generator")
        self.create_search_tab()

        # Create Utils tab
        self.utils_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.utils_tab, text="Utils")
        self.create_utils_tab()

        # Create Pokedex tab
        self.pokedex_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.pokedex_tab, text="Pokedex")
        self.pokedex_ui = PokedexTab(self.pokedex_tab)

    def create_search_tab(self):
        # League selection
        self.league_label = tk.Label(self.search_tab, text="Select League:")
        self.league_label.pack(anchor="w", padx=10, pady=5)

        self.league_var = tk.StringVar(value="great")
        self.league_selector = ttk.Combobox(self.search_tab, textvariable=self.league_var, state="readonly")
        self.league_selector["values"] = list(self.fetcher.leagues.keys()) + ["great+ultra", "all"]
        self.league_selector.pack(anchor="w", padx=10, pady=5)
        self.league_selector.bind("<<ComboboxSelected>>", self.update_suffix)

        # Top range selection
        self.top_range_label = tk.Label(self.search_tab, text="Specify Top Range:")
        self.top_range_label.pack(anchor="w", padx=10, pady=5)

        self.top_start_var = tk.IntVar(value=1)
        self.top_end_var = tk.IntVar(value=10)

        range_frame = tk.Frame(self.search_tab)
        range_frame.pack(anchor="w", padx=10, pady=5)
        tk.Label(range_frame, text="From:").pack(side=tk.LEFT)
        self.top_start_entry = tk.Spinbox(range_frame, from_=1, to=500, textvariable=self.top_start_var, width=5)
        self.top_start_entry.pack(side=tk.LEFT, padx=5)
        tk.Label(range_frame, text="To:").pack(side=tk.LEFT)
        self.top_end_entry = tk.Spinbox(range_frame, from_=1, to=500, textvariable=self.top_end_var, width=5)
        self.top_end_entry.pack(side=tk.LEFT, padx=5)

        # Combined mode selection (for great+ultra / all leagues)
        self.combined_mode_label = tk.Label(self.search_tab, text="Combined League Mode:")
        self.combined_mode_label.pack(anchor="w", padx=10, pady=(8, 0))

        self.combined_mode_var = tk.StringVar(value="fill")
        mode_frame = tk.Frame(self.search_tab)
        mode_frame.pack(anchor="w", padx=20, pady=(0, 5))
        tk.Radiobutton(
            mode_frame, text="Fill to range  (always returns exactly the requested count)",
            variable=self.combined_mode_var, value="fill"
        ).pack(anchor="w")
        tk.Radiobutton(
            mode_frame, text="Union of ranges  (top N per league, deduplicate, return all)",
            variable=self.combined_mode_var, value="union"
        ).pack(anchor="w")

        # Search by names checkbox
        self.by_names_var = tk.BooleanVar(value=False)
        self.by_names_checkbox = tk.Checkbutton(self.search_tab, text="Search by Names (+ prefix)", variable=self.by_names_var)
        self.by_names_checkbox.pack(anchor="w", padx=10, pady=5)

        # Custom suffix entry
        self.suffix_label = tk.Label(self.search_tab, text="Custom Suffix:")
        self.suffix_label.pack(anchor="w", padx=10, pady=5)

        self.suffix_var = tk.StringVar(value="&0-2attack&3-4defense&3-4hp&cp0-1500")
        self.suffix_entry = tk.Entry(self.search_tab, textvariable=self.suffix_var, width=20)
        self.suffix_entry.pack(anchor="w", padx=10, pady=5)

        # Generate button
        self.generate_button = tk.Button(self.search_tab, text="Generate Search String", command=self.generate_search_string)
        self.generate_button.pack(anchor="center", pady=10)

        # Output field
        self.output_label = tk.Label(self.search_tab, text="Search String:")
        self.output_label.pack(anchor="w", padx=10, pady=5)

        self.output_field = tk.Entry(self.search_tab, width=50)
        self.output_field.pack(anchor="w", padx=10, pady=5)

        # Copy to clipboard button
        self.copy_button = tk.Button(self.search_tab, text="Copy to Clipboard", command=self.copy_to_clipboard)
        self.copy_button.pack(anchor="center", pady=5)

        # Confirmation label
        self.confirmation_label = tk.Label(self.search_tab, text="", fg="green")
        self.confirmation_label.pack(anchor="center", pady=5)

        # Pokémon count label
        self.count_label = tk.Label(self.search_tab, text="", fg="blue")
        self.count_label.pack(anchor="center", pady=5)

    def create_utils_tab(self):
        # Number-to-name translator
        self.translator_label = tk.Label(self.utils_tab, text="Number-to-Name Translator:")
        self.translator_label.pack(pady=5)

        self.translator_input = tk.Entry(self.utils_tab, width=50)
        self.translator_input.pack(pady=5)
        self.translator_input.insert(0, "Enter Pokémon numbers separated by commas")

        self.translate_button = tk.Button(self.utils_tab, text="Translate", command=self.translate_numbers_to_names)
        self.translate_button.pack(pady=5)

        self.translator_output = tk.Text(self.utils_tab, height=10, width=50)
        self.translator_output.pack(pady=5)

        # Names-to-numbers translator
        self.name_to_number_label = tk.Label(self.utils_tab, text="Name-to-Number Translator:")
        self.name_to_number_label.pack(pady=5)

        self.name_to_number_input = tk.Entry(self.utils_tab, width=50)
        self.name_to_number_input.pack(pady=5)
        self.name_to_number_input.insert(0, "Enter Pokémon names separated by commas")

        self.name_to_number_button = tk.Button(self.utils_tab, text="Translate Names to Numbers", command=self.translate_names_to_numbers)
        self.name_to_number_button.pack(pady=5)

        self.name_to_number_output = tk.Text(self.utils_tab, height=10, width=50)
        self.name_to_number_output.pack(pady=5)

        # --- Trade Calculator ---
        ttk.Separator(self.utils_tab, orient="horizontal").pack(fill="x", padx=10, pady=10)
        tk.Label(self.utils_tab, text="3-Device Trade Optimizer:", font=("TkDefaultFont", 10, "bold")).pack(anchor="w", padx=10)
        tk.Label(
            self.utils_tab,
            text="Enter how many Pokémon each device has available to trade.",
            fg="gray"
        ).pack(anchor="w", padx=10)

        trade_input_frame = tk.Frame(self.utils_tab)
        trade_input_frame.pack(anchor="w", padx=10, pady=5)
        for i, attr in enumerate(["trade_d1_var", "trade_d2_var", "trade_d3_var"]):
            setattr(self, attr, tk.IntVar(value=0))
            tk.Label(trade_input_frame, text=f"Device {i+1}:").grid(row=0, column=i*2, padx=(10 if i else 0, 2))
            tk.Spinbox(trade_input_frame, from_=0, to=9999, textvariable=getattr(self, attr), width=6).grid(row=0, column=i*2+1, padx=(0, 10))

        tk.Button(self.utils_tab, text="Calculate Optimal Trades", command=self.calculate_trades).pack(pady=5)

        self.trade_output = tk.Text(self.utils_tab, height=8, width=60, state="disabled")
        self.trade_output.pack(padx=10, pady=5)

    def calculate_trades(self):
        n = [self.trade_d1_var.get(), self.trade_d2_var.get(), self.trade_d3_var.get()]
        # Sort descending, keeping track of original device index (1-based)
        order = sorted(range(3), key=lambda i: -n[i])
        A, B, C = n[order[0]], n[order[1]], n[order[2]]
        dA, dB, dC = order[0]+1, order[1]+1, order[2]+1

        if A >= B + C:
            xAB, xAC, xBC = B, C, 0
        else:
            xBC = (B + C - A) // 2
            xAB = B - xBC
            xAC = A - xAB  # ensures xAB + xAC == A exactly

        total = xAB + xAC + xBC

        # Map back to original device pair labels
        pairs = {
            (dA, dB): xAB,
            (dA, dC): xAC,
            (dB, dC): xBC,
        }
        # Normalise keys so smaller index first
        result = {}
        for (a, b), v in pairs.items():
            result[(min(a,b), max(a,b))] = v

        lines = [
            f"Optimal total trades: {total}",
            "",
            f"  Device {result.get((1,2), result.get((2,1),0))!r}"  # will be replaced below
        ]
        lines = [
            f"Optimal total trades: {total}",
            "",
            f"  Device 1 ↔ Device 2 : {result.get((1,2), 0)} trades",
            f"  Device 1 ↔ Device 3 : {result.get((1,3), 0)} trades",
            f"  Device 2 ↔ Device 3 : {result.get((2,3), 0)} trades",
            "",
            "After trading:",
            f"  Device 1 used: {result.get((1,2),0) + result.get((1,3),0)} / {n[0]}",
            f"  Device 2 used: {result.get((1,2),0) + result.get((2,3),0)} / {n[1]}",
            f"  Device 3 used: {result.get((1,3),0) + result.get((2,3),0)} / {n[2]}",
        ]

        self.trade_output.config(state="normal")
        self.trade_output.delete("1.0", tk.END)
        self.trade_output.insert(tk.END, "\n".join(lines))
        self.trade_output.config(state="disabled")

    def translate_numbers_to_names(self):
        input_text = self.translator_input.get()
        try:
            numbers = [int(num.strip()) for num in input_text.split(",")]
            names = [self.fetcher.evolution_data[str(num)]["name"].replace(" ", "") for num in numbers if str(num) in self.fetcher.evolution_data]
            self.translator_output.delete("1.0", tk.END)
            self.translator_output.insert(tk.END, ",".join(names))
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input or number not found: {e}")

    def translate_names_to_numbers(self):
        input_text = self.name_to_number_input.get()
        try:
            names = [name.strip().lower() for name in input_text.split(",")]
            numbers = [dex for dex, data in self.fetcher.evolution_data.items() if data["name"].lower().replace(" ", "") in names]
            self.name_to_number_output.delete("1.0", tk.END)
            self.name_to_number_output.insert(tk.END, ",".join(numbers))
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input or name not found: {e}")

    def update_suffix(self, event=None):
        league = self.league_var.get()
        if league == "great":
            self.suffix_var.set("&0-2attack&3-4defense&3-4hp&cp0-1500")
        elif league == "ultra" or league == "great+ultra":
            self.suffix_var.set("&0-2attack&3-4defense&3-4hp&cp0-2500")
        elif league == "master":
            self.suffix_var.set("&3-4attack&3-4defense&3-4hp")
        elif league == "all":
            self.suffix_var.set("&0-2attack&3-4defense&3-4hp&cp0-4000")

    def generate_search_string(self):
        league = self.league_var.get()
        top_start = self.top_start_var.get()
        top_end = self.top_end_var.get()
        by_names = self.by_names_var.get()
        suffix = self.suffix_var.get()
        combined_mode = self.combined_mode_var.get()  # "fill" or "union"

        try:
            if league == "great+ultra":
                if combined_mode == "union":
                    # Union mode: take top N from each, deduplicate, return all unique
                    top_great = self.fetcher.get_top_pokemon("great", top_end, start=top_start)
                    top_ultra = self.fetcher.get_top_pokemon("ultra", top_end, start=top_start)
                    combined = {p['Pokemon']: p for p in top_great + top_ultra}
                    top_pokemon = list(combined.values())
                    self.count_label.config(
                        text=f"Pokémon found: Great - {len(top_great)}, Ultra - {len(top_ultra)}, Combined (union) - {len(top_pokemon)}"
                    )
                else:
                    # Fill mode: keep fetching until we have exactly the requested count
                    top_great = self.fetcher.get_top_pokemon("great", top_end, start=top_start)
                    top_ultra = self.fetcher.get_top_pokemon("ultra", top_end, start=top_start)
                    combined = {p['Pokemon']: p for p in top_great + top_ultra}
                    top_pokemon = list(combined.values())
                    target = top_end - top_start + 1
                    extra_end = top_end
                    while len(top_pokemon) < target:
                        missing = target - len(top_pokemon)
                        extra_end += missing
                        add_great = self.fetcher.get_top_pokemon("great", extra_end, start=top_start)
                        add_ultra = self.fetcher.get_top_pokemon("ultra", extra_end, start=top_start)
                        for p in add_great + add_ultra:
                            combined[p['Pokemon']] = p
                        top_pokemon = list(combined.values())
                        if extra_end > extra_end + 200:  # safety valve
                            break
                    top_pokemon = top_pokemon[:target]
                    self.count_label.config(
                        text=f"Pokémon found: Great - {len(top_great)}, Ultra - {len(top_ultra)}, Combined (fill) - {len(top_pokemon)}"
                    )

            elif league == "all":
                if combined_mode == "union":
                    top_great = self.fetcher.get_top_pokemon("great", top_end, start=top_start)
                    top_ultra = self.fetcher.get_top_pokemon("ultra", top_end, start=top_start)
                    top_master = self.fetcher.get_top_pokemon("master", top_end, start=top_start)
                    combined = {p['Pokemon']: p for p in top_great + top_ultra + top_master}
                    top_pokemon = list(combined.values())
                    self.count_label.config(
                        text=f"Pokémon found: Great - {len(top_great)}, Ultra - {len(top_ultra)}, Master - {len(top_master)}, Combined (union) - {len(top_pokemon)}"
                    )
                else:
                    top_great = self.fetcher.get_top_pokemon("great", top_end, start=top_start)
                    top_ultra = self.fetcher.get_top_pokemon("ultra", top_end, start=top_start)
                    top_master = self.fetcher.get_top_pokemon("master", top_end, start=top_start)
                    combined = {p['Pokemon']: p for p in top_great + top_ultra + top_master}
                    top_pokemon = list(combined.values())
                    target = top_end - top_start + 1
                    extra_end = top_end
                    while len(top_pokemon) < target:
                        missing = target - len(top_pokemon)
                        extra_end += missing
                        add_great = self.fetcher.get_top_pokemon("great", extra_end, start=top_start)
                        add_ultra = self.fetcher.get_top_pokemon("ultra", extra_end, start=top_start)
                        add_master = self.fetcher.get_top_pokemon("master", extra_end, start=top_start)
                        for p in add_great + add_ultra + add_master:
                            combined[p['Pokemon']] = p
                        top_pokemon = list(combined.values())
                        if extra_end > extra_end + 200:
                            break
                    top_pokemon = top_pokemon[:target]
                    self.count_label.config(
                        text=f"Pokémon found: Great - {len(top_great)}, Ultra - {len(top_ultra)}, Master - {len(top_master)}, Combined (fill) - {len(top_pokemon)}"
                    )

            else:
                top_pokemon = self.fetcher.get_top_pokemon(league, top_end, start=top_start)
                self.count_label.config(text=f"Pokémon found: {len(top_pokemon)}")

            search_string = self.fetcher.generate_search_string_from_list(top_pokemon, by_names)
            search_string += suffix

            self.output_field.delete(0, tk.END)
            self.output_field.insert(0, search_string)
        except Exception as e:
            self.confirmation_label.config(text=f"Error: {str(e)}", fg="red")

    def copy_to_clipboard(self):
        search_string = self.output_field.get()
        if search_string:
            self.root.clipboard_clear()
            self.root.clipboard_append(search_string)
            self.root.update()  # Keep the clipboard content
            self.confirmation_label.config(text="Search string copied to clipboard!", fg="green")
        else:
            self.confirmation_label.config(text="No search string to copy!", fg="red")

if __name__ == "__main__":
    root = tk.Tk()
    app = PVPUI(root)
    root.mainloop()