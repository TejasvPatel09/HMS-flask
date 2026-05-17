import os
from flask import Flask, render_template, request, redirect, url_for, flash
from config import execute_query
from datetime import date, datetime

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'hms_super_secret_key_change_in_production')


# ══════════════════════════════════════════════════════════════
# DASHBOARD
# ══════════════════════════════════════════════════════════════
@app.route('/')
def dashboard():
    active_admissions = execute_query(
        """
        SELECT
            a.admission_id,
            a.admission_date,
            a.room_number,
            CONCAT(p.first_name, ' ', p.last_name)  AS patient_name,
            p.gender,
            p.blood_group,
            p.contact                                AS patient_contact,
            CONCAT(d.first_name, ' ', d.last_name)  AS doctor_name,
            d.specialization,
            r.room_type,
            r.daily_rate,
            DATEDIFF(CURDATE(), a.admission_date)    AS days_admitted
        FROM admissions a
        JOIN patients p ON a.patient_id  = p.patient_id
        JOIN doctors  d ON a.doctor_id   = d.doctor_id
        JOIN rooms    r ON a.room_number = r.room_number
        WHERE a.status = 'Active'
        ORDER BY a.admission_date DESC
        """,
        fetch=True
    )

    stats = {
        'total_patients':    execute_query("SELECT COUNT(*) AS c FROM patients",                                    fetch_one=True)['c'],
        'active_admissions': execute_query("SELECT COUNT(*) AS c FROM admissions WHERE status='Active'",            fetch_one=True)['c'],
        'available_rooms':   execute_query("SELECT COUNT(*) AS c FROM rooms WHERE status='Available'",              fetch_one=True)['c'],
        'total_doctors':     execute_query("SELECT COUNT(*) AS c FROM doctors",                                    fetch_one=True)['c'],
        'occupied_rooms':    execute_query("SELECT COUNT(*) AS c FROM rooms WHERE status='Occupied'",               fetch_one=True)['c'],
        'total_revenue':     execute_query("SELECT COALESCE(SUM(total_amount),0) AS t FROM billing WHERE payment_status='Paid'", fetch_one=True)['t'],
    }

    return render_template('dashboard.html', admissions=active_admissions, stats=stats)


# ══════════════════════════════════════════════════════════════
# PATIENTS
# ══════════════════════════════════════════════════════════════
@app.route('/patients')
def patients_list():
    patients = execute_query(
        "SELECT *, TIMESTAMPDIFF(YEAR, date_of_birth, CURDATE()) AS age FROM patients ORDER BY created_at DESC",
        fetch=True
    )
    return render_template('patients/list.html', patients=patients)


@app.route('/patients/add', methods=['GET', 'POST'])
def add_patient():
    if request.method == 'POST':
        f = request.form
        try:
            execute_query(
                """INSERT INTO patients
                   (first_name, last_name, date_of_birth, gender, blood_group,
                    contact, email, address,
                    emergency_contact_name, emergency_contact_phone, medical_history)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                (f['first_name'], f['last_name'], f['date_of_birth'],
                 f['gender'], f.get('blood_group') or None,
                 f['contact'], f.get('email') or None,
                 f.get('address') or None,
                 f.get('emergency_contact_name') or None,
                 f.get('emergency_contact_phone') or None,
                 f.get('medical_history') or None)
            )
            flash('Patient registered successfully!', 'success')
            return redirect(url_for('patients_list'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('patients/add.html')


# ══════════════════════════════════════════════════════════════
# DOCTORS
# ══════════════════════════════════════════════════════════════
@app.route('/doctors')
def doctors_list():
    doctors = execute_query("SELECT * FROM doctors ORDER BY first_name", fetch=True)
    return render_template('doctors/list.html', doctors=doctors)


@app.route('/doctors/add', methods=['GET', 'POST'])
def add_doctor():
    if request.method == 'POST':
        f = request.form
        try:
            execute_query(
                """INSERT INTO doctors
                   (first_name, last_name, specialization, qualification,
                    contact, email, availability_status)
                   VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                (f['first_name'], f['last_name'], f['specialization'],
                 f.get('qualification') or None, f['contact'],
                 f.get('email') or None,
                 f.get('availability_status', 'Available'))
            )
            flash('Doctor added successfully!', 'success')
            return redirect(url_for('doctors_list'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('doctors/add.html')


# ══════════════════════════════════════════════════════════════
# ROOMS
# ══════════════════════════════════════════════════════════════
@app.route('/rooms')
def rooms_list():
    rooms = execute_query("SELECT * FROM rooms ORDER BY room_type, room_number", fetch=True)
    return render_template('rooms/list.html', rooms=rooms)


# ══════════════════════════════════════════════════════════════
# ADMISSIONS
# ══════════════════════════════════════════════════════════════
@app.route('/admissions')
def admissions_list():
    admissions = execute_query(
        """
        SELECT
            a.*,
            CONCAT(p.first_name,' ',p.last_name) AS patient_name,
            CONCAT(d.first_name,' ',d.last_name) AS doctor_name,
            d.specialization,
            r.room_type,
            r.daily_rate,
            DATEDIFF(COALESCE(a.discharge_date, CURDATE()), a.admission_date) AS days_admitted
        FROM admissions a
        JOIN patients p ON a.patient_id  = p.patient_id
        JOIN doctors  d ON a.doctor_id   = d.doctor_id
        JOIN rooms    r ON a.room_number = r.room_number
        ORDER BY a.created_at DESC
        """,
        fetch=True
    )
    return render_template('admissions/list.html', admissions=admissions)


@app.route('/admissions/add', methods=['GET', 'POST'])
def add_admission():
    if request.method == 'POST':
        f = request.form
        try:
            room = execute_query(
                "SELECT status FROM rooms WHERE room_number=%s",
                (f['room_number'],), fetch_one=True
            )
            if not room or room['status'] != 'Available':
                flash('Selected room is no longer available. Please choose another.', 'danger')
            else:
                execute_query(
                    """INSERT INTO admissions
                       (patient_id, doctor_id, room_number, admission_date, notes)
                       VALUES (%s,%s,%s,%s,%s)""",
                    (f['patient_id'], f['doctor_id'], f['room_number'],
                     f['admission_date'], f.get('notes') or None)
                )
                flash('Patient admitted successfully!', 'success')
                return redirect(url_for('dashboard'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')

    patients = execute_query(
        "SELECT patient_id, first_name, last_name FROM patients ORDER BY first_name",
        fetch=True
    )
    doctors = execute_query(
        "SELECT doctor_id, first_name, last_name, specialization FROM doctors WHERE availability_status='Available' ORDER BY first_name",
        fetch=True
    )
    rooms = execute_query(
        "SELECT room_number, room_type, daily_rate, floor FROM rooms WHERE status='Available' ORDER BY room_type, room_number",
        fetch=True
    )
    return render_template('admissions/add.html', patients=patients, doctors=doctors, rooms=rooms)


@app.route('/admissions/discharge/<int:admission_id>', methods=['POST'])
def discharge_patient(admission_id):
    try:
        adm = execute_query(
            """SELECT a.*, r.daily_rate
               FROM admissions a
               JOIN rooms r ON a.room_number = r.room_number
               WHERE a.admission_id=%s""",
            (admission_id,), fetch_one=True
        )
        if not adm:
            flash('Admission record not found.', 'danger')
            return redirect(url_for('admissions_list'))

        discharge_date = request.form.get('discharge_date') or date.today().isoformat()

        # Update status → trigger will flip room to Available
        execute_query(
            "UPDATE admissions SET status='Discharged', discharge_date=%s WHERE admission_id=%s",
            (discharge_date, admission_id)
        )

        # Auto-generate billing if not present
        existing = execute_query(
            "SELECT invoice_id FROM billing WHERE admission_id=%s",
            (admission_id,), fetch_one=True
        )
        if not existing:
            adm_date = adm['admission_date']
            if isinstance(adm_date, str):
                adm_date = date.fromisoformat(adm_date)
            elif isinstance(adm_date, datetime):
                adm_date = adm_date.date()

            days         = max((date.fromisoformat(discharge_date) - adm_date).days, 1)
            room_charges = days * float(adm['daily_rate'])
            doc_charges  = 500.00

            execute_query(
                """INSERT INTO billing
                   (admission_id, room_charges, doctor_charges, medication_charges, other_charges, total_amount)
                   VALUES (%s,%s,%s,0,0,%s)""",
                (admission_id, room_charges, doc_charges, room_charges + doc_charges)
            )

        flash('Patient discharged and invoice generated!', 'success')
        return redirect(url_for('billing_invoice', admission_id=admission_id))
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        return redirect(url_for('admissions_list'))


# ══════════════════════════════════════════════════════════════
# BILLING
# ══════════════════════════════════════════════════════════════
@app.route('/billing/<int:admission_id>')
def billing_invoice(admission_id):
    invoice = execute_query(
        """
        SELECT
            b.*,
            a.admission_date, a.discharge_date, a.status AS admission_status,
            a.room_number, a.notes,
            CONCAT(p.first_name,' ',p.last_name) AS patient_name,
            TIMESTAMPDIFF(YEAR, p.date_of_birth, CURDATE()) AS patient_age,
            p.gender, p.blood_group, p.contact, p.address,
            CONCAT(d.first_name,' ',d.last_name) AS doctor_name,
            d.specialization,
            r.room_type, r.daily_rate
        FROM billing b
        JOIN admissions a ON b.admission_id = a.admission_id
        JOIN patients   p ON a.patient_id   = p.patient_id
        JOIN doctors    d ON a.doctor_id    = d.doctor_id
        JOIN rooms      r ON a.room_number  = r.room_number
        WHERE b.admission_id=%s
        """,
        (admission_id,), fetch_one=True
    )
    if not invoice:
        flash('Invoice not found.', 'warning')
        return redirect(url_for('admissions_list'))
    return render_template('billing/invoice.html', invoice=invoice)


@app.route('/billing/pay/<int:invoice_id>', methods=['POST'])
def update_payment(invoice_id):
    status = request.form.get('payment_status', 'Paid')
    execute_query(
        "UPDATE billing SET payment_status=%s, payment_date=NOW() WHERE invoice_id=%s",
        (status, invoice_id)
    )
    row = execute_query("SELECT admission_id FROM billing WHERE invoice_id=%s", (invoice_id,), fetch_one=True)
    flash('Payment status updated!', 'success')
    return redirect(url_for('billing_invoice', admission_id=row['admission_id']))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
