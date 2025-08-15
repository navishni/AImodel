from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_mysqldb import MySQL,MySQLdb
from werkzeug.security import generate_password_hash, check_password_hash
from apps import answer_question 
app=Flask(__name__)
app.secret_key='your_very_secure_and_long_random_secret_key_here_1234567890' 

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'naviharshu'
app.config['MYSQL_DB'] = 'books'
mysql=MySQL(app)

@app.route('/')
def root():
    if session.get('logged_in'):
        return redirect(url_for('index'))
    return render_template('blackscreen.html')


@app.route('/app') 
def index():
    
    if not session.get('logged_in'):
        flash('Please log in to access the application.', 'info')
        return redirect(url_for('login_page'))

    is_logged_in = session.get('logged_in', False)
    return render_template('frontend.html', is_logged_in=is_logged_in)


@app.route('/login_page')
def login_page():
    return render_template('login.html')


@app.route('/signup_page')
def signup_page():
    return render_template('signin.html')


@app.route('/search', methods=['POST'])
def search():
    if not session.get('logged_in'):
        flash('Please log in to perform searches.', 'error')
        return redirect(url_for('login_page'))

    query = request.form.get('query')

    print(f"DEBUG (flasks.py): Received query: '{query}' (Type: {type(query)})")

    if not query or not query.strip():
        flash('Please enter a question.', 'error')
        is_logged_in = session.get('logged_in', False)
        return render_template('frontend.html', query=query, is_logged_in=is_logged_in)

    answer = answer_question(query)

    is_logged_in = session.get('logged_in', False)
    return render_template('frontend.html', answer=answer, query=query, is_logged_in=is_logged_in)

@app.route('/login', methods=['POST'])
def login():
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    if request.method == 'POST':
        print(request.form)

        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            flash('Email and password are required!', 'error')
            return redirect(url_for('login_page')) 

        sql_check_email = "SELECT * FROM userverified WHERE email = %s"
        cur.execute(sql_check_email, (email,))
        user_data = cur.fetchone()

        if user_data:
            if check_password_hash(user_data['password'], password):
                session['logged_in'] = True
                session['user_email'] = user_data['email']
                flash('Welcome back!', 'success')
                return redirect(url_for('index')) 
            else:
                flash('Invalid email or password.', 'error')
                return redirect(url_for('login_page')) 
        else:
            flash('Invalid email or password.', 'error')
            return redirect(url_for('login_page')) 
        cur.close()
    return redirect(url_for('login_page')) 

@app.route('/signup', methods=['POST'])
def signup():
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    if request.method == 'POST':
        print(request.form)

        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if not all([name, email, password, confirm_password]):
            flash('All fields are required!', 'error')
            return redirect(url_for('signup_page'))

        sql_check_email = "SELECT COUNT(*) FROM userverified WHERE email = %s"
        cur.execute(sql_check_email, (email,))
        if cur.fetchone()['COUNT(*)'] > 0:
            flash('Email already registered. Please log in.', 'error')
            return redirect(url_for('login_page')) 

        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('signup_page'))

        if len(password) < 8:
            flash('Password must be at least 8 characters long.', 'error')
            return redirect(url_for('signup_page'))

        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        cur.execute("INSERT INTO userverified (name, email, password) VALUES (%s, %s, %s)", (name, email, hashed_password))
        mysql.connection.commit()
        cur.close()

        print(f"✅ Signup successful for: {email}")
        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login_page'))
    return redirect(url_for('signup_page'))

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    session.pop('user_email', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('root'))

if __name__ == '__main__':
    app.run(debug=True)