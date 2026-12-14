
from db import get_db_connection

connection = get_db_connection()

print("\n========== RESTAURANTS ==========")

restaurants = connection.execute(
    "SELECT * FROM restaurants"
).fetchall()

for restaurant in restaurants:
    print(dict(restaurant))

print("\n========== MENU ITEMS ==========")

menu_items = connection.execute(
    "SELECT * FROM menu"
).fetchall()

for item in menu_items:
    print(dict(item))

print("\n========== MENU JOIN CHECK ==========")

joined_items = connection.execute(
    """
    SELECT menu.id, menu.item_name, menu.price,
           restaurants.name AS restaurant_name
    FROM menu
    JOIN restaurants
    ON menu.restaurant_id = restaurants.id
    """
).fetchall()

for item in joined_items:
    print(dict(item))

print("\nTotal menu records:", len(menu_items))
print("Total joined menu records:", len(joined_items))

connection.close()
