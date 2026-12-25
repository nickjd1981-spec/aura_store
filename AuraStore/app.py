import os
import sqlite3
from functools import wraps
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "aurastore-secret-key-change-me")

BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, "store.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
COUPONS = {"AURA10": 0.10, "WELCOME15": 0.15}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price INTEGER NOT NULL,
            image_url TEXT NOT NULL,
            description TEXT DEFAULT ''
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT,
            total_amount INTEGER NOT NULL,
            items_summary TEXT NOT NULL,
            payment_status TEXT DEFAULT 'PENDING',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Default admin account: admin@aurastore.com / admin123
    cur.execute("SELECT id FROM users WHERE email = ?", ("admin@aurastore.com",))
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO users (name, email, password_hash, is_admin) VALUES (?, ?, ?, ?)",
            ("Admin", "admin@aurastore.com", generate_password_hash("admin123"), 1),
        )

    # 9-product curated collection
    cur.execute("SELECT COUNT(*) FROM products")
    if cur.fetchone()[0] == 0:
        sample_products = [
            ("Chronos Minimal Watch", "Accessories", 4999,
             "https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=600&q=80",
             "Classic minimalist wristwatch with matte finish."),
            ("Eclipse Polarized Sunglasses", "Accessories", 2499,
             "https://images.unsplash.com/photo-1511499767150-a48a237f0083?auto=format&fit=crop&w=600&q=80",
             "UV400 polarized frames crafted for everyday glare protection."),
            ("Obsidian Leather Tote", "Bags", 6499,
             "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?auto=format&fit=crop&w=600&q=80",
             "Handcrafted genuine leather everyday tote bag."),
            ("Nomad Commuter Backpack", "Bags", 3999,
             "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=600&q=80",
             "Water-resistant minimalist backpack with padded 16-inch laptop sleeve."),
            ("Aether Wireless Earbuds", "Audio", 3299,
             "https://images.unsplash.com/photo-1590658268037-6bf12165a8df?auto=format&fit=crop&w=600&q=80",
             "Active noise-cancelling Bluetooth earbuds with charging case."),
            ("Pulse Studio Headphones", "Audio", 7499,
             "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=600&q=80",
             "Over-ear spatial audio headphones with 40-hour battery life."),
            ("Cloud Knit Everyday Sneakers", "Apparel", 4599,
             "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=600&q=80",
             "Ultra-lightweight cushioned sneakers built for all-day comfort."),
            ("Monolith Oversized Hoodie", "Apparel", 2899,
             "https://images.unsplash.com/photo-1556821840-3a63f95609a7?auto=format&fit=crop&w=600&q=80",
             "Heavyweight 400 GSM brushed cotton hoodie in a relaxed fit."),
            ("Halo Minimalist Desk Lamp", "Home", 2199,
             "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=600&q=80",
             "Warm ambient LED desk lamp with touch dimmer control."),
        ]
        cur.executemany(
            "INSERT INTO products (name, category, price, image_url, description) VALUES (?, ?, ?, ?, ?)",
            sample_products,
        )

    conn.commit()
    conn.close()


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("user_id") or not session.get("is_admin"):
            flash("Admin login required!")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please login first.")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


@app.route("/")
def home():
    conn = get_db()
    products = conn.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", products=products)


@app.route("/orders")
@login_required
def my_orders():
    conn = get_db()
    orders = conn.execute(
        "SELECT * FROM orders WHERE user_email = ? ORDER BY id DESC",
        (session.get("user_email"),),
    ).fetchall()
    conn.close()
    return render_template("orders.html", orders=orders)


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or not password:
            flash("All fields are required.")
            return redirect(url_for("signup"))

        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO users (name, email, password_hash, is_admin) VALUES (?, ?, ?, 0)",
                (name, email, generate_password_hash(password)),
            )
            conn.commit()
            flash("Account created! You can now login.")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Email is already registered.")
        finally:
            conn.close()
    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]
            session["is_admin"] = bool(user["is_admin"])
            return redirect(url_for("admin") if user["is_admin"] else url_for("home"))
        flash("Invalid email or password.")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/admin", methods=["GET"])
@admin_required
def admin():
    conn = get_db()
    products = conn.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    orders = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("admin.html", products=products, orders=orders)


@app.route("/admin/add", methods=["POST"])
@admin_required
def admin_add():
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    price = int(request.form.get("price", 0))
    image_url = request.form.get("image_url", "").strip()
    description = request.form.get("description", "").strip()

    # Check if an image file was uploaded directly
    file = request.files.get("image_file")
    if file and file.filename and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
        image_url = url_for("static", filename=f"uploads/{filename}")

    if name and category and price > 0 and image_url:
        conn = get_db()
        conn.execute(
            "INSERT INTO products (name, category, price, image_url, description) VALUES (?, ?, ?, ?, ?)",
            (name, category, price, image_url, description),
        )
        conn.commit()
        conn.close()
        flash("Product added!")
    else:
        flash("Please provide product details and either an image file or URL.")
    return redirect(url_for("admin"))


@app.route("/admin/edit/<int:product_id>", methods=["POST"])
@admin_required
def admin_edit(product_id):
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    price = int(request.form.get("price", 0))
    image_url = request.form.get("image_url", "").strip()
    description = request.form.get("description", "").strip()

    conn = get_db()
    conn.execute(
        "UPDATE products SET name=?, category=?, price=?, image_url=?, description=? WHERE id=?",
        (name, category, price, image_url, description, product_id),
    )
    conn.commit()
    conn.close()
    flash("Product updated!")
    return redirect(url_for("admin"))


@app.route("/admin/delete/<int:product_id>", methods=["POST"])
@admin_required
def admin_delete(product_id):
    conn = get_db()
    conn.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()
    conn.close()
    flash("Product deleted!")
    return redirect(url_for("admin"))


@app.route("/api/create-order", methods=["POST"])
def create_order():
    data = request.get_json() or {}
    cart_items = data.get("items", [])
    coupon = data.get("coupon", "").strip().upper()

    if not cart_items:
        return jsonify({"error": "Cart is empty"}), 400

    conn = get_db()
    total_amount = 0
    summary = []

    for item in cart_items:
        row = conn.execute("SELECT name, price FROM products WHERE id = ?", (item.get("id"),)).fetchone()
        qty = max(1, int(item.get("qty", 1)))
        if row:
            total_amount += row["price"] * qty
            summary.append(f"{row['name']} x{qty}")

    if total_amount == 0:
        conn.close()
        return jsonify({"error": "Invalid items"}), 400

    discount = 0
    if coupon in COUPONS:
        discount = int(total_amount * COUPONS[coupon])
        total_amount -= discount

    user_email = session.get("user_email", "Guest")
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO orders (user_email, total_amount, items_summary, payment_status) VALUES (?, ?, ?, 'PENDING')",
        (user_email, total_amount, ", ".join(summary)),
    )
    order_id = cur.lastrowid
    conn.commit()
    conn.close()

    return jsonify({
        "order_id": f"ORD-{order_id}",
        "amount": total_amount,
        "discount": discount,
        "status": "PENDING"
    })


if __name__ == "__main__":
    init_db()
    app.run(debug=False, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))