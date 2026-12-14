# Foodie Express – Monolithic Architecture Explanation

## 1. Introduction

Foodie Express is an Online Food Ordering System developed using Python Flask, HTML, CSS, JavaScript and SQLite.

The application follows Monolithic Architecture, where all the functionalities are integrated into a single application.

## 2. Architecture Overview

The system consists of three main layers:

### A. Presentation Layer

The presentation layer provides the user interface through which customers interact with the application.

Technologies used:
- HTML
- CSS
- JavaScript
- Jinja2 Templates

### B. Application Layer

The application layer is developed using Python Flask.

It contains all eight modules:

1. User Management
2. Restaurant Management
3. Menu Management
4. Shopping Cart
5. Order Management
6. Payment Management
7. Order Tracking
8. Delivery Management

All modules are integrated into a single Flask application using `app.py`.

### C. Database Layer

The database layer uses SQLite to store and manage application data.

The database contains the following tables:

- users
- restaurants
- menu
- cart
- orders
- order_items
- payments
- tracking
- delivery

All application modules communicate with the same database.

## 3. Working Process

1. The customer opens the Foodie Express application through a web browser.
2. The frontend displays the application pages.
3. Flask receives user requests and processes them.
4. The required module performs the requested operation.
5. The application reads or updates information in the SQLite database.
6. The result is returned to the customer through the frontend.

## 4. Why Monolithic Architecture?

This project uses Monolithic Architecture because all eight functionalities are developed and maintained within one Flask application.

The modules share the same application environment and database.

## 5. Advantages

- Easy to develop and understand.
- Simple application structure.
- Easy communication between modules.
- Shared database management.
- Suitable for small-scale applications.

## 6. Disadvantages

- Individual modules cannot be deployed independently.
- Scaling individual modules is difficult.
- A failure in the main application can affect the entire system.
- Maintenance can become difficult as the application grows.

## 7. Conclusion

The Foodie Express project demonstrates how multiple functionalities can be integrated into a single application using Monolithic Architecture. It provides practical knowledge of Flask development, database connectivity, application integration and software architecture.