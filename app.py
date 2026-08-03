from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "clinicportal123"


# ---------------- MySQL Database Connection ----------------
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="MySQL123!",
        database="Patient_data"
    )


# ---------------- Login ----------------
@app.route('/')
def home():
    return render_template('login.html')


@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']

    if username == "admin" and password == "admin123":
        session['user'] = username
        return redirect(url_for('dashboard'))

    return "Invalid Username or Password"


# ---------------- Dashboard ----------------
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('home'))

    return render_template('dashboard.html')


# ---------------- Add Patient ----------------
@app.route('/add_patient', methods=['GET', 'POST'])
def add_patient():
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        gender = request.form['gender']
        phone = request.form['phone']
        address = request.form['address']
        disease = request.form['disease']
        appointment_date = request.form['appointment_date']

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO patients
            (name, age, gender, phone, address, disease, appointment_date)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (name, age, gender, phone, address, disease, appointment_date))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for('patients'))

    return render_template('add_patient.html')
# ---------------- View Patients ----------------
@app.route('/patients')
def patients():
    if 'user' not in session:
        return redirect(url_for('home'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM patients")
    patients = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('patients.html', patients=patients)


# ---------------- Search Patient ----------------
@app.route('/search')
def search():
    if 'user' not in session:
        return redirect(url_for('home'))

    query = request.args.get('query',"")
    patients = []

    if query:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute( """
        SELECT * FROM patients
        WHERE name LIKE %s
        OR phone LIKE %s
        """,
        (f"%{query}%", f"%{query}%")
    )
        patients = cursor.fetchall()

        cursor.close()
        conn.close()

    return render_template('search.html', patients=patients)


# ---------------- Edit Patient ----------------
@app.route('/edit_patient/<int:id>', methods=['GET','POST'])
def edit_patient(id):
    if 'user' not in session:
        return redirect(url_for('home'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM patients WHERE id=%s", (id,))
    patient = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template('edit_patient.html', patient=patient)


# ---------------- Update Patient ----------------
@app.route('/update_patient/<int:id>', methods=['POST'])
def update_patient(id):
    if 'user' not in session:
        return redirect(url_for('home'))

    name = request.form['name']
    age = request.form['age']
    gender = request.form['gender']
    phone = request.form['phone']
    address = request.form['address']
    disease = request.form['disease']
    appointment_date = request.form['appointment_date']

    conn = get_db_connection()
    cursor = conn.cursor()

    sql = """
    UPDATE patients
    SET
        name=%s,
        age=%s,
        gender=%s,
        phone=%s,
        address=%s,
        disease=%s,
        appointment_date=%s
    WHERE id=%s
    """

    cursor.execute(sql, (
        name,
        age,
        gender,
        phone,
        address,
        disease,
        appointment_date,
        id
    ))

    conn.commit()

    cursor.close()
    conn.close()

    return redirect(url_for('patients'))


# ---------------- Delete Patient ----------------
@app.route('/delete_patient/<int:id>')
def delete_patient(id):
    if 'user' not in session:
        return redirect(url_for('home'))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM patients WHERE id=%s", (id,))
    conn.commit()

    cursor.close()
    conn.close()

    return redirect(url_for('patients'))


# ---------------- Logout ----------------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('home'))


# ---------------- Run Application ----------------
if __name__ == "__main__":
    app.run(debug=True)