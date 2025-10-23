from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import mysql.connector
from pymongo import MongoClient
from flask_cors import CORS
from bson.objectid import ObjectId
from datetime import datetime
from flask import flash, get_flashed_messages
from datetime import datetime
import os
from werkzeug.utils import secure_filename
from datetime import timedelta






# MySQL Database Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",      
    password="",       
    database="car"
)




app = Flask(__name__, template_folder='templates', static_folder='frontend/static')
app.secret_key = 'your_secret_key_here'  # Put this at the top, after creating app
app.permanent_session_lifetime = timedelta(days=7)  # Keep session for 7 days
CORS(app)

from werkzeug.utils import secure_filename

# Folder to store uploaded images (inside static)
UPLOAD_FOLDER = 'frontend/static/assets/img'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER



@app.route("/")
def welcome():
    return render_template("welcome.html")

@app.route('/browse')
def browse():
    return render_template('browse.html')

@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        adminusername = request.form['adminusername']
        
        password = request.form['password']
        

        cursor = db.cursor(dictionary=True)
        cursor.execute(
       "SELECT * FROM adminlogin WHERE adminusername = %s AND adminpassword = %s",
       (adminusername, password)
        )

        admin = cursor.fetchone()
        cursor.close()

        if admin:
            session['admin_logged_in'] = True
            flash('Successfully logged in to the dashboard', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Incorrect username or password', 'danger')
            return redirect(url_for('admin_login'))

    return render_template('admin_login.html')


@app.route("/admin/dashboard")
def admin_dashboard():
        cursor = db.cursor(dictionary=True)
        # 1. Total Cars
        cursor.execute("SELECT COUNT(*) AS total FROM Cars")
        total_cars = cursor.fetchone()["total"]

        # 2. Total Companies
        cursor.execute("SELECT COUNT(DISTINCT company) AS total FROM Cars")
        total_companies = cursor.fetchone()["total"]

        # 3. Total Bookings
        cursor.execute("SELECT COUNT(*) AS total FROM Bookings")
        total_bookings = cursor.fetchone()["total"]

        # 4. Total Revenue
        cursor.execute("SELECT IFNULL(SUM(total_price), 0) AS revenue FROM Bookings WHERE status='Completed'")
        total_revenue = cursor.fetchone()["revenue"]


        cursor.execute("""
            SELECT booking_id, first_name, Email_id, total_price, status, Pick_date
            FROM bookings
            ORDER BY booking_time DESC
            LIMIT 5
        """)
        recent_bookings = cursor.fetchall()

        cursor.close()

        return render_template(
            'admin_dashboard.html',
            total_cars=total_cars,
            total_companies=total_companies,
            total_bookings=total_bookings,
            total_revenue=total_revenue,
            recent_bookings=recent_bookings
        )




@app.route('/add_car', methods=['GET', 'POST'])
def add_car():
    if request.method == 'POST':
        company = request.form['company']
        model = request.form['model']
        color = request.form['color']
        vehicle_type = request.form['vehicle_type']
        fuel_type = request.form['fuel_type']
        status = request.form['status']
        dailyRentalRate = request.form['dailyRentalRate']
        YT_shot = request.form['YT_shot']
        
        # Handle image upload
        img_path_db = None
        if 'add_img' in request.files:
            file = request.files['add_img']
            if file and file.filename.strip():
                img_filename = secure_filename(file.filename)
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], img_filename)
                file.save(file_path)
                # Store relative path for HTML usage
                img_path_db = f"assets/img/{img_filename}"
        
        # Insert into DB
        sql = """
        INSERT INTO Cars (company, model, color, vehicle_type, fuel_type, status, dailyRentalRate, YT_shot, add_img)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        values = (company, model, color, vehicle_type, fuel_type, status, dailyRentalRate, YT_shot, img_path_db)
        try:
            with db.cursor() as cursor:
                cursor.execute(sql, values)
            db.commit()
            flash("Successfully added a new car in database!", "success")
        except Exception as e:
            db.rollback()
            flash(f"Error adding car: {str(e)}", "danger")

        return redirect(url_for('add_car'))

    return render_template('add_car.html')
@app.route("/update_car_list")
def update_car_list():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM cars")
    cars = cursor.fetchall()
    cursor.close()
    return render_template("update_car_list.html", cars=cars)

# Route to show edit form
@app.route("/edit_car/<int:car_id>", methods=["GET", "POST"])
def edit_car(car_id):
    cursor = db.cursor(dictionary=True)

    if request.method == "POST":
        company = request.form["company"]
        model = request.form["model"]
        color = request.form["color"]
        vehicle_type = request.form["vehicle_type"]
        fuel_type = request.form["fuel_type"]
        status = request.form["status"]
        dailyRentalRate = request.form["dailyRentalRate"]
        YT_shot = request.form["YT_shot"]

        # Handle image upload (optional)
        img_path_db = request.form.get("add_img")  # Keep old path if no new file
        if 'add_img' in request.files:
            file = request.files['add_img']
            if file and file.filename.strip():
                img_filename = secure_filename(file.filename)
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], img_filename)
                file.save(file_path)
                img_path_db = f"assets/img/{img_filename}"

        # Update the database
        cursor.execute("""
            UPDATE Cars 
            SET company=%s, model=%s, color=%s, vehicle_type=%s, fuel_type=%s,
                status=%s, dailyRentalRate=%s, YT_shot=%s, add_img=%s
            WHERE car_id=%s
        """, (company, model, color, vehicle_type, fuel_type, status,
              dailyRentalRate, YT_shot, img_path_db, car_id))
        
        db.commit()
        cursor.close()
        flash("Car details updated successfully!", "success")
        return redirect(url_for("update_car_list"))

    # Fetch car details for GET request
    cursor.execute("SELECT * FROM Cars WHERE car_id = %s", (car_id,))
    car = cursor.fetchone()
    cursor.close()
    return render_template("edit_car.html", car=car)

@app.route('/view_cars')
def view_cars():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Cars")
    cars = cursor.fetchall()
    cursor.close()
    return render_template('view_cars.html', cars=cars)


@app.route('/delete_car_list')
def delete_car_list():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Cars")
    cars = cursor.fetchall()
    cursor.close()
    return render_template('delete_car_list.html', cars=cars)

@app.route('/delete_car', methods=['POST'])
def delete_car():
    car_id = request.form['car_id']
    cursor = db.cursor()
    try:
        cursor.execute("DELETE FROM Cars WHERE car_id = %s", (car_id,))
        db.commit()
        if cursor.rowcount > 0:
            flash("Car deleted successfully!", "success")
        else:
            flash("Car not found!", "danger")
    except Exception as e:
        db.rollback()
        flash(f"Error deleting car: {str(e)}", "danger")
    finally:
        cursor.close()
    return redirect(url_for('delete_car_list'))



@app.route('/browse/explorecars')
def browse_explorecars():
    return render_template('explore.html')  # Renders the car brand UI


@app.route('/browse/<company_name>')
def browse_by_company(company_name):
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Cars WHERE company = %s", (company_name,))
    cars = cursor.fetchall()
    cursor.close()
    return render_template('browse_by_company.html', company=company_name, cars=cars)



@app.route('/car/<int:car_id>')
def car_details(car_id):
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Cars WHERE car_id = %s", (car_id,))
    car = cursor.fetchone()
    cursor.close()

    if not car:
        return "Car not found", 404
    
    return render_template('car_details.html', car=car)




@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if not username or not password:
            flash('Username and password required.', 'warning')
            return redirect(url_for('register'))

        cur = db.cursor(dictionary=True)
        cur.execute("SELECT Customer_id FROM customeraccounts WHERE C_username=%s", (username,))
        exists = cur.fetchone()
        if exists:
            cur.close()
            flash('Username already exists. Please login.', 'warning')
            return redirect(url_for('login'))

        cur.execute("INSERT INTO customeraccounts (C_username, Password) VALUES (%s, %s)", (username, password))
        db.commit()
        cur.close()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    # support redirecting back to where the user came from
    next_url = request.args.get('next', '')  # e.g. /booking_form/6
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        next_url = request.form.get('next', '')

        cur = db.cursor(dictionary=True)
        cur.execute(
            "SELECT Customer_id, C_username FROM customeraccounts WHERE C_username=%s AND Password=%s",
            (username, password)
        )
        user = cur.fetchone()
        cur.close()

        if user:
            session['user_id'] = user['Customer_id']
            session['username'] = user['C_username']
            flash('Login successful!', 'success')
            # Go to 'next' if present, else profile
            return redirect(next_url or url_for('profile'))
        else:
            flash('Invalid credentials', 'danger')
            return redirect(url_for('login', next=next_url))

    return render_template('login.html', next=next_url)


@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))


@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM bookings WHERE Customer_id=%s ORDER BY booking_time DESC", (session['user_id'],))
    bookings = cur.fetchall()
    cur.close()
    return render_template('profile.html', bookings=bookings, user={'username': session['username']})

@app.route('/booking_form/<int:car_id>')
def show_booking_form(car_id):
    if 'user_id' not in session:
        # send back to login and return here after login
        return redirect(url_for('login', next=url_for('show_booking_form', car_id=car_id)))

    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM Cars WHERE car_id = %s", (car_id,))
    car = cur.fetchone()
    cur.close()
    if not car:
        return "Car not found", 404
    return render_template('booking_form.html', car=car)


# 2) Submit booking (POST)
@app.route('/book/<int:car_id>', methods=['POST'])
def book_car(car_id):
    if 'user_id' not in session:
        return redirect(url_for('login', next=url_for('show_booking_form', car_id=car_id)))

    # load car
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM Cars WHERE car_id = %s", (car_id,))
    car = cur.fetchone()
    if not car:
        cur.close()
        flash("Car not found", "danger")
        return redirect(url_for("browse_by_company", company_name='All'))

    # collect form data
    first_name = request.form["first_name"]
    last_name = request.form["last_name"]
    email = request.form["Email_id"]
    phone = request.form["Phone_no"]
    license_no = request.form["license_no"]
    pick_date_str = request.form["Pick_date"]
    return_date_str = request.form["Return_date"]
    payment = request.form["Payment"]
    driver = request.form.get("driver", "no")
    fuel = request.form.get("fuel", "no")
    fuel_quantity = int(request.form.get("fuel_quantity", 0))
    distance = int(request.form.get("distance", 0))

    # validate dates and compute price
    pick_date = datetime.strptime(pick_date_str, "%Y-%m-%d")
    return_date = datetime.strptime(return_date_str, "%Y-%m-%d")
    if return_date <= pick_date:
        cur.close()
        flash("Return date must be after pick-up date.", "warning")
        return redirect(url_for("show_booking_form", car_id=car_id))

    rental_days = (return_date - pick_date).days
    price_per_day = int(float(car.get("dailyRentalRate") or 0))
    total_price = rental_days * price_per_day
    if driver == "yes":
        total_price += rental_days * 1000
    if fuel == "yes":
        total_price += fuel_quantity * 300

    # insert booking
    cur.execute(
        """
        INSERT INTO bookings 
        (Customer_id, username, car_id, car_model, company, first_name, last_name, Email_id, Phone_no, license_no,
         Pick_date, Return_date, total_price, Payment, driver, fuel, fuel_quantity, distance, status, booking_time)
        VALUES
        (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Booked', NOW())
        """,
        (session['user_id'], session['username'], car_id, car['model'], car['company'],
         first_name, last_name, email, phone, license_no,
         pick_date_str, return_date_str, total_price, payment, driver, fuel, fuel_quantity, distance)
    )
    db.commit()
    cur.close()

    flash(f"Booking confirmed! Total Price: {total_price}", "success")
    return redirect(url_for('profile'))


@app.route('/admin/bookings')
def admin_view_bookings():
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM Bookings")   # Fetch all rows
    bookings = cursor.fetchall()

    cursor.close()

    return render_template("admin_bookings.html", bookings=bookings)

# Delete booking (Admin)





@app.route("/feedback")
def feedback_page():
    return render_template("feedback.html")


@app.route("/submit_feedback", methods=["POST"])
def submit_feedback():
    name = request.form["name"]
    feedback_text = request.form["feedback"]

    
    cursor = db.cursor()
    query = "INSERT INTO feedback (name, feedback) VALUES (%s, %s)"
    values = (name, feedback_text)
    cursor.execute(query, values)
    db.commit()
    cursor.close()


    return jsonify({"message": "Thank you for your feedback!"})

@app.route('/view_feedbacks')
def view_feedbacks():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM feedback ORDER BY created_at DESC")
    feedbacks = cursor.fetchall()
    cursor.close()
    return render_template('view_feedbacks.html', feedbacks=feedbacks)


@app.route('/adminlogout')
def adminlogout():
    # Clear the session
    session.clear()
    return redirect(url_for('browse'))  

if __name__ == "__main__":
    app.run(debug=True)