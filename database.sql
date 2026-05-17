-- ============================================================
-- Hospital Management System (HMS) - Database Schema
-- Version 1.0
-- ============================================================



-- ============================================================
-- TABLE: patients
-- ============================================================
CREATE TABLE IF NOT EXISTS patients (
    patient_id              INT AUTO_INCREMENT PRIMARY KEY,
    first_name              VARCHAR(100) NOT NULL,
    last_name               VARCHAR(100) NOT NULL,
    date_of_birth           DATE NOT NULL,
    gender                  ENUM('Male','Female','Other') NOT NULL,
    blood_group             ENUM('A+','A-','B+','B-','AB+','AB-','O+','O-') DEFAULT NULL,
    contact                 VARCHAR(15) NOT NULL,
    email                   VARCHAR(150) DEFAULT NULL,
    address                 TEXT DEFAULT NULL,
    emergency_contact_name  VARCHAR(200) DEFAULT NULL,
    emergency_contact_phone VARCHAR(15) DEFAULT NULL,
    medical_history         TEXT DEFAULT NULL,
    created_at              TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at              TIMESTAMP NULL DEFAULT NULL
);

-- ============================================================
-- TABLE: doctors
-- ============================================================
CREATE TABLE IF NOT EXISTS doctors (
    doctor_id           INT AUTO_INCREMENT PRIMARY KEY,
    first_name          VARCHAR(100) NOT NULL,
    last_name           VARCHAR(100) NOT NULL,
    specialization      VARCHAR(150) NOT NULL,
    qualification       VARCHAR(200) DEFAULT NULL,
    contact             VARCHAR(15) NOT NULL,
    email               VARCHAR(150) DEFAULT NULL,
    availability_status ENUM('Available','Unavailable','On Leave') DEFAULT 'Available',
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP NULL DEFAULT NULL
);

-- ============================================================
-- TABLE: rooms
-- ============================================================
CREATE TABLE IF NOT EXISTS rooms (
    room_number VARCHAR(10) PRIMARY KEY,
    room_type   ENUM('General','ICU','Private','VIP') NOT NULL,
    floor       INT NOT NULL DEFAULT 1,
    daily_rate  DECIMAL(10,2) NOT NULL,
    status      ENUM('Available','Occupied','Maintenance') DEFAULT 'Available',
    description TEXT DEFAULT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- TABLE: admissions  (Core Management Table)
-- ============================================================
CREATE TABLE IF NOT EXISTS admissions (
    admission_id   INT AUTO_INCREMENT PRIMARY KEY,
    patient_id     INT NOT NULL,
    doctor_id      INT NOT NULL,
    room_number    VARCHAR(10) NOT NULL,
    admission_date DATE NOT NULL,
    discharge_date DATE DEFAULT NULL,
    status         ENUM('Active','Discharged') DEFAULT 'Active',
    notes          TEXT DEFAULT NULL,
    created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at     TIMESTAMP NULL DEFAULT NULL,
    FOREIGN KEY (patient_id)  REFERENCES patients(patient_id) ON DELETE RESTRICT,
    FOREIGN KEY (doctor_id)   REFERENCES doctors(doctor_id)   ON DELETE RESTRICT,
    FOREIGN KEY (room_number) REFERENCES rooms(room_number)   ON DELETE RESTRICT
);

-- ============================================================
-- TABLE: billing
-- ============================================================
CREATE TABLE IF NOT EXISTS billing (
    invoice_id          INT AUTO_INCREMENT PRIMARY KEY,
    admission_id        INT NOT NULL UNIQUE,
    room_charges        DECIMAL(10,2) DEFAULT 0.00,
    doctor_charges      DECIMAL(10,2) DEFAULT 0.00,
    medication_charges  DECIMAL(10,2) DEFAULT 0.00,
    other_charges       DECIMAL(10,2) DEFAULT 0.00,
    total_amount        DECIMAL(10,2) DEFAULT 0.00,
    payment_status      ENUM('Pending','Partial','Paid') DEFAULT 'Pending',
    payment_date        TIMESTAMP NULL DEFAULT NULL,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP NULL DEFAULT NULL,
    FOREIGN KEY (admission_id) REFERENCES admissions(admission_id) ON DELETE CASCADE
);

-- ============================================================
-- TRIGGERS: Dynamic Room Status Management
-- ============================================================
DELIMITER $$

CREATE TRIGGER after_admission_insert
AFTER INSERT ON admissions
FOR EACH ROW
BEGIN
    IF NEW.status = 'Active' THEN
        UPDATE rooms SET status = 'Occupied' WHERE room_number = NEW.room_number;
    END IF;
END$$

CREATE TRIGGER after_admission_update
AFTER UPDATE ON admissions
FOR EACH ROW
BEGIN
    IF NEW.status = 'Discharged' AND OLD.status = 'Active' THEN
        UPDATE rooms SET status = 'Available' WHERE room_number = NEW.room_number;
    END IF;
END$$

CREATE TRIGGER billing_total_update
BEFORE UPDATE ON billing
FOR EACH ROW
BEGIN
    SET NEW.total_amount = NEW.room_charges + NEW.doctor_charges + NEW.medication_charges + NEW.other_charges;
END$$

DELIMITER ;

-- ============================================================
-- SAMPLE DATA
-- ============================================================
INSERT INTO doctors (first_name, last_name, specialization, qualification, contact, email, availability_status) VALUES
('Arjun',  'Mehta',  'Cardiology',     'MBBS, MD (Cardiology)',  '9876543210', 'arjun.mehta@hms.com',  'Available'),
('Priya',  'Sharma', 'Neurology',      'MBBS, DM (Neurology)',   '9876543211', 'priya.sharma@hms.com', 'Available'),
('Rajesh', 'Kumar',  'Orthopedics',    'MBBS, MS (Ortho)',       '9876543212', 'rajesh.kumar@hms.com', 'Available'),
('Anita',  'Singh',  'Pediatrics',     'MBBS, MD (Pediatrics)',  '9876543213', 'anita.singh@hms.com',  'Available'),
('Vikram', 'Patel',  'General Surgery','MBBS, MS (Surgery)',     '9876543214', 'vikram.patel@hms.com', 'On Leave');

INSERT INTO rooms (room_number, room_type, floor, daily_rate, status) VALUES
('101',    'General', 1, 500.00,  'Available'),
('102',    'General', 1, 500.00,  'Available'),
('103',    'General', 1, 500.00,  'Available'),
('201',    'Private', 2, 1500.00, 'Available'),
('202',    'Private', 2, 1500.00, 'Available'),
('301',    'VIP',     3, 3000.00, 'Available'),
('302',    'VIP',     3, 3000.00, 'Available'),
('ICU-01', 'ICU',     1, 5000.00, 'Available'),
('ICU-02', 'ICU',     1, 5000.00, 'Available'),
('ICU-03', 'ICU',     1, 5000.00, 'Available');

INSERT INTO patients (first_name, last_name, date_of_birth, gender, blood_group, contact, email, address, emergency_contact_name, emergency_contact_phone, medical_history) VALUES
('Ravi',   'Verma',  '1985-03-15', 'Male',   'O+', '9812345678', 'ravi.verma@email.com',   '12 MG Road, Delhi',       'Sunita Verma', '9812345679', 'Hypertension, Type 2 Diabetes'),
('Sunita', 'Gupta',  '1990-07-22', 'Female', 'A+', '9823456789', 'sunita.gupta@email.com', '45 Park Street, Mumbai',  'Ramesh Gupta', '9823456780', 'Asthma'),
('Amit',   'Joshi',  '1978-11-08', 'Male',   'B+', '9834567890', 'amit.joshi@email.com',   '78 Civil Lines, Pune',    'Meena Joshi',  '9834567891', 'No significant history');
