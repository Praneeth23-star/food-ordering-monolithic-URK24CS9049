
import sqlite3
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash
)
from werkzeug.security import generate_password_hash, check_password_hash

from database.db import create_tables, get_db_connection

app = Flask(__name__)
app.secret_key = "food-ordering-secret-key"

create_tables()


# --------------------------------------------------
# LOGIN CHECK
# --------------------------------------------------

def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return route_function(*args, **kwargs)
    return wrapper


# --------------------------------------------------
# SAMPLE RESTAURANT AND MENU DATA
# --------------------------------------------------

def insert_sample_data():
    connection = get_db_connection()

    restaurant = connection.execute(
        "SELECT id FROM restaurants LIMIT 1"
    ).fetchone()

    if restaurant is None:
        cursor = connection.execute(
            """
            INSERT INTO restaurants (name, address, phone)
            VALUES (?, ?, ?)
            """,
            (
                "Foodie Express Restaurant",
                "Coimbatore, Tamil Nadu",
                "9876543210"
            )
        )
        restaurant_id = cursor.lastrowid

        sample_items = [
            ("Chicken Biryani", "Delicious chicken biryani", 180),
            ("Veg Fried Rice", "Fresh vegetable fried rice", 120),
            ("Paneer Butter Masala", "Paneer cooked in creamy gravy", 160),
            ("Masala Dosa", "Crispy dosa with potato masala", 80),
            ("Chicken Burger", "Burger with crispy chicken", 140)
        ]

        for item_name, description, price in sample_items:
            connection.execute(
                """
                INSERT INTO menu
                (restaurant_id, item_name, description, price)
                VALUES (?, ?, ?, ?)
                """,
                (restaurant_id, item_name, description, price)
            )

    connection.commit()
    connection.close()


insert_sample_data()


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------------------------
# 1. USER MANAGEMENT
# --------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    error = None

    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if not name or not email or not password:
            error = "Please fill in all fields."
        else:
            hashed_password = generate_password_hash(password)
            connection = get_db_connection()

            try:
                connection.execute(
                    """
                    INSERT INTO users (name, email, password)
                    VALUES (?, ?, ?)
                    """,
                    (name, email, hashed_password)
                )
                connection.commit()
                connection.close()
                return redirect(url_for("login"))

            except sqlite3.IntegrityError:
                connection.close()
                error = "This email is already registered."

    return render_template("register.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        connection = get_db_connection()
        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()
        connection.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("menu"))

        error = "Invalid email or password."

    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# --------------------------------------------------
# 2. RESTAURANT MANAGEMENT
# --------------------------------------------------

@app.route("/restaurants")
def restaurants():
    connection = get_db_connection()
    restaurant_list = connection.execute(
        "SELECT * FROM restaurants"
    ).fetchall()
    connection.close()

    return render_template(
        "restaurants.html",
        restaurants=restaurant_list
    )


# --------------------------------------------------
# 3. MENU MANAGEMENT
# --------------------------------------------------

@app.route("/menu")
def menu():
    connection = get_db_connection()

    menu_items = connection.execute(
        """
        SELECT menu.*, restaurants.name AS restaurant_name
        FROM menu
        JOIN restaurants
        ON menu.restaurant_id = restaurants.id
        ORDER BY menu.id
        """
    ).fetchall()

    connection.close()

    return render_template("menu.html", menu_items=menu_items)


# --------------------------------------------------
# 4. SHOPPING CART
# --------------------------------------------------

@app.route("/add_to_cart", methods=["POST"])
@login_required
def add_to_cart():
    user_id = session["user_id"]
    menu_id = request.form.get("menu_id", type=int)
    quantity = request.form.get("quantity", default=1, type=int)

    if not menu_id or not quantity or quantity < 1:
        return redirect(url_for("menu"))

    connection = get_db_connection()

    food_item = connection.execute(
        "SELECT id FROM menu WHERE id = ?",
        (menu_id,)
    ).fetchone()

    if food_item is None:
        connection.close()
        return redirect(url_for("menu"))

    existing_item = connection.execute(
        """
        SELECT id, quantity FROM cart
        WHERE user_id = ? AND menu_id = ?
        """,
        (user_id, menu_id)
    ).fetchone()

    if existing_item:
        connection.execute(
            """
            UPDATE cart
            SET quantity = quantity + ?
            WHERE id = ?
            """,
            (quantity, existing_item["id"])
        )
    else:
        connection.execute(
            """
            INSERT INTO cart (user_id, menu_id, quantity)
            VALUES (?, ?, ?)
            """,
            (user_id, menu_id, quantity)
        )

    connection.commit()
    connection.close()

    return redirect(url_for("cart"))


@app.route("/cart")
@login_required
def cart():
    user_id = session["user_id"]
    connection = get_db_connection()

    cart_items = connection.execute(
        """
        SELECT cart.id AS cart_id,
               cart.quantity,
               menu.item_name,
               menu.price,
               menu.price * cart.quantity AS subtotal
        FROM cart
        JOIN menu ON cart.menu_id = menu.id
        WHERE cart.user_id = ?
        """,
        (user_id,)
    ).fetchall()

    total = sum(item["subtotal"] for item in cart_items)

    connection.close()

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total
    )


@app.route("/update_cart/<int:cart_id>", methods=["POST"])
@login_required
def update_cart(cart_id):
    quantity = request.form.get("quantity", type=int)
    connection = get_db_connection()

    if quantity is None or quantity <= 0:
        connection.execute(
            "DELETE FROM cart WHERE id = ? AND user_id = ?",
            (cart_id, session["user_id"])
        )
    else:
        connection.execute(
            """
            UPDATE cart SET quantity = ?
            WHERE id = ? AND user_id = ?
            """,
            (quantity, cart_id, session["user_id"])
        )

    connection.commit()
    connection.close()

    return redirect(url_for("cart"))


@app.route("/remove_cart/<int:cart_id>", methods=["POST"])
@login_required
def remove_cart(cart_id):
    connection = get_db_connection()

    connection.execute(
        "DELETE FROM cart WHERE id = ? AND user_id = ?",
        (cart_id, session["user_id"])
    )

    connection.commit()
    connection.close()

    return redirect(url_for("cart"))


# --------------------------------------------------
# 5. ORDER MANAGEMENT
# --------------------------------------------------

@app.route("/place_order", methods=["POST"])
@login_required
def place_order():
    user_id = session["user_id"]
    connection = get_db_connection()

    cart_items = connection.execute(
        """
        SELECT cart.menu_id, cart.quantity,
               menu.item_name, menu.price
        FROM cart
        JOIN menu ON cart.menu_id = menu.id
        WHERE cart.user_id = ?
        """,
        (user_id,)
    ).fetchall()

    if not cart_items:
        connection.close()
        return redirect(url_for("menu"))

    total = sum(
        item["price"] * item["quantity"]
        for item in cart_items
    )

    cursor = connection.execute(
        """
        INSERT INTO orders (user_id, total_amount, order_status)
        VALUES (?, ?, ?)
        """,
        (user_id, total, "Placed")
    )

    order_id = cursor.lastrowid

    for item in cart_items:
        subtotal = item["price"] * item["quantity"]

        connection.execute(
            """
            INSERT INTO order_items
            (order_id, menu_id, item_name, price, quantity, subtotal)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                order_id,
                item["menu_id"],
                item["item_name"],
                item["price"],
                item["quantity"],
                subtotal
            )
        )

    connection.execute(
        """
        INSERT INTO tracking (order_id, tracking_status)
        VALUES (?, ?)
        """,
        (order_id, "Order Placed")
    )

    connection.execute(
        """
        INSERT INTO delivery
        (order_id, delivery_person, delivery_status)
        VALUES (?, ?, ?)
        """,
        (order_id, "Not Assigned", "Not Assigned")
    )

    connection.execute(
        "DELETE FROM cart WHERE user_id = ?",
        (user_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("payment", order_id=order_id))


@app.route("/order_success/<int:order_id>")
@login_required
def order_success(order_id):
    connection = get_db_connection()

    order = connection.execute(
        """
        SELECT * FROM orders
        WHERE id = ? AND user_id = ?
        """,
        (order_id, session["user_id"])
    ).fetchone()

    if order is None:
        connection.close()
        return redirect(url_for("menu"))

    order_items = connection.execute(
        """
        SELECT * FROM order_items
        WHERE order_id = ?
        """,
        (order_id,)
    ).fetchall()

    connection.close()

    return render_template(
        "order_success.html",
        order=order,
        order_items=order_items
    )


# --------------------------------------------------
# 6. PAYMENT MANAGEMENT
# --------------------------------------------------

@app.route("/payment/<int:order_id>", methods=["GET", "POST"])
@login_required
def payment(order_id):
    connection = get_db_connection()

    order = connection.execute(
        """
        SELECT * FROM orders
        WHERE id = ? AND user_id = ?
        """,
        (order_id, session["user_id"])
    ).fetchone()

    if order is None:
        connection.close()
        return redirect(url_for("menu"))

    existing_payment = connection.execute(
        "SELECT id FROM payments WHERE order_id = ?",
        (order_id,)
    ).fetchone()

    if existing_payment:
        connection.close()
        return redirect(
            url_for("payment_success", order_id=order_id)
        )

    if request.method == "POST":
        payment_method = request.form.get("payment_method")

        allowed_methods = ["Cash on Delivery", "UPI", "Card"]

        if payment_method not in allowed_methods:
            connection.close()
            return render_template(
                "payment.html",
                order=order,
                error="Please select a valid payment method."
            )

        if payment_method == "Cash on Delivery":
            payment_status = "Pending"
        else:
            # Demo simulation only; no real payment is processed.
            payment_status = "Successful"

        connection.execute(
            """
            INSERT INTO payments
            (order_id, amount, payment_method, payment_status)
            VALUES (?, ?, ?, ?)
            """,
            (
                order_id,
                order["total_amount"],
                payment_method,
                payment_status
            )
        )

        connection.commit()
        connection.close()

        return redirect(
            url_for("payment_success", order_id=order_id)
        )

    connection.close()

    return render_template("payment.html", order=order)


@app.route("/payment_success/<int:order_id>")
@login_required
def payment_success(order_id):
    connection = get_db_connection()

    order = connection.execute(
        """
        SELECT * FROM orders
        WHERE id = ? AND user_id = ?
        """,
        (order_id, session["user_id"])
    ).fetchone()

    if order is None:
        connection.close()
        return redirect(url_for("menu"))

    payment_details = connection.execute(
        "SELECT * FROM payments WHERE order_id = ?",
        (order_id,)
    ).fetchone()

    connection.close()

    return render_template(
        "payment_success.html",
        order=order,
        payment=payment_details
    )


# --------------------------------------------------
# 7. ORDER TRACKING
# --------------------------------------------------

@app.route("/track_order/<int:order_id>")
@login_required
def track_order(order_id):
    connection = get_db_connection()

    order = connection.execute(
        """
        SELECT * FROM orders
        WHERE id = ? AND user_id = ?
        """,
        (order_id, session["user_id"])
    ).fetchone()

    if order is None:
        connection.close()
        return redirect(url_for("menu"))

    tracking = connection.execute(
        """
        SELECT * FROM tracking
        WHERE order_id = ?
        ORDER BY id DESC LIMIT 1
        """,
        (order_id,)
    ).fetchone()

    delivery = connection.execute(
        """
        SELECT * FROM delivery
        WHERE order_id = ?
        ORDER BY id DESC LIMIT 1
        """,
        (order_id,)
    ).fetchone()

    connection.close()

    return render_template(
        "track_order.html",
        order=order,
        tracking=tracking,
        delivery=delivery
    )


# --------------------------------------------------
# 8. DELIVERY MANAGEMENT
# --------------------------------------------------

@app.route("/delivery/<int:order_id>", methods=["GET", "POST"])
@login_required
def delivery_management(order_id):
    connection = get_db_connection()

    order = connection.execute(
        """
        SELECT * FROM orders
        WHERE id = ? AND user_id = ?
        """,
        (order_id, session["user_id"])
    ).fetchone()

    if order is None:
        connection.close()
        return redirect(url_for("menu"))

    delivery = connection.execute(
        """
        SELECT * FROM delivery
        WHERE order_id = ?
        ORDER BY id DESC LIMIT 1
        """,
        (order_id,)
    ).fetchone()

    if request.method == "POST":
        delivery_person = request.form.get(
            "delivery_person", ""
        ).strip()

        delivery_status = request.form.get("delivery_status")

        allowed_statuses = [
            "Not Assigned",
            "Assigned",
            "Picked Up",
            "Out for Delivery",
            "Delivered"
        ]

        if delivery_status not in allowed_statuses:
            connection.close()
            return redirect(
                url_for("delivery_management", order_id=order_id)
            )

        if delivery is None:
            connection.execute(
                """
                INSERT INTO delivery
                (order_id, delivery_person, delivery_status)
                VALUES (?, ?, ?)
                """,
                (order_id, delivery_person, delivery_status)
            )
        else:
            connection.execute(
                """
                UPDATE delivery
                SET delivery_person = ?, delivery_status = ?
                WHERE id = ?
                """,
                (
                    delivery_person,
                    delivery_status,
                    delivery["id"]
                )
            )

        tracking_status = {
            "Not Assigned": "Order Placed",
            "Assigned": "Delivery Person Assigned",
            "Picked Up": "Order Picked Up",
            "Out for Delivery": "Out for Delivery",
            "Delivered": "Delivered"
        }[delivery_status]

        order_status = {
            "Not Assigned": "Placed",
            "Assigned": "Assigned",
            "Picked Up": "Picked Up",
            "Out for Delivery": "Out for Delivery",
            "Delivered": "Delivered"
        }[delivery_status]

        connection.execute(
            """
            INSERT INTO tracking (order_id, tracking_status)
            VALUES (?, ?)
            """,
            (order_id, tracking_status)
        )

        connection.execute(
            """
            UPDATE orders
            SET order_status = ?
            WHERE id = ?
            """,
            (order_status, order_id)
        )

        connection.commit()
        connection.close()

        return redirect(
            url_for("track_order", order_id=order_id)
        )

    connection.close()

    return render_template(
        "delivery.html",
        order=order,
        delivery=delivery
    )


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
