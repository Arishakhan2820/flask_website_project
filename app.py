from flask import Flask, render_template, request, redirect, url_for, session, flash
import re
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'nexus-solutions-secret-key-2024'

# User database (in-memory)
users = {
    'admin': {
        'fullname': 'Administrator',
        'email': 'admin@nexussolutions.com',
        'password_hash': generate_password_hash('password123'),
        'created_at': '2024-01-01',
        'role': 'admin'
    }
}

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/services')
def services():
    return render_template('services.html')

@app.route('/gallery')
def gallery():
    return render_template('gallery.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        flash('Thank you for your message! We will contact you within 1-2 business hours.', 'success')
        return redirect(url_for('contact'))
    
    return render_template('contact.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('logged_in'):
        flash('You are already logged in!', 'info')
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember')
        
        # Check if fields are empty
        if not username or not password:
            flash('Please fill in all required fields', 'error')
            return render_template('login.html')
        
        # Check if user exists
        user = None
        if username in users:
            user = users[username]
        else:
            # Check by email
            for uname, data in users.items():
                if data['email'].lower() == username.lower():
                    user = data
                    username = uname
                    break
        
        # Validate credentials
        if user and check_password_hash(user['password_hash'], password):
            # Set session
            session['user'] = username
            session['logged_in'] = True
            
            if remember:
                session.permanent = True
            
            flash(f'Welcome back, {user["fullname"]}!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid username/email or password. Please try again.', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if session.get('logged_in'):
        flash('You are already logged in!', 'info')
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        # Get form data
        first_name = request.form.get('firstName', '').strip()
        last_name = request.form.get('lastName', '').strip()
        email = request.form.get('email', '').strip().lower()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirmPassword', '')
        terms = request.form.get('terms')
        newsletter = request.form.get('newsletter')
        
        # Validation
        errors = []
        
        # Name validation
        if not first_name or len(first_name) < 2:
            errors.append('First name must be at least 2 characters')
        
        if not last_name or len(last_name) < 2:
            errors.append('Last name must be at least 2 characters')
        
        # Email validation
        if not email:
            errors.append('Email is required')
        elif not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            errors.append('Please enter a valid email address')
        else:
            # Check if email already exists
            for user_data in users.values():
                if user_data['email'].lower() == email.lower():
                    errors.append('Email already registered')
                    break
        
        # Username validation
        if not username:
            errors.append('Username is required')
        elif not re.match(r'^[a-zA-Z0-9_]{3,20}$', username):
            errors.append('Username must be 3-20 characters (letters, numbers, underscores only)')
        elif username in users:
            errors.append('Username already taken')
        
        # Password validation
        if not password:
            errors.append('Password is required')
        elif len(password) < 8:
            errors.append('Password must be at least 8 characters long')
        else:
            password_errors = []
            if not re.search(r'[A-Z]', password):
                password_errors.append('uppercase letter')
            if not re.search(r'[a-z]', password):
                password_errors.append('lowercase letter')
            if not re.search(r'[0-9]', password):
                password_errors.append('number')
            if not re.search(r'[^A-Za-z0-9]', password):
                password_errors.append('special character')
            
            if password_errors:
                errors.append(f'Password must contain at least one: {", ".join(password_errors)}')
        
        # Confirm password
        if password != confirm_password:
            errors.append('Passwords do not match')
        
        # Terms validation
        if not terms:
            errors.append('You must accept the terms and conditions')
        
        # If no errors, register user
        if not errors:
            # Create user
            users[username] = {
                'fullname': f'{first_name} {last_name}',
                'email': email,
                'password_hash': generate_password_hash(password),
                'created_at': datetime.now().strftime('%Y-%m-%d'),
                'role': 'user',
                'newsletter': bool(newsletter)
            }
            
            # Auto login after registration
            session['user'] = username
            session['logged_in'] = True
            
            flash('Registration successful! Welcome to Nexus Solutions.', 'success')
            return redirect(url_for('home'))
        else:
            for error in errors:
                flash(error, 'error')
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    if 'user' in session:
        username = session['user']
        if username in users:
            flash(f'Goodbye, {users[username]["fullname"]}! You have been logged out.', 'info')
        else:
            flash('You have been logged out.', 'info')
    
    session.clear()
    return redirect(url_for('home'))

@app.context_processor
def inject_user():
    if 'user' in session:
        username = session['user']
        # Check if user still exists in users dictionary
        if username in users:
            return {
                'logged_in': True,
                'username': username,
                'user_data': users.get(username, {})
            }
        else:
            # User doesn't exist anymore, clear session
            session.clear()
            return {'logged_in': False}
    return {'logged_in': False}

if __name__ == '__main__':
    app.run(debug=True, port=5000)