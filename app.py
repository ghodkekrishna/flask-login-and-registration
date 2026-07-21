from flask import Flask, render_template, request, redirect, url_for, session
import pymysql
import re

app = Flask(__name__)

app.config.from_object('config')  # Load configuration from config.py

def get_db_connection():
    """Create and return a database connection"""
    return pymysql.connect(
        host=app.config['MYSQL_HOST'],
        port=app.config['MYSQL_PORT'],
        user=app.config['MYSQL_USER'],
        password=app.config['MYSQL_PASSWORD'],
        database=app.config['MYSQL_DB'],
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ''
    if request.method == 'POST' and 'username' in request.form and 'password' in request.form:
        username = request.form['username']
        password = request.form['password']
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            cursor.execute('SELECT * FROM accounts WHERE username = %s AND password = %s', (username, password))
            account = cursor.fetchone()
            if account:
                session['loggedin'] = True
                session['id'] = account['id']
                session['username'] = account['username']
                return render_template('index.html', msg='Logged in successfully!')
            else:
                msg = 'Incorrect username/password!'
        finally:
            cursor.close()
            connection.close()
    return render_template('login.html', msg=msg)

@app.route('/logout')
def logout():
    session.pop('loggedin', None)
    session.pop('id', None)
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    msg = ''
    if request.method == 'POST' and 'username' in request.form and 'password' in request.form and 'email' in request.form:
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            if not username or not password or not email:
                msg = 'Please fill out the form!'
            elif not re.match(r'^[A-Za-z0-9]+$', username):
                msg = 'Username must contain only letters and numbers!'
            elif not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
                msg = 'Invalid email address!'
            else:
                cursor.execute(
                    'SELECT * FROM accounts WHERE username = %s OR email = %s',
                    (username, email)
                )
                account = cursor.fetchone()
                if account:
                    msg = 'Account already exists!'
                else:
                    cursor.execute('INSERT INTO accounts VALUES (NULL, %s, %s, %s)', (username, password, email))
                    connection.commit()
                    msg = 'You have successfully registered!'
        finally:
            cursor.close()
            connection.close()
    return render_template('register.html', msg=msg)

if __name__ == '__main__':
    app.run(debug=True)