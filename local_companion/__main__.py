from __future__ import annotations

import json
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Any

from .settings_store import DEFAULT_SETTINGS, SettingsStore
from .profile_store import ProfileStore

TEXT = {
    "en": {
        "title": "Local Desktop Companion", "subtitle": "Your preferences stay on this device.",
        "appearance": "Appearance", "theme": "Theme", "system": "System",
        "light": "Light", "dark": "Dark", "language": "Language", "english": "English",
        "arabic": "Arabic", "behavior": "Behavior", "compact": "Use compact layout",
        "notifications": "Enable desktop notifications", "save": "Save settings",
        "reset": "Reset defaults", "import": "Import", "export": "Export",
        "saved": "Settings saved locally.", "reset_done": "Default settings restored.",
        "about": "Offline app • No account • No network connection",
        "profiles": "Profiles", "profile_name": "Profile name", "save_profile": "Save profile", "load_profile": "Load selected", "delete_profile": "Delete selected", "profile_saved": "Profile saved locally.", "profile_loaded": "Profile loaded.", "profile_deleted": "Profile deleted.",
    },
    "ar": {
        "title": "رفيق سطح المكتب المحلي", "subtitle": "إعداداتك محفوظة على هذا الجهاز.",
        "appearance": "المظهر", "theme": "السمة", "system": "حسب النظام",
        "light": "فاتح", "dark": "داكن", "language": "اللغة", "english": "الإنجليزية",
        "arabic": "العربية", "behavior": "السلوك", "compact": "استخدام تخطيط مضغوط",
        "notifications": "تفعيل إشعارات سطح المكتب", "save": "حفظ الإعدادات",
        "reset": "استعادة الافتراضي", "import": "استيراد", "export": "تصدير",
        "saved": "تم حفظ الإعدادات محلياً.", "reset_done": "تمت استعادة الإعدادات الافتراضية.",
        "about": "تطبيق محلي • بدون حساب • بدون اتصال بالإنترنت",
        "profiles": "الملفات الشخصية", "profile_name": "اسم الملف الشخصي", "save_profile": "حفظ الملف", "load_profile": "تحميل المحدد", "delete_profile": "حذف المحدد", "profile_saved": "تم حفظ الملف محلياً.", "profile_loaded": "تم تحميل الملف.", "profile_deleted": "تم حذف الملف.",
    },
}


class CompanionApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.store = SettingsStore()
        self.profile_store = ProfileStore(self.store.path.parent / "profiles.json")
        self.settings = self.store.load()
        self.root.geometry("760x560")
        self.root.minsize(700, 500)
        self.theme_var = tk.StringVar(value=self.settings["theme"])
        self.language_var = tk.StringVar(value=self.settings["language"])
        self.compact_var = tk.BooleanVar(value=self.settings["compact_mode"])
        self.notifications_var = tk.BooleanVar(value=self.settings["notifications"])
        self._build()
        self._apply_theme()
        self._translate()

    def _build(self) -> None:
        self.style = ttk.Style(self.root)
        self.style.theme_use("clam")
        self.container = ttk.Frame(self.root, padding=24)
        self.container.pack(fill="both", expand=True)
        self.heading = ttk.Label(self.container, font=("Segoe UI", 19, "bold"))
        self.heading.pack(anchor="w")
        self.subtitle = ttk.Label(self.container, font=("Segoe UI", 10))
        self.subtitle.pack(anchor="w", pady=(4, 20))

        self.appearance_label = ttk.Label(self.container, font=("Segoe UI", 11, "bold"))
        self.appearance_label.pack(anchor="w", pady=(0, 8))
        appearance = ttk.Frame(self.container)
        appearance.pack(fill="x", pady=(0, 18))
        self.theme_label = ttk.Label(appearance, width=14)
        self.theme_label.grid(row=0, column=0, sticky="w", pady=6)
        self.theme_box = ttk.Combobox(appearance, textvariable=self.theme_var, state="readonly", width=18)
        self.theme_box.grid(row=0, column=1, sticky="w", pady=6)
        self.language_label = ttk.Label(appearance, width=14)
        self.language_label.grid(row=1, column=0, sticky="w", pady=6)
        self.language_box = ttk.Combobox(appearance, textvariable=self.language_var, state="readonly", width=18)
        self.language_box.grid(row=1, column=1, sticky="w", pady=6)
        self.language_box.bind("<<ComboboxSelected>>", lambda _event: self._translate())
        self.theme_box.bind("<<ComboboxSelected>>", lambda _event: self._apply_theme())

        self.behavior_label = ttk.Label(self.container, font=("Segoe UI", 11, "bold"))
        self.behavior_label.pack(anchor="w", pady=(0, 8))
        self.compact_check = ttk.Checkbutton(self.container, variable=self.compact_var)
        self.compact_check.pack(anchor="w", pady=4)
        self.notifications_check = ttk.Checkbutton(self.container, variable=self.notifications_var)
        self.notifications_check.pack(anchor="w", pady=4)

        self.profiles_label = ttk.Label(self.container, font=("Segoe UI", 11, "bold"))
        self.profiles_label.pack(anchor="w", pady=(18, 6))
        profile_row = ttk.Frame(self.container)
        profile_row.pack(fill="x")
        self.profile_name_var = tk.StringVar()
        self.profile_name_entry = ttk.Entry(profile_row, textvariable=self.profile_name_var, width=18)
        self.profile_name_entry.pack(side="left")
        self.profile_box = ttk.Combobox(profile_row, state="readonly", width=18)
        self.profile_box.pack(side="left", padx=8)
        self.save_profile_button = ttk.Button(profile_row, command=self._save_profile)
        self.save_profile_button.pack(side="left")
        self.load_profile_button = ttk.Button(profile_row, command=self._load_profile)
        self.load_profile_button.pack(side="left", padx=6)
        self.delete_profile_button = ttk.Button(profile_row, command=self._delete_profile)
        self.delete_profile_button.pack(side="left")
        self._refresh_profiles()

        actions = ttk.Frame(self.container)
        actions.pack(fill="x", pady=(26, 12))
        self.save_button = ttk.Button(actions, command=self._save)
        self.save_button.pack(side="left")
        self.reset_button = ttk.Button(actions, command=self._reset)
        self.reset_button.pack(side="left", padx=8)
        self.import_button = ttk.Button(actions, command=self._import)
        self.import_button.pack(side="right")
        self.export_button = ttk.Button(actions, command=self._export)
        self.export_button.pack(side="right", padx=8)
        self.footer = ttk.Label(self.container, font=("Segoe UI", 9))
        self.footer.pack(side="bottom", anchor="w", pady=(16, 0))

    def _translate(self) -> None:
        t = TEXT[self.language_var.get()]
        self.root.title(t["title"])
        self.heading.configure(text=t["title"])
        self.subtitle.configure(text=t["subtitle"])
        self.appearance_label.configure(text=t["appearance"])
        self.theme_label.configure(text=t["theme"])
        self.theme_box.configure(values=["system", "light", "dark"])
        self.language_label.configure(text=t["language"])
        self.language_box.configure(values=["en", "ar"])
        self.behavior_label.configure(text=t["behavior"])
        self.compact_check.configure(text=t["compact"])
        self.notifications_check.configure(text=t["notifications"])
        self.save_button.configure(text=t["save"])
        self.reset_button.configure(text=t["reset"])
        self.import_button.configure(text=t["import"])
        self.export_button.configure(text=t["export"])
        self.footer.configure(text=t["about"])
        self.profiles_label.configure(text=t["profiles"])
        self.save_profile_button.configure(text=t["save_profile"])
        self.load_profile_button.configure(text=t["load_profile"])
        self.delete_profile_button.configure(text=t["delete_profile"])

    def _apply_theme(self) -> None:
        mode = self.theme_var.get()
        dark = mode == "dark"
        bg, fg, field = ("#171b24", "#f2f4f8", "#252c38") if dark else ("#f4f6fa", "#172033", "#ffffff")
        self.root.configure(bg=bg)
        self.style.configure("TFrame", background=bg)
        self.style.configure("TLabel", background=bg, foreground=fg)
        self.style.configure("TCheckbutton", background=bg, foreground=fg)
        self.style.configure("TButton", padding=(12, 7))
        self.style.configure("TCombobox", fieldbackground=field, background=field, foreground=fg)
        self.style.map("TCombobox", fieldbackground=[("readonly", field)])

    def _refresh_profiles(self) -> None:
        names = sorted(self.profile_store.load(), key=str.casefold)
        self.profile_box.configure(values=names)
        if self.profile_box.get() not in names:
            self.profile_box.set(names[0] if names else "")

    def _save_profile(self) -> None:
        try:
            name = self.profile_name_var.get()
            self.profile_store.save(name, self._current_settings())
            self._refresh_profiles()
            self.profile_box.set(name.strip())
            messagebox.showinfo(self.root.title(), TEXT[self.language_var.get()]["profile_saved"])
        except ValueError as exc:
            messagebox.showerror(self.root.title(), str(exc))

    def _load_profile(self) -> None:
        name = self.profile_box.get()
        profile = self.profile_store.load().get(name)
        if profile is None:
            return
        self.theme_var.set(profile["theme"])
        self.language_var.set(profile["language"])
        self.compact_var.set(profile["compact_mode"])
        self.notifications_var.set(profile["notifications"])
        self._apply_theme()
        self._translate()
        self.settings = self.store.save(profile)
        messagebox.showinfo(self.root.title(), TEXT[self.language_var.get()]["profile_loaded"])

    def _delete_profile(self) -> None:
        name = self.profile_box.get()
        if not name:
            return
        if not messagebox.askyesno(self.root.title(), "Delete profile '" + name + "'?"):
            return
        try:
            self.profile_store.delete(name)
            self._refresh_profiles()
            messagebox.showinfo(self.root.title(), TEXT[self.language_var.get()]["profile_deleted"])
        except (ValueError, KeyError) as exc:
            messagebox.showerror(self.root.title(), str(exc))

    def _current_settings(self) -> dict[str, Any]:
        return {
            "theme": self.theme_var.get(), "language": self.language_var.get(),
            "compact_mode": self.compact_var.get(), "notifications": self.notifications_var.get(),
        }

    def _save(self) -> None:
        self.settings = self.store.save(self._current_settings())
        messagebox.showinfo(self.root.title(), TEXT[self.language_var.get()]["saved"])

    def _reset(self) -> None:
        self.settings = self.store.reset()
        self.theme_var.set(self.settings["theme"])
        self.language_var.set(self.settings["language"])
        self.compact_var.set(self.settings["compact_mode"])
        self.notifications_var.set(self.settings["notifications"])
        self._apply_theme()
        self._translate()
        messagebox.showinfo(self.root.title(), TEXT[self.language_var.get()]["reset_done"])

    def _export(self) -> None:
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as handle:
                json.dump(self._current_settings(), handle, indent=2)
            messagebox.showinfo(self.root.title(), "Settings exported.")
        except OSError as exc:
            messagebox.showerror(self.root.title(), str(exc))

    def _import(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as handle:
                imported = self.store.validate(json.load(handle))
            self.theme_var.set(imported["theme"])
            self.language_var.set(imported["language"])
            self.compact_var.set(imported["compact_mode"])
            self.notifications_var.set(imported["notifications"])
            self._apply_theme()
            self._translate()
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            messagebox.showerror(self.root.title(), f"Could not import settings: {exc}")


def main() -> None:
    root = tk.Tk()
    CompanionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
