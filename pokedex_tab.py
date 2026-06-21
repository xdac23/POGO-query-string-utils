import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk


class PokedexTab:
    GENERATION_RANGES = [
        
        ("Gen I - Kanto", 1, 151),
        ("Gen II - Johto", 152, 251),
        ("Gen III - Hoenn", 252, 386),
        ("Gen IV - Sinnoh", 387, 493),
        ("Gen V - Unova", 494, 649),
        ("Gen VI - Kalos", 650, 721),
        ("Gen VII - Alola", 722, 809),
        ("Gen VIII - Galar/Hisui", 810, 905),
        ("Gen IX - Paldea", 906, 1025),
    ]

    GRID_COLUMNS = 18
    MIN_BUTTON_CELL_WIDTH = 50
    MAX_MODIFICATION_HISTORY = 300

    def __init__(self, tab_frame):
        self.tab_frame = tab_frame
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.sprites_dir = os.path.join(self.base_dir, "sprites")
        self.state_file = os.path.join(self.base_dir, "pokedex_state.json")
        self.backup_dir = os.path.join(self.base_dir, "backup")
        self.pokemon_data_file = os.path.join(self.base_dir, "pokemon_data.json")

        os.makedirs(self.backup_dir, exist_ok=True)

        self.sprite_cache = {}
        self.dex_buttons = {}
        self.generation_sections = []
        self.revealed_dex_numbers = set()
        self.excluded_dex_numbers = set()
        self.modifications = []
        self.last_modified = None
        self.last_layout_signature = None
        self.all_generations_var = tk.BooleanVar(value=True)
        self.generation_filter_vars = []
        self.generation_filter_checkbuttons = []
        self.include_evolutions_var = tk.BooleanVar(value=False)
        self.exclude_query_var = tk.StringVar(value="")
        self.query_output_var = tk.StringVar(value="")
        self.to_evolve_output_var = tk.StringVar(value="")
        self.query_status_var = tk.StringVar(value="Missing in query: 0")
        self.backup_status_var = tk.StringVar(value="")
        self.collapse_all_button = None
        self.save_backup_button = None
        self.tooltip_window = None
        self.tooltip_label = None
        self.to_evolve_frame = None
        self.suspend_exclude_query_trace = False
        self.pokemon_names, self.evolution_chain_by_dex = self.load_pokemon_metadata()

        self.unknown_sprite_image = self.get_sprite_image(0)
        self.exclude_sprite_image = self.get_named_sprite_image("egg.png", "__egg__")

        self.load_state()
        self.create_ui()
        self.ensure_state_file_exists()
        self.bind_global_mousewheel()

    def create_ui(self):
        main_container = ttk.Frame(self.tab_frame)
        main_container.pack(expand=True, fill="both", padx=5, pady=5)

        controls_frame = ttk.Frame(main_container)
        controls_frame.pack(fill="x", pady=(0, 4))

        self.collapse_all_button = ttk.Button(
            controls_frame,
            text="Collapse All Generations",
            command=self.toggle_all_generation_sections,
        )
        self.collapse_all_button.pack(side="left")

        self.save_backup_button = ttk.Button(
            controls_frame,
            text="Save State Backup",
            command=self.save_state_backup,
        )
        self.save_backup_button.pack(side="left", padx=(6, 0))

        backup_status_label = ttk.Label(controls_frame, textvariable=self.backup_status_var)
        backup_status_label.pack(side="left", padx=(10, 0))

        container = ttk.Frame(main_container)
        container.pack(expand=True, fill="both")

        canvas = tk.Canvas(container, highlightthickness=0)
        self.canvas = canvas
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scroll_frame = ttk.Frame(canvas)
        scroll_window = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")

        scroll_frame.bind("<Configure>", lambda event: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda event: self.on_canvas_configure(event, scroll_window))

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for generation_name, start_dex, end_dex in self.GENERATION_RANGES:
            total = end_dex - start_dex + 1
            found = sum(1 for dex in self.revealed_dex_numbers if start_dex <= dex <= end_dex)

            section_container = ttk.Frame(scroll_frame)
            section_container.pack(fill="x", padx=5, pady=5)

            header_frame = ttk.Frame(section_container)
            header_frame.pack(fill="x")

            title_var = tk.StringVar(
                value=self.format_generation_label(generation_name, start_dex, end_dex, found, total)
            )

            content_frame = ttk.Frame(section_container)
            content_frame.pack(fill="x", padx=8, pady=(4, 0))

            section = {
                "name": generation_name,
                "start": start_dex,
                "end": end_dex,
                "total": total,
                "container": section_container,
                "header_frame": header_frame,
                "content_frame": content_frame,
                "title_var": title_var,
                "dex_numbers": list(range(start_dex, end_dex + 1)),
                "collapsed": False,
            }

            toggle_button = ttk.Button(
                header_frame,
                text="▼",
                width=2,
                command=lambda s=section: self.toggle_generation_section(s),
            )
            toggle_button.pack(side="left", padx=(0, 4))

            title_label = ttk.Label(header_frame, textvariable=title_var, anchor="w")
            title_label.pack(side="left", fill="x", expand=True)
            title_label.bind("<Button-1>", lambda event, s=section: self.toggle_generation_section(s))

            section["toggle_button"] = toggle_button
            section["title_label"] = title_label
            self.generation_sections.append(section)

            for index, dex_number in enumerate(range(start_dex, end_dex + 1)):
                row = index // self.GRID_COLUMNS
                column = index % self.GRID_COLUMNS

                sprite = self.get_button_sprite(dex_number)

                button = tk.Button(
                    content_frame,
                    image=sprite,
                    text=str(dex_number),
                    compound=tk.BOTTOM,
                    font=("TkDefaultFont", 7),
                    command=lambda d=dex_number: self.toggle_pokemon_sprite(d),
                    relief=tk.FLAT,
                    borderwidth=1,
                )
                button.image = sprite
                button.grid(row=row, column=column, padx=1, pady=1)
                button.bind("<Enter>", lambda event, d=dex_number: self.show_pokemon_tooltip(event, d))
                button.bind("<Motion>", self.move_pokemon_tooltip)
                button.bind("<Leave>", lambda event: self.hide_pokemon_tooltip())
                self.dex_buttons[dex_number] = button

        self.tab_frame.after(10, self.reflow_generation_grids)
        self.tab_frame.after(10, self.update_scroll_region)
        self.create_missing_query_generator(main_container)
        self.generate_missing_query()
        self.refresh_collapse_all_button_text()

    def create_missing_query_generator(self, parent):
        query_frame = ttk.LabelFrame(parent, text="Missing Pokémon Query Generator")
        query_frame.pack(fill="x", pady=(6, 0))

        filter_frame = ttk.Frame(query_frame)
        filter_frame.pack(fill="x", padx=6, pady=(6, 4))

        all_checkbox = ttk.Checkbutton(
            filter_frame,
            text="All Generations",
            variable=self.all_generations_var,
            command=self.on_generation_filters_changed,
        )
        all_checkbox.grid(row=0, column=0, sticky="w", padx=(0, 8), pady=2)

        include_evolutions_checkbox = ttk.Checkbutton(
            filter_frame,
            text="Include evolutions",
            variable=self.include_evolutions_var,
            command=self.on_query_options_changed,
        )
        include_evolutions_checkbox.grid(row=0, column=1, sticky="w", padx=(0, 8), pady=2)

        exclude_label = ttk.Label(filter_frame, text="Exclude (comma):")
        exclude_label.grid(row=0, column=2, sticky="e", padx=(8, 4), pady=2)

        exclude_entry = ttk.Entry(filter_frame, textvariable=self.exclude_query_var, width=24)
        exclude_entry.grid(row=0, column=3, sticky="w", padx=(0, 8), pady=2)
        self.exclude_query_var.trace_add("write", self.on_exclude_query_changed)

        generation_checks_frame = ttk.Frame(filter_frame)
        generation_checks_frame.grid(row=1, column=0, sticky="w")

        for index, (generation_name, start_dex, end_dex) in enumerate(self.GENERATION_RANGES):
            generation_var = tk.BooleanVar(value=False)
            self.generation_filter_vars.append(generation_var)

            generation_checkbox = ttk.Checkbutton(
                generation_checks_frame,
                text=f"{generation_name} ({start_dex}-{end_dex})",
                variable=generation_var,
                command=self.on_generation_filters_changed,
            )
            generation_checkbox.grid(row=index // 3, column=index % 3, sticky="w", padx=(0, 12), pady=2)
            self.generation_filter_checkbuttons.append(generation_checkbox)

        output_frame = ttk.Frame(query_frame)
        output_frame.pack(fill="x", padx=6, pady=(2, 6))

        generate_button = ttk.Button(output_frame, text="Generate Missing Query", command=self.generate_missing_query)
        generate_button.grid(row=0, column=0, padx=(0, 6), pady=2)

        copy_button = ttk.Button(output_frame, text="Copy to Clipboard", command=self.copy_missing_query_to_clipboard)
        copy_button.grid(row=0, column=1, padx=(0, 6), pady=2)

        output_entry = ttk.Entry(output_frame, textvariable=self.query_output_var)
        output_entry.grid(row=0, column=2, sticky="ew", pady=2)

        output_frame.columnconfigure(2, weight=1)

        self.to_evolve_frame = ttk.Frame(query_frame)

        to_evolve_label = ttk.Label(self.to_evolve_frame, text="To evolve query:")
        to_evolve_label.grid(row=0, column=0, padx=(0, 6), pady=2, sticky="w")

        to_evolve_entry = ttk.Entry(self.to_evolve_frame, textvariable=self.to_evolve_output_var)
        to_evolve_entry.grid(row=0, column=1, sticky="ew", pady=2)

        self.to_evolve_frame.columnconfigure(1, weight=1)

        status_label = ttk.Label(query_frame, textvariable=self.query_status_var)
        status_label.pack(anchor="w", padx=8, pady=(0, 6))

        self.update_generation_filter_state()
        self.update_to_evolve_visibility()

    def update_generation_filter_state(self):
        all_enabled = self.all_generations_var.get()
        state = tk.DISABLED if all_enabled else tk.NORMAL

        for generation_checkbox in self.generation_filter_checkbuttons:
            generation_checkbox.configure(state=state)

    def on_generation_filters_changed(self):
        self.update_generation_filter_state()
        self.generate_missing_query()

    def on_query_options_changed(self):
        self.update_to_evolve_visibility()
        self.generate_missing_query()

    def on_exclude_query_changed(self, *args):
        if self.suspend_exclude_query_trace:
            return

        excluded_numbers = self.parse_excluded_dex_numbers_from_text(self.exclude_query_var.get().strip())
        state_changed = self.apply_excluded_dex_numbers(excluded_numbers)
        self.generate_missing_query()
        if state_changed:
            self.set_excluded_query_var()
            self.save_state()

    def update_to_evolve_visibility(self):
        if self.to_evolve_frame is None:
            return

        if self.include_evolutions_var.get():
            if not self.to_evolve_frame.winfo_manager():
                self.to_evolve_frame.pack(fill="x", padx=6, pady=(0, 4))
        else:
            self.to_evolve_output_var.set("")
            if self.to_evolve_frame.winfo_manager():
                self.to_evolve_frame.pack_forget()

    def get_selected_dex_numbers_for_query(self):
        selected_dex_numbers = set()

        if self.all_generations_var.get():
            for _, start_dex, end_dex in self.GENERATION_RANGES:
                selected_dex_numbers.update(range(start_dex, end_dex + 1))
            return selected_dex_numbers

        for index, generation_var in enumerate(self.generation_filter_vars):
            if generation_var.get():
                _, start_dex, end_dex = self.GENERATION_RANGES[index]
                selected_dex_numbers.update(range(start_dex, end_dex + 1))

        return selected_dex_numbers

    def get_missing_dex_numbers_for_query(self):
        selected_dex_numbers = self.get_selected_dex_numbers_for_query()
        if not selected_dex_numbers:
            return []

        return sorted(dex_number for dex_number in selected_dex_numbers if dex_number not in self.revealed_dex_numbers)

    def get_evolution_chain_up_to_target(self, dex_number):
        evolution_chain = self.evolution_chain_by_dex.get(dex_number)
        if not evolution_chain:
            return [dex_number]

        if dex_number in evolution_chain:
            target_index = evolution_chain.index(dex_number)
            return evolution_chain[:target_index + 1]

        return [dex_number]

    def generate_missing_query(self):
        selected_dex_numbers = self.get_selected_dex_numbers_for_query()
        if not selected_dex_numbers:
            self.query_output_var.set("")
            self.to_evolve_output_var.set("")
            self.query_status_var.set("Missing in query: 0 (select at least one generation)")
            return [], []

        excluded_numbers = set(self.excluded_dex_numbers)
        missing_dex_numbers = sorted(
            dex_number for dex_number in selected_dex_numbers if dex_number not in self.revealed_dex_numbers
        )
        missing_targets_for_query = [
            dex_number for dex_number in missing_dex_numbers if dex_number not in excluded_numbers
        ]

        main_query_numbers = list(missing_targets_for_query)
        to_evolve_numbers = []

        if self.include_evolutions_var.get():
            direct_catch_query = set()
            evolve_query = set()
            for dex_number in missing_targets_for_query:
                chain_to_target = self.get_evolution_chain_up_to_target(dex_number)
                if len(chain_to_target) > 1:
                    evolve_query.update(chain_to_target)
                else:
                    direct_catch_query.add(dex_number)

            main_query_numbers = sorted(direct_catch_query)
            to_evolve_numbers = sorted(evolve_query)

        if excluded_numbers:
            main_query_numbers = [dex for dex in main_query_numbers if dex not in excluded_numbers]
            to_evolve_numbers = [dex for dex in to_evolve_numbers if dex not in excluded_numbers]

        query_string = ",".join(str(dex_number) for dex_number in main_query_numbers)
        self.query_output_var.set(query_string)

        if self.include_evolutions_var.get():
            evolve_query_string = ",".join(str(dex_number) for dex_number in to_evolve_numbers)
            self.to_evolve_output_var.set(evolve_query_string)
            self.query_status_var.set(
                f"Missing in query: {len(main_query_numbers)} | To evolve: {len(to_evolve_numbers)}"
            )
        else:
            self.to_evolve_output_var.set("")
            self.query_status_var.set(f"Missing in query: {len(main_query_numbers)}")

        return main_query_numbers, to_evolve_numbers

    def copy_missing_query_to_clipboard(self):
        main_query_numbers, to_evolve_numbers = self.generate_missing_query()
        query_string = self.query_output_var.get()

        if not query_string:
            self.query_status_var.set("Missing in query: 0")
            return

        self.tab_frame.clipboard_clear()
        self.tab_frame.clipboard_append(query_string)
        self.tab_frame.update()
        if self.include_evolutions_var.get():
            self.query_status_var.set(
                f"Copied query. Missing in query: {len(main_query_numbers)} | To evolve: {len(to_evolve_numbers)}"
            )
        else:
            self.query_status_var.set(f"Copied query. Missing in query: {len(main_query_numbers)}")

    def on_canvas_configure(self, event, scroll_window):
        self.canvas.itemconfigure(scroll_window, width=event.width)
        self.reflow_generation_grids()
        self.update_scroll_region()

    def reflow_generation_grids(self):
        canvas_width = self.canvas.winfo_width()
        if canvas_width <= 1:
            return

        button_cell_width = self.get_button_cell_width()
        layout_signature = (canvas_width, button_cell_width)
        if layout_signature == self.last_layout_signature:
            return

        self.last_layout_signature = layout_signature
        for section in self.generation_sections:
            available_width = self.get_section_available_width(section)
            columns = max(1, available_width // button_cell_width)

            for index, dex_number in enumerate(section["dex_numbers"]):
                button = self.dex_buttons.get(dex_number)
                if button is None:
                    continue

                row = index // columns
                column = index % columns
                button.grid_configure(row=row, column=column)

    def get_button_cell_width(self):
        if not self.dex_buttons:
            return self.MIN_BUTTON_CELL_WIDTH

        sample_button = next(iter(self.dex_buttons.values()))
        sample_width = sample_button.winfo_reqwidth()
        return max(self.MIN_BUTTON_CELL_WIDTH, sample_width + 2)

    def get_section_available_width(self, section):
        section_width = section["content_frame"].winfo_width()
        if section_width > 1:
            return section_width

        fallback_width = self.canvas.winfo_width() - 30
        return max(1, fallback_width)

    def toggle_generation_section(self, section):
        self.set_generation_section_collapsed(section, not section["collapsed"])

    def set_generation_section_collapsed(self, section, collapsed):
        if collapsed:
            section["content_frame"].pack_forget()
            section["toggle_button"].config(text="►")
            section["collapsed"] = True
        else:
            section["content_frame"].pack(fill="x", padx=8, pady=(4, 0))
            section["toggle_button"].config(text="▼")
            section["collapsed"] = False

        self.refresh_collapse_all_button_text()
        self.tab_frame.after_idle(self.update_scroll_region)

    def toggle_all_generation_sections(self):
        should_collapse = any(not section["collapsed"] for section in self.generation_sections)
        for section in self.generation_sections:
            self.set_generation_section_collapsed(section, should_collapse)

    def refresh_collapse_all_button_text(self):
        if not self.collapse_all_button:
            return

        if self.generation_sections and all(section["collapsed"] for section in self.generation_sections):
            self.collapse_all_button.config(text="Expand All Generations")
        else:
            self.collapse_all_button.config(text="Collapse All Generations")

    def update_scroll_region(self):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def bind_global_mousewheel(self):
        self.canvas.bind_all("<MouseWheel>", self.on_mousewheel, add="+")
        self.canvas.bind_all("<Button-4>", self.on_mousewheel, add="+")
        self.canvas.bind_all("<Button-5>", self.on_mousewheel, add="+")

    def is_widget_in_pokedex(self, widget):
        current = widget
        while current is not None:
            if current == self.tab_frame:
                return True

            parent_name = current.winfo_parent()
            if not parent_name:
                return False

            try:
                current = current.nametowidget(parent_name)
            except Exception:
                return False

        return False

    def on_mousewheel(self, event):
        widget = self.tab_frame.winfo_containing(event.x_root, event.y_root)
        if widget is None or not self.is_widget_in_pokedex(widget):
            return

        if getattr(event, "num", None) == 4:
            self.canvas.yview_scroll(-1, "units")
        elif getattr(event, "num", None) == 5:
            self.canvas.yview_scroll(1, "units")
        else:
            delta = int(-1 * (event.delta / 120)) if event.delta else 0
            if delta != 0:
                self.canvas.yview_scroll(delta, "units")

    def load_pokemon_metadata(self):
        if not os.path.exists(self.pokemon_data_file):
            return {}, {}

        try:
            with open(self.pokemon_data_file, "r", encoding="utf-8") as data_handle:
                pokemon_data = json.load(data_handle)
        except (json.JSONDecodeError, OSError):
            return {}, {}

        names = {}
        name_to_dex = {}
        evolution_chains = {}

        for dex, data in pokemon_data.items():
            if not str(dex).isdigit():
                continue

            raw_name = data.get("name", "") if isinstance(data, dict) else ""
            display_name = raw_name.replace("-", " ").title() if raw_name else f"Pokemon {dex}"
            dex_number = int(dex)
            names[dex_number] = display_name

            if raw_name:
                name_to_dex[raw_name.lower()] = dex_number

        for dex, data in pokemon_data.items():
            if not str(dex).isdigit() or not isinstance(data, dict):
                continue

            dex_number = int(dex)
            evolution_path_names = data.get("evolution_path") or data.get("evolution_chain", [])
            chain_dex_numbers = []
            for evolution_name in evolution_path_names:
                evolution_dex = name_to_dex.get(str(evolution_name).lower())
                if evolution_dex is not None and evolution_dex not in chain_dex_numbers:
                    chain_dex_numbers.append(evolution_dex)

            if chain_dex_numbers:
                evolution_chains[dex_number] = chain_dex_numbers

        return names, evolution_chains

    def show_pokemon_tooltip(self, event, dex_number):
        pokemon_name = self.pokemon_names.get(dex_number, f"Pokemon {dex_number}")
        tooltip_text = f"#{dex_number} {pokemon_name}"

        if self.tooltip_window is None:
            self.tooltip_window = tk.Toplevel(self.tab_frame)
            self.tooltip_window.wm_overrideredirect(True)
            self.tooltip_window.attributes("-topmost", True)

            self.tooltip_label = ttk.Label(
                self.tooltip_window,
                text=tooltip_text,
                background="#ffffe0",
                relief="solid",
                borderwidth=1,
                padding=(6, 3),
            )
            self.tooltip_label.pack()
        else:
            self.tooltip_label.config(text=tooltip_text)

        self.move_pokemon_tooltip(event)

    def move_pokemon_tooltip(self, event):
        if self.tooltip_window is None:
            return

        x = event.x_root + 14
        y = event.y_root + 14
        self.tooltip_window.geometry(f"+{x}+{y}")

    def hide_pokemon_tooltip(self):
        if self.tooltip_window is not None:
            self.tooltip_window.destroy()
            self.tooltip_window = None
            self.tooltip_label = None

    def format_generation_label(self, generation_name, start_dex, end_dex, found, total):
        return f"{generation_name} ({start_dex}-{end_dex}) - Found {found} over {total}"

    def get_named_sprite_image(self, sprite_name, cache_key):
        if cache_key in self.sprite_cache:
            return self.sprite_cache[cache_key]

        sprite_path = os.path.join(self.sprites_dir, sprite_name)
        sprite_image = None
        if os.path.exists(sprite_path):
            sprite_image = self.load_sprite_image(sprite_path)

        if sprite_image is None:
            sprite_image = self.sprite_cache.get("__placeholder__")
            if sprite_image is None:
                sprite_image = self.create_placeholder_sprite()
                self.sprite_cache["__placeholder__"] = sprite_image

        self.sprite_cache[cache_key] = sprite_image
        return sprite_image

    def create_placeholder_sprite(self):
        sprite_image = tk.PhotoImage(width=48, height=48)
        sprite_image.put("#d9d9d9", to=(0, 0, 48, 48))
        sprite_image.put("#6b7280", to=(0, 0, 48, 2))
        sprite_image.put("#6b7280", to=(0, 46, 48, 48))
        sprite_image.put("#6b7280", to=(0, 0, 2, 48))
        sprite_image.put("#6b7280", to=(46, 0, 48, 48))
        return sprite_image

    def load_sprite_image(self, sprite_path):
        try:
            return tk.PhotoImage(file=sprite_path).subsample(2, 2)
        except tk.TclError:
            return None

    def get_sprite_image(self, dex_number):
        dex_key = str(dex_number)
        if dex_key in self.sprite_cache:
            return self.sprite_cache[dex_key]

        sprite_path = os.path.join(self.sprites_dir, f"{dex_key}.png")
        fallback_path = os.path.join(self.sprites_dir, "0.png")

        sprite_image = None
        if os.path.exists(sprite_path):
            sprite_image = self.load_sprite_image(sprite_path)

        if sprite_image is None and sprite_path != fallback_path and os.path.exists(fallback_path):
            sprite_image = self.load_sprite_image(fallback_path)

        if sprite_image is None:
            sprite_image = self.sprite_cache.get("__placeholder__")
            if sprite_image is None:
                sprite_image = self.create_placeholder_sprite()
                self.sprite_cache["__placeholder__"] = sprite_image

        self.sprite_cache[dex_key] = sprite_image
        return sprite_image

    def get_button_sprite(self, dex_number):
        if dex_number in self.revealed_dex_numbers:
            return self.get_sprite_image(dex_number)
        if dex_number in self.excluded_dex_numbers:
            return self.exclude_sprite_image
        return self.unknown_sprite_image

    def refresh_pokemon_button(self, dex_number):
        button = self.dex_buttons.get(dex_number)
        if button is None:
            return

        sprite = self.get_button_sprite(dex_number)
        button.config(image=sprite)
        button.image = sprite

    def format_excluded_query(self):
        return ",".join(str(dex_number) for dex_number in sorted(self.excluded_dex_numbers))

    def set_excluded_query_var(self):
        query_text = self.format_excluded_query()
        if self.exclude_query_var.get().strip() == query_text:
            return

        self.suspend_exclude_query_trace = True
        self.exclude_query_var.set(query_text)
        self.suspend_exclude_query_trace = False

    def parse_excluded_dex_numbers_from_text(self, raw_text):
        excluded_numbers = set()
        if not raw_text:
            return excluded_numbers

        for token in raw_text.split(","):
            value = token.strip()
            if value.isdigit():
                dex_number = int(value)
                if dex_number > 0:
                    excluded_numbers.add(dex_number)

        return excluded_numbers

    def apply_excluded_dex_numbers(self, excluded_numbers):
        normalized_numbers = {dex_number for dex_number in excluded_numbers if dex_number > 0}
        if normalized_numbers == self.excluded_dex_numbers:
            return False

        previous_excluded = set(self.excluded_dex_numbers)
        self.excluded_dex_numbers = normalized_numbers
        self.revealed_dex_numbers.difference_update(self.excluded_dex_numbers)

        changed_numbers = previous_excluded.symmetric_difference(self.excluded_dex_numbers)
        for dex_number in changed_numbers:
            self.refresh_pokemon_button(dex_number)

        for section in self.generation_sections:
            if changed_numbers.intersection(section["dex_numbers"]):
                self.refresh_generation_counter(section)

        return True

    def get_generation_section(self, dex_number):
        for section in self.generation_sections:
            if section["start"] <= dex_number <= section["end"]:
                return section
        return None

    def refresh_generation_counter(self, section):
        found = sum(1 for dex in self.revealed_dex_numbers if section["start"] <= dex <= section["end"])
        section["title_var"].set(
            self.format_generation_label(section["name"], section["start"], section["end"], found, section["total"])
        )

    def toggle_pokemon_sprite(self, dex_number):
        if dex_number in self.revealed_dex_numbers:
            self.revealed_dex_numbers.remove(dex_number)
            self.excluded_dex_numbers.add(dex_number)
            action = "exclude"
        elif dex_number in self.excluded_dex_numbers:
            self.excluded_dex_numbers.remove(dex_number)
            action = "reset"
        else:
            self.revealed_dex_numbers.add(dex_number)
            action = "reveal"

        self.revealed_dex_numbers.difference_update(self.excluded_dex_numbers)
        self.set_excluded_query_var()
        self.refresh_pokemon_button(dex_number)

        section = self.get_generation_section(dex_number)
        if section:
            self.refresh_generation_counter(section)

        self.save_state(action=action, dex_number=dex_number)
        self.generate_missing_query()

    def load_state(self):
        if not os.path.exists(self.state_file):
            return

        try:
            with open(self.state_file, "r", encoding="utf-8") as state_handle:
                state = json.load(state_handle)
        except (json.JSONDecodeError, OSError):
            return

        revealed = state.get("revealed", [])
        self.revealed_dex_numbers = {
            int(dex)
            for dex in revealed
            if str(dex).isdigit() and int(dex) > 0
        }

        excluded = state.get("excluded")
        if isinstance(excluded, list):
            self.excluded_dex_numbers = {
                int(dex)
                for dex in excluded
                if str(dex).isdigit() and int(dex) > 0
            }
        else:
            self.excluded_dex_numbers = self.parse_excluded_dex_numbers_from_text(
                state.get("exclude_query_values", "").strip()
            )

        self.revealed_dex_numbers.difference_update(self.excluded_dex_numbers)

        loaded_modifications = state.get("modifications", [])
        if isinstance(loaded_modifications, list):
            self.modifications = loaded_modifications[-self.MAX_MODIFICATION_HISTORY:]

        self.last_modified = state.get("last_modified")
        self.exclude_query_var.set(self.format_excluded_query())

    def ensure_state_file_exists(self):
        if os.path.exists(self.state_file):
            return

        state = self.build_state_payload()

        try:
            with open(self.state_file, "w", encoding="utf-8") as state_handle:
                json.dump(state, state_handle, indent=2)
        except OSError:
            pass

    def build_state_payload(self):
        return {
            "last_modified": self.last_modified,
            "revealed": sorted(self.revealed_dex_numbers),
            "excluded": sorted(self.excluded_dex_numbers),
            "modifications": self.modifications,
            "exclude_query_values": self.format_excluded_query(),
        }

    def save_state_backup(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = os.path.join(self.backup_dir, f"pokedex_state_{timestamp}.json")

        try:
            os.makedirs(self.backup_dir, exist_ok=True)
            with open(backup_file, "w", encoding="utf-8") as backup_handle:
                json.dump(self.build_state_payload(), backup_handle, indent=2)
        except OSError:
            self.backup_status_var.set("Backup failed")
            return

        self.backup_status_var.set(f"Backup saved: {os.path.basename(backup_file)}")

    def save_state(self, action=None, dex_number=None):
        timestamp = datetime.now().isoformat(timespec="seconds")
        if action and dex_number is not None:
            self.modifications.append(
                {
                    "timestamp": timestamp,
                    "action": action,
                    "dex": dex_number,
                }
            )
            self.modifications = self.modifications[-self.MAX_MODIFICATION_HISTORY:]
            self.last_modified = timestamp
        state = self.build_state_payload()

        try:
            with open(self.state_file, "w", encoding="utf-8") as state_handle:
                json.dump(state, state_handle, indent=2)
        except OSError:
            pass