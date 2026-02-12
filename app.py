from flask import Flask, render_template, request, redirect, url_for, flash, session
from controller.database import db        
from controller.config import config
from controller.models import User, Role, UserRole
from werkzeug.security import generate_password_hash # Import this for initial role setup

app = Flask(__name__)
app.config.from_object(config)
db.init_app(app)

# Ensure 'secret_key' is set in your config for flashing messages
app.config['SECRET_KEY'] = 'your_secret_key_here' # IMPORTANT: Change this to a strong, random key

with app.app_context():
    db.create_all()

    roles = [
        {"role_id": 1, "name": "admin"},
        {"role_id": 2, "name": "Teacher"},
        {"role_id": 3, "name": "Student"}
    ]

    for r in roles:
        existing_role = db.session.get(Role, r["role_id"])
        if not existing_role:
            db.session.add(Role(role_id=r["role_id"], name=r["name"]))

    db.session.commit()

    admin_email = "admin@gmail.com"

    existing_admin = User.query.filter_by(email=admin_email).first()

    if not existing_admin:
        admin_user = User(
            username="admin",
            email=admin_email,
            password_hash=generate_password_hash("admin")
        )
        db.session.add(admin_user)
    db.session.commit()


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        # Validation
        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return redirect(url_for('register'))

        # Check if email already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("Email already registered!", "warning")
            return redirect(url_for('register'))

        # Create new user
        new_user = User(username=username, email=email)
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful!", "success")
        return redirect(url_for('login'))

    return render_template('register.html')



# -------------------------
# Login Route
# -------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            session['user_id'] = user.user_id
            session['username'] = user.username

            flash("Login successful!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email or password", "danger")
            return redirect(url_for('login'))

    return render_template('login.html')


# -------------------------
# Dashboard (After Login)
# -------------------------
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    return render_template("dashboard.html", username=session['username'])


# -------------------------
# Logout Route
# -------------------------
@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully!", "info")
    return redirect(url_for('login'))

  
@app.route('/')
def home():
    return render_template('index.html')

        

if __name__ == "__main__":
    app.run(debug=True)
    
