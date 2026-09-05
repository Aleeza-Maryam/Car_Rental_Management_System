# Car Rental Management System

A full-stack Car Rental Management System built with **Flask** (Python), using **MySQL** and **MongoDB** for data storage. The platform supports both customer-facing features (browsing, booking, feedback) and an admin panel for managing cars, bookings, and feedback.

## Features

### Customer Features
- **Browse Cars** – Explore available cars, filter by company, and view detailed car information.
- **Car Booking** – Book a car through a dedicated booking form.
- **User Accounts** – Register, log in, and manage a personal profile.
- **Feedback** – Submit feedback about the service or a rental experience.

### Admin Features
- **Admin Login** – Separate authentication for administrators.
- **Admin Dashboard** – Central hub for managing the platform.
- **Manage Cars** – Add, edit, update, or delete car listings.
- **Manage Bookings** – View and manage customer bookings.
- **View Feedback** – Review feedback submitted by users.

## Tech Stack

- **Backend:** Python, Flask, Flask-CORS
- **Databases:** MySQL (`mysql-connector-python`) and MongoDB (`pymongo`)
- **Frontend:** HTML, CSS (Jinja2 templates)
- **File Uploads:** Werkzeug (`secure_filename`) for handling car image uploads
- **Session Management:** Flask sessions with configurable session lifetime (`timedelta`)

## File Structure

### Templates (`/templates`)

| File | Description |
|---|---|
| `welcome.html` | Landing/welcome page |
| `login.html` / `register.html` | Customer login and registration |
| `admin_login.html` | Admin login page |
| `admin_dashboard.html` | Admin control panel |
| `browse.html` / `browse_by_company.html` | Browse all cars or filter by rental company |
| `explore.html` | Explore available cars |
| `car_details.html` | Detailed view of a specific car |
| `booking_form.html` | Form for booking a car |
| `admin_bookings.html` | Admin view of all bookings |
| `add_car.html` / `edit_car.html` | Add or edit a car listing (admin) |
| `view_cars.html` | Admin view of all car listings |
| `update_car_list.html` / `delete_car_list.html` | Update or delete cars from the listing (admin) |
| `feedback.html` | Customer feedback submission form |
| `view_feedbacks.html` | Admin view of submitted feedback |
| `profile.html` | Customer profile page |

### Backend

- `app.py` (or similar) – Main Flask application handling routes, authentication, database connections (MySQL + MongoDB), file uploads, and session management.

## Getting Started

### Prerequisites

- Python 3.x
- MySQL Server
- MongoDB Server
- pip

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Aleeza-Maryam/Car_Rental_Management_System.git
   cd Car_Rental_Management_System
   ```

2. Install the required Python packages:
   ```bash
   pip install flask flask-cors mysql-connector-python pymongo werkzeug
   ```

3. Set up your databases:
   - **MySQL:** Create a database and the required tables (users, cars, bookings, etc.).
   - **MongoDB:** Ensure a MongoDB instance is running and update the connection URI in the app.

4. Update database credentials (MySQL host/user/password/database name, MongoDB connection string) in the main Flask application file.

5. Create an `uploads` folder (if not already present) for storing car images, and configure the upload path in the app.

6. Run the Flask application:
   ```bash
   python app.py
   ```

7. Open your browser and navigate to:
   ```
   http://127.0.0.1:5000/
   ```

## Usage

1. Visit the welcome page and choose to log in or register as a customer.
2. Browse cars by category, company, or explore all listings.
3. View detailed car information and submit a booking request.
4. Leave feedback about your experience.
5. Admins can log in separately to access the dashboard, manage car listings (add/edit/update/delete), view all bookings, and review customer feedback.

## Contributing

Contributions are welcome! Feel free to fork this repository, make improvements, and submit a pull request.

## License

This project is open source. Add your preferred license (e.g., MIT) here.
