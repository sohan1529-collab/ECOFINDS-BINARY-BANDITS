import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.font import Font
import json
import os
from pathlib import Path
import shutil

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

# ---------------------------
# Data storage
# ---------------------------
DATA_DIR = Path("resell_data")
USERS_FILE = DATA_DIR / "users.json"
PRODUCTS_FILE = DATA_DIR / "products.json"
PURCHASES_FILE = DATA_DIR / "purchases.json"
IMAGES_DIR = DATA_DIR / "images"

for p in (DATA_DIR, IMAGES_DIR):
    p.mkdir(parents=True, exist_ok=True)

for f, default in [
    (USERS_FILE, {"customers": {}, "sellers": {}}),
    (PRODUCTS_FILE, {}),
    (PURCHASES_FILE, {"purchases": {}})
]:
    if not f.exists():
        with open(f, 'w') as fh:
            json.dump(default, fh, indent=4)

CATEGORIES = ["Electronics", "Clothing", "Books", "Home", "Toys", "Others"]

# ---------------------------
# Helpers
# ---------------------------
def load_json(path, default={}):
    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return default
    return default

def save_json(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=4)

def generate_product_id(products):
    if not products:
        return "P1"
    nums = [int(k[1:]) for k in products.keys() if k.startswith("P")]
    return f"P{max(nums)+1}"

# ---------------------------
# Main App
# ---------------------------
class ResellApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("luxel")
        self.geometry("1000x700")
        self.configure(bg="#f0f4f7")

        self.current_user = None
        self.current_role = None
        self.cart = []

        self.users = load_json(USERS_FILE, {"customers": {}, "sellers": {}})
        self.products = load_json(PRODUCTS_FILE, {})
        self.purchases = load_json(PURCHASES_FILE, {"purchases": {}})

        self.font_title = Font(family="Helvetica", size=16, weight="bold")
        self.font_normal = Font(family="Helvetica", size=12)

        self.create_frames()
        self.show_home()

    def create_frames(self):
        self.top_frame = tk.Frame(self, bg="#1f6f8b", height=60)
        self.top_frame.pack(side="top", fill="x")
        self.lbl_welcome = tk.Label(self.top_frame, text="Welcome to luxel App", bg="#1f6f8b", fg="white", font=self.font_title)
        self.lbl_welcome.pack(side="left", padx=20)
        self.btn_logout = tk.Button(self.top_frame, text="Logout", command=self.logout, state="disabled", bg="#ff6f61", fg="white")
        self.btn_logout.pack(side="right", padx=20)

        self.nav_frame = tk.Frame(self, bg="#d9e2ec", width=220)
        self.nav_frame.pack(side="left", fill="y")

        self.content_frame = tk.Frame(self, bg="#f0f4f7")
        self.content_frame.pack(side="left", fill="both", expand=True)

    def clear_content(self):
        for w in self.content_frame.winfo_children():
            w.destroy()

    def update_topbar(self):
        if self.current_user:
            self.lbl_welcome.config(text=f"Logged in as {self.current_user} ({self.current_role})")
            self.btn_logout.config(state="normal")
        else:
            self.lbl_welcome.config(text="Welcome to luxel App")
            self.btn_logout.config(state="disabled")

    def build_nav(self):
        for w in self.nav_frame.winfo_children():
            w.destroy()
        tk.Label(self.nav_frame, text="Navigation", bg="#d9e2ec", font=self.font_title).pack(pady=10)
        if not self.current_user:
            tk.Button(self.nav_frame, text="Customer Login", width=20, command=lambda: self.show_login("customer"), bg="#1f6f8b", fg="white").pack(pady=5)
            tk.Button(self.nav_frame, text="Seller Login", width=20, command=lambda: self.show_login("seller"), bg="#1f6f8b", fg="white").pack(pady=5)
            tk.Button(self.nav_frame, text="Register Customer", width=20, command=lambda: self.show_register("customer"), bg="#3a86ff", fg="white").pack(pady=5)
            tk.Button(self.nav_frame, text="Register Seller", width=20, command=lambda: self.show_register("seller"), bg="#3a86ff", fg="white").pack(pady=5)
        else:
            if self.current_role == "seller":
                tk.Button(self.nav_frame, text="My Listings", width=20, command=self.show_my_listings, bg="#1f6f8b", fg="white").pack(pady=5)
                tk.Button(self.nav_frame, text="Add Listing", width=20, command=self.show_add_listing, bg="#3a86ff", fg="white").pack(pady=5)
            else:
                tk.Button(self.nav_frame, text="Browse Products", width=20, command=self.show_browse, bg="#1f6f8b", fg="white").pack(pady=5)
            tk.Button(self.nav_frame, text="Profile", width=20, command=self.show_profile, bg="#3a86ff", fg="white").pack(pady=5)

    # ---------------------------
    # Home / Logout
    # ---------------------------
    def show_home(self):
        self.current_user = None
        self.current_role = None
        self.cart = []
        self.update_topbar()
        self.build_nav()
        self.clear_content()
        tk.Label(self.content_frame, text="Welcome to luxel App", font=self.font_title, bg="#f0f4f7").pack(expand=True)

    def logout(self):
        self.show_home()

    # ---------------------------
    # Login / Register
    # ---------------------------
    def show_login(self, role):
        self.clear_content()
        tk.Label(self.content_frame, text=f"{role.capitalize()} Login", font=self.font_title, bg="#f0f4f7").pack(pady=20)

        tk.Label(self.content_frame, text="Username:", bg="#f0f4f7").pack()
        username_entry = tk.Entry(self.content_frame)
        username_entry.pack()

        tk.Label(self.content_frame, text="Password:", bg="#f0f4f7").pack()
        password_entry = tk.Entry(self.content_frame, show="*")
        password_entry.pack()

        def login_action():
            username = username_entry.get()
            password = password_entry.get()
            users = self.users.get(role + "s")
            if username in users and users[username]["password"] == password:
                self.current_user = username
                self.current_role = role
                self.update_topbar()
                self.build_nav()
                messagebox.showinfo("Success", f"Logged in as {username}")
                self.clear_content()
            else:
                messagebox.showerror("Error", "Invalid credentials")

        tk.Button(self.content_frame, text="Login", command=login_action, bg="#1f6f8b", fg="white").pack(pady=10)

    def show_register(self, role):
        self.clear_content()
        tk.Label(self.content_frame, text=f"{role.capitalize()} Registration", font=self.font_title, bg="#f0f4f7").pack(pady=20)

        tk.Label(self.content_frame, text="Username:", bg="#f0f4f7").pack()
        username_entry = tk.Entry(self.content_frame)
        username_entry.pack()

        tk.Label(self.content_frame, text="Password:", bg="#f0f4f7").pack()
        password_entry = tk.Entry(self.content_frame, show="*")
        password_entry.pack()

        def register_action():
            username = username_entry.get()
            password = password_entry.get()
            if not username or not password:
                messagebox.showerror("Error", "Please fill all fields")
                return
            users = self.users.get(role + "s")
            if username in users:
                messagebox.showerror("Error", "Username already exists")
            else:
                users[username] = {"password": password}
                save_json(USERS_FILE, self.users)
                messagebox.showinfo("Success", f"{role.capitalize()} registered successfully")
                self.show_login(role)

        tk.Button(self.content_frame, text="Register", command=register_action, bg="#3a86ff", fg="white").pack(pady=10)

    # ---------------------------
    # Seller - Add Product
    # ---------------------------
    def show_add_listing(self):
        self.clear_content()
        tk.Label(self.content_frame, text="Add New Product", font=self.font_title, bg="#f0f4f7").pack(pady=20)

        tk.Label(self.content_frame, text="Name:", bg="#f0f4f7").pack()
        name_entry = tk.Entry(self.content_frame)
        name_entry.pack()

        tk.Label(self.content_frame, text="Price:", bg="#f0f4f7").pack()
        price_entry = tk.Entry(self.content_frame)
        price_entry.pack()

        tk.Label(self.content_frame, text="Category:", bg="#f0f4f7").pack()
        category_cb = ttk.Combobox(self.content_frame, values=CATEGORIES)
        category_cb.pack()

        img_path_var = tk.StringVar()

        def select_image():
            path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg;*.png")])
            if path:
                img_path_var.set(path)

        tk.Button(self.content_frame, text="Select Image", command=select_image, bg="#1f6f8b", fg="white").pack(pady=5)
        tk.Label(self.content_frame, textvariable=img_path_var, bg="#f0f4f7", fg="gray").pack()

        def add_product():
            name = name_entry.get()
            price = price_entry.get()
            category = category_cb.get()
            img_src = img_path_var.get()

            if not name or not price or not category:
                messagebox.showerror("Error", "Please fill all fields")
                return

            try:
                price = float(price)
            except:
                messagebox.showerror("Error", "Price must be a number")
                return

            product_id = generate_product_id(self.products)
            img_dest = None
            if img_src:
                img_dest = IMAGES_DIR / f"{product_id}.jpg"
                shutil.copy(img_src, img_dest)

            self.products[product_id] = {
                "name": name,
                "price": price,
                "category": category,
                "seller": self.current_user,
                "image": str(img_dest) if img_dest else None
            }
            save_json(PRODUCTS_FILE, self.products)
            messagebox.showinfo("Success", "Product added successfully!")
            self.show_my_listings()

        tk.Button(self.content_frame, text="Add Product", command=add_product, bg="#3a86ff", fg="white").pack(pady=10)

    def show_my_listings(self):
        self.clear_content()
        tk.Label(self.content_frame, text="My Listings", font=self.font_title, bg="#f0f4f7").pack(pady=20)

        for pid, pdata in self.products.items():
            if pdata["seller"] == self.current_user:
                frame = tk.Frame(self.content_frame, bg="white", bd=1, relief="solid")
                frame.pack(pady=5, fill="x", padx=10)

                if PIL_AVAILABLE and pdata.get("image") and os.path.exists(pdata["image"]):
                    img = Image.open(pdata["image"])
                    img.thumbnail((100, 100))
                    photo = ImageTk.PhotoImage(img)
                    lbl_img = tk.Label(frame, image=photo)
                    lbl_img.image = photo
                    lbl_img.pack(side="left", padx=10)

                tk.Label(frame, text=f"{pdata['name']} - ₹{pdata['price']} ({pdata['category']})", font=self.font_normal, bg="white").pack(side="left")

    # ---------------------------
    # Customer - Browse Products
    # ---------------------------
    def show_browse(self):
        self.clear_content()
        tk.Label(self.content_frame, text="Browse Products", font=self.font_title, bg="#f0f4f7").pack(pady=20)

        for pid, pdata in self.products.items():
            frame = tk.Frame(self.content_frame, bg="white", bd=1, relief="solid")
            frame.pack(pady=5, fill="x", padx=10)

            if PIL_AVAILABLE and pdata.get("image") and os.path.exists(pdata["image"]):
                img = Image.open(pdata["image"])
                img.thumbnail((100, 100))
                photo = ImageTk.PhotoImage(img)
                lbl_img = tk.Label(frame, image=photo)
                lbl_img.image = photo
                lbl_img.pack(side="left", padx=10)

            tk.Label(frame, text=f"{pdata['name']} - ₹{pdata['price']} ({pdata['category']})", font=self.font_normal, bg="white").pack(side="left")

    def show_profile(self):
        self.clear_content()
        tk.Label(self.content_frame, text=f"My Profile ({self.current_role})", font=self.font_title, bg="#f0f4f7").pack(pady=20)
        tk.Label(self.content_frame, text=f"Username: {self.current_user}", bg="#f0f4f7").pack(pady=10)


# ---------------------------
# Run the app
# ---------------------------
if __name__ == "__main__":
    app = ResellApp()
    app.mainloop()
