import customtkinter as ctk
from tkinter import ttk, messagebox, simpledialog
import json
import uuid
import os

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

DATA_FILE = "contacts_gui.json"

# ---------------- Utilities ----------------

def load_contacts():
    if not os.path.exists(DATA_FILE): return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def save_contacts(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def make_id():
    return str(uuid.uuid4())

# ---------------- GUI App ----------------

class ContactManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Aplikasi Manajemen Kontak")
        self.root.geometry("1920x1080") 

        self.contacts = load_contacts()

        frame_top = ctk.CTkFrame(root)
        frame_top.pack(fill="x", pady=10, padx=10)

        ctk.CTkLabel(frame_top, text="Search:").pack(side="left", padx=(10, 5))
        self.search_var = ctk.StringVar()
        self.search_var.trace("w", self.update_list)
        ctk.CTkEntry(frame_top, textvariable=self.search_var, placeholder_text="Name, Phone, or Email").pack(side="left", fill="x", expand=True, padx=(0, 10))

        style = ttk.Style()
        style.theme_use("default")
       
        style.configure("Treeview", 
            background="#D3D3D3" if ctk.get_appearance_mode() == "Light" else "#2A2A2A", 
            foreground="#000000" if ctk.get_appearance_mode() == "Light" else "#FFFFFF",
            rowheight=30,
            font=('Arial', 18),
            fieldbackground="#D3D3D3" if ctk.get_appearance_mode() == "Light" else "#2A2A2A"
        )
        
        style.configure("Treeview.Heading", 
            background="#E0E0E0" if ctk.get_appearance_mode() == "Light" else "#333333", 
            foreground="#000000" if ctk.get_appearance_mode() == "Light" else "#FFFFFF",
            font=('Arial', 18, 'bold')
        )
        
        self.root.option_add('*Treeview*selectBackground', 'blue') 
        self.root.option_add('*Treeview*selectForeground', 'white')

        columns = ("name", "phone", "email")
        self.tree = ttk.Treeview(root, columns=columns, show="headings")
        self.tree.heading("name", text="Name")
        self.tree.heading("phone", text="Phone")
        self.tree.heading("email", text="Email")

        self.tree.column("name", width=350, anchor='w')
        self.tree.column("phone", width=200, anchor='center')
        self.tree.column("email", width=250, anchor='w')

        self.tree.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        frame_btn = ctk.CTkFrame(root, fg_color="transparent")
        frame_btn.pack(pady=10)

        ctk.CTkButton(frame_btn, text="➕ Add", width=120, command=self.add_contact).pack(side="left", padx=10)
        ctk.CTkButton(frame_btn, text="✏️ Edit", width=120, command=self.edit_contact).pack(side="left", padx=10)
        ctk.CTkButton(frame_btn, text="❌ Delete", width=120, command=self.delete_contact, fg_color="red").pack(side="left", padx=10)

        self.update_list()

    # ------------ Helpers ------------
    def update_list(self, *args):
        q = self.search_var.get().lower()
        self.tree.delete(*self.tree.get_children())

        for c in self.contacts:
            if q in c['name'].lower() or q in c['phone'] or q in c['email'].lower():
                self.tree.insert("", "end", iid=c['id'], values=(c['name'], c['phone'], c['email']))

    def get_selected(self):
        selected = self.tree.selection()
        if not selected:
            return None
        sid = selected[0]
        for c in self.contacts:
            if c['id'] == sid:
                return c
        return None

    # ------------ Add ------------
    def add_contact(self):
        self.open_contact_form(mode="add")

    # ------------ Edit ------------
    def edit_contact(self):
        c = self.get_selected()
        if not c:
            messagebox.showwarning("Warning", "Please select a contact to edit.")
            return
        self.open_contact_form(mode="edit", contact=c)

    # ------------ Delete ------------
    def delete_contact(self):
        c = self.get_selected()
        if not c:
            messagebox.showwarning("Warning", "Please select a contact.")
            return
        if messagebox.askyesno("Confirm", f"Delete contact '{c['name']}'?"):
            self.contacts = [x for x in self.contacts if x['id'] != c['id']]
            save_contacts(self.contacts)
            self.update_list()

    # ------------ Form Window (Menggunakan ctk.CTkToplevel) ------------
    def open_contact_form(self, mode, contact=None):
        win = ctk.CTkToplevel(self.root)
        win.title("Add Contact" if mode == "add" else "Edit Contact")
        win.geometry("400x300")
        win.transient(self.root)
        win.grab_set()

        ctk.CTkLabel(win, text="Name:").pack(anchor="w", padx=20, pady=(10, 0))
        name_var = ctk.StringVar(value=contact['name'] if contact else "")
        ctk.CTkEntry(win, textvariable=name_var).pack(fill="x", padx=20)

        ctk.CTkLabel(win, text="Phone:").pack(anchor="w", padx=20, pady=(10, 0))
        phone_var = ctk.StringVar(value=contact['phone'] if contact else "")
        ctk.CTkEntry(win, textvariable=phone_var).pack(fill="x", padx=20)

        ctk.CTkLabel(win, text="Email:").pack(anchor="w", padx=20, pady=(10, 0))
        email_var = ctk.StringVar(value=contact['email'] if contact else "")
        ctk.CTkEntry(win, textvariable=email_var).pack(fill="x", padx=20)

        def save():
            name = name_var.get().strip()
            phone = phone_var.get().strip()
            email = email_var.get().strip()

            if not name:
                messagebox.showerror("Error", "Name cannot be empty.", parent=win)
                return

            if mode == "add":
                new_c = {
                    "id": make_id(),
                    "name": name,
                    "phone": phone,
                    "email": email
                }
                self.contacts.append(new_c)
            else:
                contact['name'] = name
                contact['phone'] = phone
                contact['email'] = email

            save_contacts(self.contacts)
            self.update_list()
            win.destroy()

        ctk.CTkButton(win, text="💾 Save", command=save, width=150).pack(pady=20)

        win.protocol("WM_DELETE_WINDOW", win.destroy)

if __name__ == "__main__":
    root = ctk.CTk()
    app = ContactManager(root)
    root.mainloop()