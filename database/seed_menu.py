
from db import get_db_connection

def insert_sample_menu():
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
    else:
        restaurant_id = restaurant["id"]

    menu_count = connection.execute(
        "SELECT COUNT(*) FROM menu WHERE restaurant_id = ?",
        (restaurant_id,)
    ).fetchone()[0]

    if menu_count == 0:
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

        print("Five sample food items inserted successfully!")
    else:
        print("Menu items already exist. No duplicate items added.")

    connection.commit()
    connection.close()


if __name__ == "__main__":
    insert_sample_menu()
