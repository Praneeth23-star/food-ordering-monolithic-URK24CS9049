# Foodie Express – Online Food Ordering System

## Project Details

- **Project Name:** Foodie Express
- **Project Type:** Monolithic Architecture
- **Register Number:** URK24CS9049
- **Department:** Computer Science and Engineering
- **Technology:** Python Flask, HTML, CSS, JavaScript and SQLite

## 1. Project Description

Foodie Express is an online food ordering application developed using Python Flask and SQLite. It allows customers to register, log in, view restaurants, browse food menus, add food items to a shopping cart, place orders, make simulated payments and track deliveries.

The application follows a monolithic architecture in which all major functionalities are integrated into a single Flask application and connected to a shared SQLite database.

## 2. Technologies Used

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python Flask
- **Database:** SQLite
- **Template Engine:** Jinja2
- **Password Security:** Werkzeug Password Hashing
- **Development Tool:** Visual Studio Code
- **Version Control:** Git and GitHub

## 3. Main Features

1. **User Management:** Customer registration, login and logout.
2. **Restaurant Management:** Displays restaurant information.
3. **Menu Management:** Displays food items, descriptions and prices.
4. **Shopping Cart:** Add, update and remove food items.
5. **Order Management:** Place orders and store order details.
6. **Payment Management:** Simulated UPI, Card and Cash on Delivery payments.
7. **Order Tracking:** Displays order and tracking status.
8. **Delivery Management:** Assign delivery personnel and update delivery status.

## 4. System Architecture

This project follows Monolithic Architecture.

All eight modules are integrated into one Flask application. The application communicates with a shared SQLite database to store and retrieve information.

## 5. Project Folder Structure

```text
food-ordering-monolithic-URK24CS9049/
│
├── app.py
├── requirements.txt
├── README.md
│
├── database/
│   ├── db.py
│   └── food_ordering.db
│
├── templates/
│   ├── index.html
│   ├── register.html
│   ├── login.html
│   ├── restaurants.html
│   ├── menu.html
│   ├── cart.html
│   ├── order_success.html
│   ├── payment.html
│   ├── payment_success.html
│   ├── track_order.html
│   └── delivery.html
│
├── static/
│   └── style.css
│
├── documentation/
│   └── architecture-explanation.md
│
├── diagrams/
│
└── screenshots/
```

## 6. Installation and Execution

### Step 1: Clone the Repository

```bash
git clone https://github.com/Praneeth23-star/food-ordering-monolithic-URK24CS9049.git
```

### Step 2: Open the Project Folder

```bash
cd food-ordering-monolithic-URK24CS9049
```

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
python app.py
```

### Step 5: Open in Browser

```text
http://127.0.0.1:5000
```

## 7. Database Tables

The application uses SQLite with the following tables:

- users
- restaurants
- menu
- cart
- orders
- order_items
- payments
- tracking
- delivery

## 8. Advantages of Monolithic Architecture

- Simple to develop and understand.
- All modules are maintained in one application.
- Easy communication between modules.
- Uses a shared database.
- Suitable for small-scale applications and academic projects.

## 9. Limitations

- The application is deployed as one unit.
- Scaling individual modules independently is difficult.
- A failure in the main application can affect all features.
- Maintenance becomes more difficult as the application grows.

## 10. Future Enhancements

- Integrate a real payment gateway.
- Add administrator authentication.
- Add restaurant and menu management dashboards.
- Implement live delivery tracking.
- Deploy the application using cloud services.
- Implement automated testing and CI/CD pipelines.

## 11. Conclusion

Foodie Express demonstrates the implementation of an online food ordering system using Monolithic Architecture. The project integrates eight major functionalities into a single Flask application with an SQLite database. It provides practical experience in web development, database management, software integration and DevOps fundamentals.
