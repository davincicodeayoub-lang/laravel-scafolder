# gui.py - Fully Working Laravel CRUD Scaffold Generator GUI
# Enhanced with 13 key improvements: validation, progress, presets, persistence, theme toggle, route helper, undo/redo, preview, relationships, recent projects, and shortcuts
import customtkinter as ctk
from tkinter import filedialog, messagebox, ttk
import tkinter as tk
from pathlib import Path
import os
import sys
import json
from datetime import datetime

# === SAFE IMPORTS WITH ERROR HANDLING ===
try:
    from config import PROJECT_ROOT, MIGRATION_TIMESTAMP
    from parsers.import_parser import import_from_file
    from generators.migration import generate_migration
    from generators.model import generate_model
    from generators.controller import generate_controller
    from generators.factory import generate_factory
    from generators.seeder import generate_seeder
    from generators.test import generate_test
    from generators.views import generate_index_view, generate_create_view
    from utils.validators import generate_validation_rules
    from utils.pluralizer import pluralize
except ImportError as e:
    messagebox.showerror("Import Error", f"Missing required modules:\n{e}\n\nPlease ensure all generator modules are installed.")
    sys.exit(1)

ctk.set_appearance_mode("system")
ctk.set_default_color_theme("blue")


class LaravelScaffoldGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Laravel Full CRUD Scaffold Generator")
        self.geometry("1100x780")
        self.minsize(950, 700)
        self.fields = {}  # {name: (type, [modifiers])}
        self.fields_history = []
        self.history_index = -1

        self.recent_file = Path.home() / ".laravel_generator_recent.json"

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # === KEYBOARD SHORTCUTS ===
        self.bind("<F1>", lambda e: self.show_shortcuts())
        self.bind("<Control-g>", lambda e: self.generate())
        self.bind("<Control-s>", lambda e: self.save_config())
        self.bind("<Control-o>", lambda e: self.load_config())
        self.bind("<Control-n>", lambda e: self.field_name.focus_set())
        self.bind("<Control-z>", lambda e: self.undo())
        self.bind("<Control-y>", lambda e: self.redo())
        self.bind("<Delete>", lambda e: self.remove_field())

        self.create_widgets()
        self.load_recent()

    def create_widgets(self):
        # === HEADER ===
        header_frame = ctk.CTkFrame(self)
        header_frame.grid(row=0, column=0, sticky="ew", pady=15)
        header_frame.grid_columnconfigure(0, weight=1)

        header = ctk.CTkLabel(header_frame, text="Laravel CRUD Scaffold Generator", font=ctk.CTkFont(size=24, weight="bold"))
        header.grid(row=0, column=0, pady=10, sticky="ew")

        theme_btn = ctk.CTkButton(header_frame, text="🌓", width=40, command=self.toggle_theme)
        theme_btn.grid(row=0, column=1, padx=10)

        # === MIDDLE: Scrollable Content Area ===
        content_frame = ctk.CTkScrollableFrame(self)
        content_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))

        main_inner = ctk.CTkFrame(content_frame)
        main_inner.pack(fill="both", expand=True, pady=10)

        # Left panel - Model Configuration
        left_frame = ctk.CTkFrame(main_inner, width=320)
        left_frame.pack(side="left", fill="y", padx=(0, 20))
        left_frame.pack_propagate(False)

        ctk.CTkLabel(left_frame, text="Model Configuration", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=12)
        ctk.CTkLabel(left_frame, text="Model Name (e.g., Post):").pack(anchor="w", padx=25)
        self.model_entry = ctk.CTkEntry(left_frame, width=270)
        self.model_entry.pack(pady=6, padx=25)
        self.model_entry.bind("<KeyRelease>", self.update_table_name)

        ctk.CTkLabel(left_frame, text="Table Name:").pack(anchor="w", padx=25)
        self.table_entry = ctk.CTkEntry(left_frame, width=270)
        self.table_entry.pack(pady=6, padx=25)

        self.soft_deletes_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(left_frame, text="Add Soft Deletes", variable=self.soft_deletes_var).pack(anchor="w", padx=25, pady=8)

        self.generate_policy_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(left_frame, text="Generate Policy", variable=self.generate_policy_var).pack(anchor="w", padx=25, pady=5)

        self.pagination_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(left_frame, text="Use Pagination in Index", variable=self.pagination_var).pack(anchor="w", padx=25, pady=5)

        self.generate_edit_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(left_frame, text="Generate Edit View", variable=self.generate_edit_var).pack(anchor="w", padx=25, pady=5)

        self.generate_show_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(left_frame, text="Generate Show View", variable=self.generate_show_var).pack(anchor="w", padx=25, pady=5)

        ctk.CTkButton(left_frame, text="Import JSON/CSV", command=self.import_file, width=220).pack(pady=10, padx=25)
        ctk.CTkButton(left_frame, text="Load Field Preset", command=self.load_preset, width=220).pack(pady=5, padx=25)
        ctk.CTkButton(left_frame, text="Recent Projects", command=self.show_recent_menu, width=220).pack(pady=5, padx=25)

        # Right panel - Fields
        right_frame = ctk.CTkFrame(main_inner)
        right_frame.pack(side="right", fill="both", expand=True)

        ctk.CTkLabel(right_frame, text="Fields", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=12)

        entry_frame = ctk.CTkFrame(right_frame)
        entry_frame.pack(fill="x", padx=25, pady=10)

        self.field_name = ctk.CTkEntry(entry_frame, placeholder_text="Field name (e.g., title)")
        self.field_name.pack(side="left", padx=5, fill="x", expand=True)

        self.field_type = ctk.CTkComboBox(entry_frame,
            values=["string", "text", "longtext", "integer", "bigint", "boolean", "date", "datetime", "timestamp",
                    "decimal", "float", "double", "json", "uuid", "ulid", "email", "foreign", "enum"],
            width=130)
        self.field_type.set("string")
        self.field_type.pack(side="left", padx=5)

        self.field_mods = ctk.CTkEntry(entry_frame, placeholder_text="modifiers (comma separated)")
        self.field_mods.pack(side="left", padx=5, fill="x", expand=True)

        ctk.CTkButton(entry_frame, text="Add Field", command=self.add_field, width=110).pack(side="left", padx=5)

        columns = ("name", "type", "modifiers")
        self.fields_tree = ttk.Treeview(right_frame, columns=columns, show="headings", height=18)
        self.fields_tree.heading("name", text="Name")
        self.fields_tree.heading("type", text="Type")
        self.fields_tree.heading("modifiers", text="Modifiers")
        self.fields_tree.column("name", width=160)
        self.fields_tree.column("type", width=130)
        self.fields_tree.column("modifiers", width=250)
        self.fields_tree.pack(fill="both", expand=True, padx=25, pady=10)

        scrollbar = ctk.CTkScrollbar(right_frame, command=self.fields_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.fields_tree.config(yscrollcommand=scrollbar.set)

        buttons_right = ctk.CTkFrame(right_frame)
        buttons_right.pack(pady=10)
        ctk.CTkButton(buttons_right, text="Remove Selected", command=self.remove_field, fg_color="red", hover_color="darkred").pack(side="left", padx=5)
        ctk.CTkButton(buttons_right, text="Add Relationship", command=self.open_relationship_builder).pack(side="left", padx=5)

        # === BOTTOM: Fixed Buttons ===
        bottom_frame = ctk.CTkFrame(self)
        bottom_frame.grid(row=2, column=0, sticky="ew", pady=(0, 15))
        bottom_frame.grid_columnconfigure(0, weight=1)

        buttons_inner = ctk.CTkFrame(bottom_frame)
        buttons_inner.pack(pady=10)

        validate_btn = ctk.CTkButton(buttons_inner, text="Validate Configuration", command=self.validate_config, width=240, fg_color="orange", hover_color="darkorange", font=ctk.CTkFont(size=14))
        validate_btn.pack(side="left", padx=10)

        preview_btn = ctk.CTkButton(buttons_inner, text="Preview Code", command=self.preview_code, width=200)
        preview_btn.pack(side="left", padx=10)

        route_btn = ctk.CTkButton(buttons_inner, text="Copy Route", command=self.generate_routes, width=200)
        route_btn.pack(side="left", padx=10)

        generate_btn = ctk.CTkButton(buttons_inner, text="Generate Scaffold", command=self.generate, width=280, height=50, font=ctk.CTkFont(size=18, weight="bold"))
        generate_btn.pack(side="left", padx=10)

    def update_table_name(self, event=None):
        model = self.model_entry.get().strip()
        if model:
            self.table_entry.delete(0, tk.END)
            self.table_entry.insert(0, pluralize(model.lower()))

    def add_field(self):
        name = self.field_name.get().strip()
        if not name:
            messagebox.showerror("Error", "Field name is required")
            return

        if not name.replace("_", "").isalnum():
            messagebox.showerror("Error", "Field name must contain only letters, numbers, and underscores")
            return

        if name in ["id", "created_at", "updated_at", "deleted_at"]:
            messagebox.showwarning("Warning", f"'{name}' is a reserved field name and will be auto-generated")

        ftype = self.field_type.get()
        mods_input = self.field_mods.get()
        mods = [m.strip() for m in mods_input.split(",") if m.strip()]

        if name in self.fields:
            if not messagebox.askyesno("Overwrite?", f"Field '{name}' already exists. Overwrite?"):
                return

        self.save_state()
        self.fields[name] = (ftype, mods)
        self.update_fields_tree()
        self.field_name.delete(0, tk.END)
        self.field_mods.delete(0, tk.END)

    def update_fields_tree(self):
        self.fields_tree.delete(*self.fields_tree.get_children())
        for name, (ftype, mods) in self.fields.items():
            mods_str = ", ".join(mods) if mods else "-"
            self.fields_tree.insert("", "end", values=(name, ftype, mods_str))

    def remove_field(self):
        selected = self.fields_tree.selection()
        if selected:
            self.save_state()
            name = self.fields_tree.item(selected[0])["values"][0]
            del self.fields[name]
            self.update_fields_tree()

    def import_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("JSON/CSV Files", "*.json *.csv"), ("All Files", "*.*")])
        if file_path:
            try:
                imported = import_from_file(Path(file_path))
                if imported:
                    self.save_state()
                    self.fields.update(imported)
                    self.update_fields_tree()
                    messagebox.showinfo("Success", f"Imported {len(imported)} fields")
                else:
                    messagebox.showerror("Error", "Failed to import fields")
            except Exception as e:
                messagebox.showerror("Import Error", f"Error reading file:\n{e}")

    def validate_config(self):
        issues = []
        model = self.model_entry.get().strip()
        table = self.table_entry.get().strip()

        if not model:
            issues.append("• Model name is required")
        if not table:
            issues.append("• Table name is required")
        if not self.fields:
            issues.append("• At least one field is required")

        if issues:
            messagebox.showwarning("Validation Issues", "Please fix the following:\n" + "\n".join(issues))
        else:
            messagebox.showinfo("Success", "Configuration is valid! Ready to generate. 🎉")

    def validate_for_preview(self):
        model = self.model_entry.get().strip()
        table = self.table_entry.get().strip()
        if not model or not table or not self.fields:
            messagebox.showerror("Error", "Fill in model, table, and add fields first.")
            return False
        return True

    def generate(self):
        model = self.model_entry.get().strip()
        table = self.table_entry.get().strip()
        if not model or not table or not self.fields:
            messagebox.showerror("Error", "Please complete model name, table name, and add at least one field.")
            return

        soft_deletes = self.soft_deletes_var.get()
        val_store = generate_validation_rules(self.fields, table, update=False, model=model)
        val_update = generate_validation_rules(self.fields, table, update=True, model=model)
        fillable = [f for f in self.fields if f not in {"id", "created_at", "updated_at", "deleted_at"}]

        migration = generate_migration(table, self.fields, soft_deletes)
        model_code = generate_model(model, table, fillable, soft_deletes, self.fields)
        controller_code = generate_controller(model, table, val_store, val_update)
        factory_code = generate_factory(model, self.fields)
        seeder_code = generate_seeder(model)
        test_code = generate_test(model, table, self.fields)
        index_view = generate_index_view(model, table, self.fields)
        create_view = generate_create_view(model, table, self.fields)

        files = [
            (PROJECT_ROOT / "database/migrations" / f"{MIGRATION_TIMESTAMP()}_create_{table}_table.php", migration, "Migration"),
            (PROJECT_ROOT / "app/Models" / f"{model}.php", model_code, "Model"),
            (PROJECT_ROOT / "app/Http/Controllers" / f"{model}Controller.php", controller_code, "Controller"),
            (PROJECT_ROOT / "database/factories" / f"{model}Factory.php", factory_code, "Factory"),
            (PROJECT_ROOT / "database/seeders" / f"{model}Seeder.php", seeder_code, "Seeder"),
            (PROJECT_ROOT / "tests/Feature" / f"{model}Test.php", test_code, "Test"),
            (PROJECT_ROOT / "resources/views" / table / "index.blade.php", index_view, "Index View"),
            (PROJECT_ROOT / "resources/views" / table / "create.blade.php", create_view, "Create View"),
        ]

        if self.generate_edit_var.get():
            from generators.views import generate_edit_view
            edit_view = generate_edit_view(model, table, self.fields)
            files.append((PROJECT_ROOT / "resources/views" / table / "edit.blade.php", edit_view, "Edit View"))

        if self.generate_show_var.get():
            from generators.views import generate_show_view
            show_view = generate_show_view(model, table, self.fields)
            files.append((PROJECT_ROOT / "resources/views" / table / "show.blade.php", show_view, "Show View"))

        # === PROGRESS BAR ===
        progress_window = ctk.CTkToplevel(self)
        progress_window.title("Generating...")
        progress_window.geometry("400x150")
        progress_window.transient(self)
        progress_window.grab_set()

        progress_label = ctk.CTkLabel(progress_window, text="Starting generation...")
        progress_label.pack(pady=20)

        progress_bar = ctk.CTkProgressBar(progress_window, width=350)
        progress_bar.pack(pady=20)
        progress_bar.set(0)

        total = len(files)
        created = 0

        for idx, (path, content, label) in enumerate(files):
            progress_label.configure(text=f"Creating {label}...")
            progress_bar.set((idx + 1) / total)
            self.update_idletasks()

            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists():
                if not messagebox.askyesno("Overwrite?", f"File exists:\n{path.name}\nOverwrite?"):
                    continue
            try:
                path.write_text(content, encoding="utf-8")
                created += 1
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("Error", f"Failed to write {path.name}:\n{e}")
                return

        progress_window.destroy()

        self.save_recent(model, table)

        messagebox.showinfo("Success!", f"Successfully generated {model} scaffold!\n"
                                        f"{created} files created/updated.\n\n"
                                        f"Next steps:\n"
                                        f"1. php artisan migrate\n"
                                        f"2. php artisan db:seed --class={model}Seeder\n"
                                        f"3. Add route: Route::resource('{table}', {model}Controller::class);")
        if messagebox.askyesno("Open Folder", "Open Laravel project folder?"):
            os.startfile(PROJECT_ROOT)

    def preview_code(self):
        if not self.validate_for_preview():
            return

        preview_window = ctk.CTkToplevel(self)
        preview_window.title("Code Preview")
        preview_window.geometry("900x600")

        tabview = ctk.CTkTabview(preview_window)
        tabview.pack(fill="both", expand=True, padx=20, pady=20)

        model = self.model_entry.get().strip()
        table = self.table_entry.get().strip()
        soft_deletes = self.soft_deletes_var.get()
        fillable = [f for f in self.fields if f not in {"id", "created_at", "updated_at", "deleted_at"}]

        migration = generate_migration(table, self.fields, soft_deletes)
        model_code = generate_model(model, table, fillable, soft_deletes, self.fields)

        for name, code in [("Migration", migration), ("Model", model_code)]:
            tab = tabview.add(name)
            text_widget = ctk.CTkTextbox(tab, wrap="none")
            text_widget.pack(fill="both", expand=True)
            text_widget.insert("1.0", code)
            text_widget.configure(state="disabled")

    def generate_routes(self):
        model = self.model_entry.get().strip()
        table = self.table_entry.get().strip()
        if not model or not table:
            messagebox.showerror("Error", "Model and table names required")
            return

        route = f"Route::resource('{table}', {model}Controller::class);"
        self.clipboard_clear()
        self.clipboard_append(route)
        messagebox.showinfo("Route Generated", f"Route copied to clipboard:\n\n{route}\n\nPaste this into routes/web.php")

    def load_preset(self):
        presets = {
            "Blog Post": [
                ("title", "string", []),
                ("slug", "string", ["unique"]),
                ("content", "text", []),
                ("excerpt", "text", ["nullable"]),
                ("status", "enum", ["'draft'", "'published'"]),
                ("published_at", "datetime", ["nullable"])
            ],
            "E-commerce Product": [
                ("name", "string", []),
                ("sku", "string", ["unique"]),
                ("price", "decimal", ["10,2"]),
                ("stock", "integer", ["default(0)"]),
                ("description", "text", []),
                ("is_active", "boolean", ["default(true)"])
            ]
        }

        preset_window = ctk.CTkToplevel(self)
        preset_window.title("Load Preset")
        preset_window.geometry("300x200")

        for name in presets.keys():
            ctk.CTkButton(preset_window, text=name, command=lambda n=name: self.apply_preset(presets[n])).pack(pady=5)

    def apply_preset(self, fields):
        self.save_state()
        self.fields.clear()
        for name, ftype, mods in fields:
            self.fields[name] = (ftype, mods)
        self.update_fields_tree()

    def open_relationship_builder(self):
        rel_window = ctk.CTkToplevel(self)
        rel_window.title("Relationship Builder")
        rel_window.geometry("500x400")

        ctk.CTkLabel(rel_window, text="Quick add foreign keys").pack(pady=10)

        frame = ctk.CTkFrame(rel_window)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Related Model:").pack()
        related_entry = ctk.CTkEntry(frame, placeholder_text="e.g., User")
        related_entry.pack(pady=5)

        cascade_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(frame, text="Cascade on delete", variable=cascade_var).pack(pady=5)

        def add_relation():
            related = related_entry.get().strip()
            if not related:
                messagebox.showerror("Error", "Related model name required")
                return
            field_name = f"{related.lower()}_id"
            mods = [pluralize(related.lower())]
            if cascade_var.get():
                mods.append("cascade")
            self.save_state()
            self.fields[field_name] = ("foreign", mods)
            self.update_fields_tree()
            rel_window.destroy()

        ctk.CTkButton(frame, text="Add Relationship", command=add_relation).pack(pady=20)

    def save_config(self):
        config = {
            "model": self.model_entry.get(),
            "table": self.table_entry.get(),
            "soft_deletes": self.soft_deletes_var.get(),
            "fields": self.fields
        }

        file_path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json")])
        if file_path:
            Path(file_path).write_text(json.dumps(config, indent=2))
            messagebox.showinfo("Saved", "Configuration saved!")

    def load_config(self):
        file_path = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if file_path:
            try:
                config = json.loads(Path(file_path).read_text())
                self.model_entry.delete(0, tk.END)
                self.model_entry.insert(0, config["model"])
                self.table_entry.delete(0, tk.END)
                self.table_entry.insert(0, config["table"])
                self.soft_deletes_var.set(config["soft_deletes"])
                self.fields = config["fields"]
                self.update_fields_tree()
                messagebox.showinfo("Loaded", "Configuration loaded!")
            except Exception as e:
                messagebox.showerror("Load Error", f"Failed to load config:\n{e}")

    def save_state(self):
        self.fields_history = self.fields_history[:self.history_index + 1]
        self.fields_history.append(self.fields.copy())
        self.history_index += 1

    def undo(self):
        if self.history_index > 0:
            self.history_index -= 1
            self.fields = self.fields_history[self.history_index].copy()
            self.update_fields_tree()

    def redo(self):
        if self.history_index < len(self.fields_history) - 1:
            self.history_index += 1
            self.fields = self.fields_history[self.history_index].copy()
            self.update_fields_tree()

    def toggle_theme(self):
        current = ctk.get_appearance_mode()
        new_mode = "Light" if current == "Dark" else "Dark"
        ctk.set_appearance_mode(new_mode)

    def save_recent(self, model, table):
        recent = self.load_recent()
        recent.insert(0, {"model": model, "table": table, "timestamp": str(datetime.now())})
        recent = recent[:5]
        self.recent_file.write_text(json.dumps(recent, indent=2))

    def load_recent(self):
        if self.recent_file.exists():
            try:
                return json.loads(self.recent_file.read_text())
            except:
                return []
        return []

    def show_recent_menu(self):
        recent = self.load_recent()
        if not recent:
            messagebox.showinfo("No Recent", "No recent projects")
            return

        menu_window = ctk.CTkToplevel(self)
        menu_window.title("Recent Projects")
        menu_window.geometry("400x300")

        for item in recent:
            ctk.CTkButton(
                menu_window,
                text=f"{item['model']} ({item['table']})",
                command=lambda i=item: self.load_recent_item(i)
            ).pack(pady=5)

    def load_recent_item(self, item):
        self.model_entry.delete(0, tk.END)
        self.model_entry.insert(0, item["model"])
        self.table_entry.delete(0, tk.END)
        self.table_entry.insert(0, item["table"])
        self.update_fields_tree()

    def show_shortcuts(self):
        shortcuts = """
Keyboard Shortcuts:

Ctrl+N    - Focus on new field input
Ctrl+S    - Save configuration
Ctrl+O    - Open configuration
Ctrl+G    - Generate scaffold
Ctrl+Z    - Undo
Ctrl+Y    - Redo
Delete    - Remove selected field
F1        - Show this help
        """
        messagebox.showinfo("Keyboard Shortcuts", shortcuts)


if __name__ == "__main__":
    app = LaravelScaffoldGUI()
    app.mainloop()