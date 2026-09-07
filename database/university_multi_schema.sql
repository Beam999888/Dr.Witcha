-- ================================================================
-- university_multi_schema.sql
-- ระบบฐานข้อมูลมหาวิทยาลัย — แยก Schema ตามระบบย่อย
-- ================================================================
-- ใช้โค้ดตารางและข้อมูลเดียวกับ university.sql ทุกประการ
-- แต่แยก schema เพื่อให้ pgAdmin ERD แสดงแยกโซนชัดเจน
--
-- วิธีดู ERD แยกตามระบบ:
--   คลิกขวาที่ schema → Generate ERD
--   เช่น คลิกขวาที่ u5_lib → Generate ERD → เห็นแค่ตารางห้องสมุด
-- ================================================================
-- core       ตารางแกนกลาง (10 ตาราง)
-- u1_reg     ทะเบียนนักศึกษา (5 ตาราง)
-- u2_enroll  ลงทะเบียนเรียน (1 ตาราง)
-- u3_grade   ผลการเรียน (4 ตาราง)
-- u4_fee     ค่าเทอม (4 ตาราง)
-- u5_lib     ห้องสมุด (11 ตาราง)
-- u6_hr      บุคลากร (32 ตาราง)
-- ================================================================

BEGIN;

-- สร้าง Schema ทั้ง 7
CREATE SCHEMA IF NOT EXISTS core;
CREATE SCHEMA IF NOT EXISTS u1_reg;
CREATE SCHEMA IF NOT EXISTS u2_enroll;
CREATE SCHEMA IF NOT EXISTS u3_grade;
CREATE SCHEMA IF NOT EXISTS u4_fee;
CREATE SCHEMA IF NOT EXISTS u5_lib;
CREATE SCHEMA IF NOT EXISTS u6_hr;


-- ################################################################
-- ##                                                            ##
-- ##   CORE : ตารางแกนกลาง (10 ตาราง)                           ##
-- ##   เป็นตารางฐานที่ทุกระบบใช้ร่วมกัน                          ##
-- ##                                                            ##
-- ################################################################

CREATE TABLE core.hr_institutes
(
    institute_id serial PRIMARY KEY,
    institute_code character varying(30) UNIQUE NOT NULL,
    institute_name character varying(150) NOT NULL,
    address text,
    established_date date
);

CREATE TABLE core.faculties
(
    faculty_id character varying(5) PRIMARY KEY,
    faculty_name character varying(100) NOT NULL,
    institute_id integer
);

CREATE TABLE core.departments
(
    department_id character varying(5) PRIMARY KEY,
    department_name character varying(100) NOT NULL,
    faculty_id character varying(5) NOT NULL
);

CREATE TABLE core.majors
(
    major_id character varying(5) PRIMARY KEY,
    major_name character varying(100) NOT NULL,
    department_id character varying(5) NOT NULL
);

CREATE TABLE core.courses
(
    course_id character varying(10) PRIMARY KEY,
    course_name character varying(100) NOT NULL,
    credits integer NOT NULL,
    department_id character varying(5)
);

CREATE TABLE core.semesters
(
    semester_id serial PRIMARY KEY,
    academic_year integer NOT NULL,
    term integer NOT NULL,
    start_date date,
    end_date date
);

CREATE TABLE core.buildings
(
    building_id character varying(5) PRIMARY KEY,
    building_name character varying(100) NOT NULL
);

CREATE TABLE core.rooms
(
    room_id character varying(10) PRIMARY KEY,
    building_id character varying(5) NOT NULL,
    capacity integer NOT NULL
);

CREATE TABLE core.students
(
    student_id character varying(10) PRIMARY KEY,
    first_name character varying(50) NOT NULL,
    last_name character varying(50) NOT NULL,
    faculty_id character varying(5),
    major_id character varying(5),
    enrollment_year integer
);

CREATE TABLE core.instructors
(
    instructor_id character varying(10) PRIMARY KEY,
    first_name character varying(50) NOT NULL,
    last_name character varying(50) NOT NULL,
    department_id character varying(5),
    email character varying(100) UNIQUE
);


-- ################################################################
-- ##                                                            ##
-- ##   U1_REG : ระบบทะเบียนนักศึกษา (5 ตาราง)                   ##
-- ##   เชื่อมต่อ: ทุกระบบ                                       ##
-- ##                                                            ##
-- ################################################################

CREATE TABLE u1_reg.prerequisites
(
    course_id character varying(10) NOT NULL,
    prerequisite_course_id character varying(10) NOT NULL,
    CONSTRAINT prerequisites_pkey PRIMARY KEY (course_id, prerequisite_course_id)
);

CREATE TABLE u1_reg.sections
(
    section_id serial PRIMARY KEY,
    course_id character varying(10) NOT NULL,
    semester_id integer NOT NULL,
    instructor_id character varying(10),
    room_id character varying(10),
    schedule_time character varying(50),
    max_seats integer NOT NULL
);

CREATE TABLE u1_reg.advisors
(
    student_id character varying(10) NOT NULL,
    instructor_id character varying(10) NOT NULL,
    CONSTRAINT advisors_pkey PRIMARY KEY (student_id)
);

CREATE TABLE u1_reg.scholarships
(
    scholarship_id serial PRIMARY KEY,
    scholarship_name character varying(100) NOT NULL,
    fund_amount numeric(10, 2) NOT NULL
);

CREATE TABLE u1_reg.student_scholarships
(
    student_id character varying(10) NOT NULL,
    scholarship_id integer NOT NULL,
    semester_id integer NOT NULL,
    awarded_date date DEFAULT CURRENT_DATE,
    CONSTRAINT student_scholarships_pkey PRIMARY KEY (student_id, scholarship_id, semester_id)
);


-- ################################################################
-- ##                                                            ##
-- ##   U2_ENROLL : ระบบลงทะเบียนเรียน (1 ตาราง)                 ##
-- ##   เชื่อมต่อ: U1, U3, U4, U6                                ##
-- ##                                                            ##
-- ################################################################

CREATE TABLE u2_enroll.enrollments
(
    enrollment_id serial PRIMARY KEY,
    student_id character varying(10) NOT NULL,
    section_id integer NOT NULL,
    course_id character varying(10) NOT NULL,
    enrollment_date date DEFAULT CURRENT_DATE,
    enrollment_status character varying(20) DEFAULT 'ENROLLED',
    -- ผลการเรียน (U3 grading fields)
    midterm_score numeric(5, 2),
    final_score numeric(5, 2),
    total_score numeric(5, 2) GENERATED ALWAYS AS (COALESCE(midterm_score, 0) + COALESCE(final_score, 0)) STORED,
    letter_grade character varying(10),
    grade_point numeric(3, 2)
);


-- ################################################################
-- ##                                                            ##
-- ##   U3_GRADE : ระบบผลการเรียน (4 ตาราง)                      ##
-- ##   เชื่อมต่อ: U1, U2, U6                                    ##
-- ##                                                            ##
-- ################################################################

CREATE TABLE u3_grade.assignments
(
    assignment_id serial PRIMARY KEY,
    section_id integer NOT NULL,
    title character varying(100) NOT NULL,
    max_score numeric(5, 2) NOT NULL,
    due_date date
);

CREATE TABLE u3_grade.student_scores
(
    score_id serial PRIMARY KEY,
    enrollment_id integer NOT NULL,
    assignment_id integer NOT NULL,
    score_obtained numeric(5, 2) NOT NULL
);

CREATE TABLE u3_grade.attendance
(
    attendance_id serial PRIMARY KEY,
    enrollment_id integer NOT NULL,
    class_date date NOT NULL,
    status character varying(10)
);

CREATE TABLE u3_grade.grade_change_logs
(
    log_id serial PRIMARY KEY,
    enrollment_id integer NOT NULL,
    old_grade character varying(10),
    new_grade character varying(10) NOT NULL,
    changed_by character varying(100) NOT NULL,
    reason text NOT NULL,
    changed_at timestamp DEFAULT CURRENT_TIMESTAMP
);


-- ################################################################
-- ##                                                            ##
-- ##   U4_FEE : ระบบค่าเทอม (4 ตาราง)                           ##
-- ##   เชื่อมต่อ: U1, U2                                        ##
-- ##                                                            ##
-- ################################################################

CREATE TABLE u4_fee.fee_types
(
    fee_type_id serial PRIMARY KEY,
    fee_name character varying(100) NOT NULL,
    description text
);

CREATE TABLE u4_fee.invoices
(
    invoice_id serial PRIMARY KEY,
    student_id character varying(10) NOT NULL,
    semester_id integer NOT NULL,
    total_amount numeric(10, 2) NOT NULL,
    issue_date date DEFAULT CURRENT_DATE,
    due_date date NOT NULL,
    is_paid boolean DEFAULT false
);

CREATE TABLE u4_fee.invoice_items
(
    item_id serial PRIMARY KEY,
    invoice_id integer NOT NULL,
    fee_type_id integer NOT NULL,
    enrollment_id integer,
    amount numeric(10, 2) NOT NULL,
    description character varying(200)
);

CREATE TABLE u4_fee.payments
(
    payment_id serial PRIMARY KEY,
    invoice_id integer NOT NULL,
    amount_paid numeric(10, 2) NOT NULL,
    payment_date timestamp DEFAULT CURRENT_TIMESTAMP,
    payment_method character varying(50)
);


-- ################################################################
-- ##                                                            ##
-- ##   U6_HR : ระบบบุคลากร (32 ตาราง)                           ##
-- ##   เชื่อมต่อ: U1, U2, U3, U5                                ##
-- ##   (สร้างก่อน U5 เพราะ U5 จะ FK มาหา U6)                    ##
-- ##                                                            ##
-- ################################################################

CREATE TABLE u6_hr.academic_ranks
(
    rank_id serial PRIMARY KEY,
    rank_name character varying(100) NOT NULL,
    abbreviation character varying(20)
);

CREATE TABLE u6_hr.employment_types
(
    employment_type_id serial PRIMARY KEY,
    type_name character varying(50) NOT NULL,
    description text
);

CREATE TABLE u6_hr.positions
(
    position_id serial PRIMARY KEY,
    position_title character varying(100) NOT NULL,
    description text,
    salary_level integer
);

CREATE TABLE u6_hr.faculty_members
(
    faculty_member_id serial PRIMARY KEY,
    employee_code character varying(30) UNIQUE NOT NULL,
    first_name character varying(50) NOT NULL,
    last_name character varying(50) NOT NULL,
    email character varying(100) UNIQUE NOT NULL,
    phone_number character varying(20),
    department_id character varying(5),
    rank_id integer,
    employment_type_id integer,
    instructor_id character varying(10),
    hire_date date NOT NULL,
    status character varying(30) DEFAULT 'Active',
    created_at timestamp DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE u6_hr.staff
(
    staff_id serial PRIMARY KEY,
    staff_code character varying(30) UNIQUE NOT NULL,
    first_name character varying(50) NOT NULL,
    last_name character varying(50) NOT NULL,
    email character varying(100) UNIQUE NOT NULL,
    phone_number character varying(20),
    department_id character varying(5),
    position_id integer,
    employment_type_id integer,
    hire_date date NOT NULL,
    status character varying(30) DEFAULT 'Active',
    created_at timestamp DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE u6_hr.employee_dependents
(
    dependent_id serial PRIMARY KEY,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    first_name character varying(50) NOT NULL,
    last_name character varying(50) NOT NULL,
    relationship character varying(50) NOT NULL,
    birth_date date,
    education_level character varying(50),
    is_eligible_benefit boolean DEFAULT true
);

CREATE TABLE u6_hr.employee_addresses
(
    address_id serial PRIMARY KEY,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    address_line1 character varying(255) NOT NULL,
    city character varying(100),
    province character varying(100),
    postal_code character varying(20),
    country character varying(100) DEFAULT 'Thailand'
);

CREATE TABLE u6_hr.employee_documents
(
    document_id serial PRIMARY KEY,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    document_type character varying(50) NOT NULL,
    file_path character varying(255) NOT NULL,
    uploaded_at timestamp DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE u6_hr.assets
(
    asset_id serial PRIMARY KEY,
    asset_code character varying(50) UNIQUE NOT NULL,
    asset_name character varying(100) NOT NULL,
    category character varying(50),
    purchase_date date,
    price numeric(10, 2)
);

CREATE TABLE u6_hr.asset_allocations
(
    allocation_id serial PRIMARY KEY,
    asset_id integer,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    assigned_date date NOT NULL,
    return_date date
);

CREATE TABLE u6_hr.attendance_logs
(
    attendance_id serial PRIMARY KEY,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    check_in timestamp,
    check_out timestamp,
    status character varying(20) DEFAULT 'Present'
);

CREATE TABLE u6_hr.performance_appraisals
(
    appraisal_id serial PRIMARY KEY,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    evaluator_id integer,
    fiscal_year integer NOT NULL,
    score numeric(5, 2),
    comments text
);

CREATE TABLE u6_hr.certifications
(
    certification_id serial PRIMARY KEY,
    cert_name character varying(150) NOT NULL,
    issuing_org character varying(100)
);

CREATE TABLE u6_hr.employee_certifications
(
    emp_cert_id serial PRIMARY KEY,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    certification_id integer,
    issue_date date,
    expire_date date
);

CREATE TABLE u6_hr.leave_types
(
    leave_type_id serial PRIMARY KEY,
    leave_name character varying(50) NOT NULL,
    max_days_per_year integer NOT NULL
);

CREATE TABLE u6_hr.leave_requests
(
    request_id serial PRIMARY KEY,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    leave_type_id integer,
    start_date date NOT NULL,
    end_date date NOT NULL,
    reason text,
    status character varying(20) DEFAULT 'Pending'
);

CREATE TABLE u6_hr.leave_approvals
(
    approval_id serial PRIMARY KEY,
    request_id integer,
    approver_id integer NOT NULL,
    approval_status character varying(30) NOT NULL,
    approval_date timestamp DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE u6_hr.salaries
(
    salary_id serial PRIMARY KEY,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    base_salary numeric(10, 2) NOT NULL,
    effective_date date NOT NULL
);

CREATE TABLE u6_hr.salary_increments
(
    increment_id serial PRIMARY KEY,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    previous_salary numeric(10, 2),
    new_salary numeric(10, 2),
    increment_date date NOT NULL,
    reason text
);

CREATE TABLE u6_hr.payroll_runs
(
    payroll_run_id serial PRIMARY KEY,
    pay_month integer NOT NULL,
    pay_year integer NOT NULL,
    payment_date date NOT NULL,
    status character varying(30) DEFAULT 'Processed'
);

CREATE TABLE u6_hr.payroll_details
(
    detail_id serial PRIMARY KEY,
    payroll_run_id integer,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    earnings numeric(10, 2) DEFAULT 0.00,
    deductions numeric(10, 2) DEFAULT 0.00,
    net_pay numeric(10, 2) NOT NULL
);

CREATE TABLE u6_hr.curricula
(
    curriculum_id serial PRIMARY KEY,
    curriculum_name character varying(150) NOT NULL,
    department_id character varying(5),
    effective_year integer
);

CREATE TABLE u6_hr.publications
(
    publication_id serial PRIMARY KEY,
    faculty_member_id integer,
    title character varying(200) NOT NULL,
    journal_name character varying(150),
    published_year integer,
    doi_link character varying(255)
);

CREATE TABLE u6_hr.research_grants
(
    grant_id serial PRIMARY KEY,
    grant_name character varying(150) NOT NULL,
    sponsor character varying(100),
    allocated_budget numeric(12, 2),
    faculty_member_id integer,
    award_year integer
);

CREATE TABLE u6_hr.committees
(
    committee_id serial PRIMARY KEY,
    committee_name character varying(150) NOT NULL,
    description text
);

CREATE TABLE u6_hr.committee_members
(
    member_id serial PRIMARY KEY,
    committee_id integer,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    role_in_committee character varying(50) DEFAULT 'Member'
);

CREATE TABLE u6_hr.internal_trainings
(
    training_id serial PRIMARY KEY,
    topic_name character varying(150) NOT NULL,
    organizer character varying(100),
    training_date date
);

CREATE TABLE u6_hr.employee_trainings
(
    emp_training_id serial PRIMARY KEY,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    training_id integer,
    status character varying(30) DEFAULT 'Completed'
);

CREATE TABLE u6_hr.exit_interviews
(
    exit_id serial PRIMARY KEY,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    resignation_date date NOT NULL,
    reason character varying(150),
    feedback text
);

CREATE TABLE u6_hr.department_budgets
(
    budget_id serial PRIMARY KEY,
    department_id character varying(5),
    fiscal_year integer NOT NULL,
    allocated_amount numeric(12, 2) NOT NULL,
    spent_amount numeric(12, 2) DEFAULT 0.00
);

CREATE TABLE u6_hr.room_bookings
(
    booking_id serial PRIMARY KEY,
    room_number character varying(50) NOT NULL,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    booking_date date NOT NULL,
    start_time time NOT NULL,
    end_time time NOT NULL,
    purpose text
);

CREATE TABLE u6_hr.emergency_contacts
(
    contact_id serial PRIMARY KEY,
    owner_type character varying(20) NOT NULL,
    owner_id integer NOT NULL,
    contact_name character varying(100) NOT NULL,
    relationship character varying(50) NOT NULL,
    phone_number character varying(20) NOT NULL
);


-- ################################################################
-- ##                                                            ##
-- ##   U5_LIB : ระบบห้องสมุด (11 ตาราง)                         ##
-- ##   เชื่อมต่อ: U1, U6                                        ##
-- ##                                                            ##
-- ################################################################

CREATE TABLE u5_lib.media_types
(
    media_type_id character varying(10) PRIMARY KEY,
    type_name character varying(100) NOT NULL
);

CREATE TABLE u5_lib.categories
(
    category_id character varying(10) PRIMARY KEY,
    dewey_code character varying(10) NOT NULL,
    category_name character varying(150) NOT NULL
);

CREATE TABLE u5_lib.resources
(
    resource_id character varying(20) PRIMARY KEY,
    title character varying(250) NOT NULL,
    author character varying(150),
    publisher character varying(150),
    publish_year integer,
    isbn character varying(30),
    category_id character varying(10),
    media_type_id character varying(10)
);

CREATE TABLE u5_lib.resource_items
(
    item_id character varying(20) PRIMARY KEY,
    resource_id character varying(20),
    location_zone character varying(100) NOT NULL,
    status character varying(30) DEFAULT 'Available'
);

CREATE TABLE u5_lib.digital_resources
(
    digital_id character varying(20) PRIMARY KEY,
    resource_id character varying(20),
    file_path_url character varying(300) NOT NULL,
    file_format character varying(20) NOT NULL,
    access_level character varying(30) NOT NULL
);

-- *** เชื่อม U5 ↔ U1 ผ่าน student_id ***
-- *** เชื่อม U5 ↔ U6 ผ่าน faculty_member_id, staff_id ***
CREATE TABLE u5_lib.members
(
    member_id character varying(20) PRIMARY KEY,
    first_name character varying(50) NOT NULL,
    last_name character varying(50) NOT NULL,
    email character varying(100) UNIQUE NOT NULL,
    phone character varying(20),
    member_type character varying(50) NOT NULL,
    faculty_department character varying(100),
    student_id character varying(10),
    hr_faculty_member_id integer,
    hr_staff_id integer
);

CREATE TABLE u5_lib.borrow_transactions
(
    transaction_id character varying(20) PRIMARY KEY,
    member_id character varying(20),
    item_id character varying(20),
    borrow_date date NOT NULL,
    due_date date NOT NULL,
    return_date date,
    status character varying(30) NOT NULL
);

CREATE TABLE u5_lib.reservations
(
    reservation_id character varying(20) PRIMARY KEY,
    member_id character varying(20),
    resource_id character varying(20),
    reserve_date date NOT NULL,
    status character varying(30) DEFAULT 'Pending'
);

CREATE TABLE u5_lib.fines
(
    fine_id character varying(20) PRIMARY KEY,
    transaction_id character varying(20),
    fine_amount decimal(10, 2) NOT NULL,
    fine_status character varying(20) DEFAULT 'Unpaid',
    payment_date date
);

CREATE TABLE u5_lib.meeting_rooms
(
    room_id character varying(10) PRIMARY KEY,
    room_name character varying(100) NOT NULL,
    capacity integer NOT NULL,
    location_floor character varying(50) NOT NULL,
    status character varying(20) DEFAULT 'Available'
);

CREATE TABLE u5_lib.room_reservations
(
    room_reservation_id character varying(20) PRIMARY KEY,
    room_id character varying(10),
    member_id character varying(20),
    booker_name character varying(100) NOT NULL,
    booker_phone character varying(20) NOT NULL,
    booking_date date NOT NULL,
    start_time time NOT NULL,
    end_time time NOT NULL,
    purpose character varying(200),
    status character varying(30) DEFAULT 'Confirmed',
    CONSTRAINT chk_lib_max_3_hours CHECK (
        end_time > start_time AND
        (end_time - start_time) <= INTERVAL '3 hours'
    )
);


-- ################################################################
-- ##                                                            ##
-- ##   FOREIGN KEY CONSTRAINTS — ข้ามระหว่าง Schema              ##
-- ##                                                            ##
-- ################################################################

-- ================================================================
-- FK: CORE ภายใน
-- ================================================================

ALTER TABLE core.faculties
    ADD CONSTRAINT fk_faculty_institute FOREIGN KEY (institute_id)
    REFERENCES core.hr_institutes (institute_id) ON DELETE SET NULL;

ALTER TABLE core.departments
    ADD CONSTRAINT fk_dept_faculty FOREIGN KEY (faculty_id)
    REFERENCES core.faculties (faculty_id) ON DELETE CASCADE;

ALTER TABLE core.majors
    ADD CONSTRAINT fk_major_dept FOREIGN KEY (department_id)
    REFERENCES core.departments (department_id) ON DELETE CASCADE;

ALTER TABLE core.courses
    ADD CONSTRAINT fk_course_dept FOREIGN KEY (department_id)
    REFERENCES core.departments (department_id) ON DELETE SET NULL;

ALTER TABLE core.rooms
    ADD CONSTRAINT fk_room_building FOREIGN KEY (building_id)
    REFERENCES core.buildings (building_id) ON DELETE CASCADE;

ALTER TABLE core.students
    ADD CONSTRAINT fk_student_faculty FOREIGN KEY (faculty_id)
    REFERENCES core.faculties (faculty_id) ON DELETE SET NULL;

ALTER TABLE core.students
    ADD CONSTRAINT fk_student_major FOREIGN KEY (major_id)
    REFERENCES core.majors (major_id) ON DELETE SET NULL;

ALTER TABLE core.instructors
    ADD CONSTRAINT fk_inst_dept FOREIGN KEY (department_id)
    REFERENCES core.departments (department_id) ON DELETE SET NULL;

-- ================================================================
-- FK: U1_REG → CORE
-- ================================================================

ALTER TABLE u1_reg.prerequisites
    ADD CONSTRAINT fk_prereq_course FOREIGN KEY (course_id)
    REFERENCES core.courses (course_id) ON DELETE CASCADE;

ALTER TABLE u1_reg.prerequisites
    ADD CONSTRAINT fk_prereq_required FOREIGN KEY (prerequisite_course_id)
    REFERENCES core.courses (course_id) ON DELETE CASCADE;

ALTER TABLE u1_reg.sections
    ADD CONSTRAINT fk_sec_course FOREIGN KEY (course_id)
    REFERENCES core.courses (course_id) ON DELETE CASCADE;

ALTER TABLE u1_reg.sections
    ADD CONSTRAINT fk_sec_semester FOREIGN KEY (semester_id)
    REFERENCES core.semesters (semester_id) ON DELETE CASCADE;

ALTER TABLE u1_reg.sections
    ADD CONSTRAINT fk_sec_instructor FOREIGN KEY (instructor_id)
    REFERENCES core.instructors (instructor_id) ON DELETE SET NULL;

ALTER TABLE u1_reg.sections
    ADD CONSTRAINT fk_sec_room FOREIGN KEY (room_id)
    REFERENCES core.rooms (room_id) ON DELETE SET NULL;

ALTER TABLE u1_reg.advisors
    ADD CONSTRAINT fk_adv_student FOREIGN KEY (student_id)
    REFERENCES core.students (student_id) ON DELETE CASCADE;

ALTER TABLE u1_reg.advisors
    ADD CONSTRAINT fk_adv_instructor FOREIGN KEY (instructor_id)
    REFERENCES core.instructors (instructor_id) ON DELETE CASCADE;

ALTER TABLE u1_reg.student_scholarships
    ADD CONSTRAINT fk_schol_student FOREIGN KEY (student_id)
    REFERENCES core.students (student_id) ON DELETE CASCADE;

ALTER TABLE u1_reg.student_scholarships
    ADD CONSTRAINT fk_schol_id FOREIGN KEY (scholarship_id)
    REFERENCES u1_reg.scholarships (scholarship_id) ON DELETE CASCADE;

ALTER TABLE u1_reg.student_scholarships
    ADD CONSTRAINT fk_schol_semester FOREIGN KEY (semester_id)
    REFERENCES core.semesters (semester_id) ON DELETE CASCADE;

-- ================================================================
-- FK: U2_ENROLL → CORE, U1_REG
-- ================================================================

ALTER TABLE u2_enroll.enrollments
    ADD CONSTRAINT fk_enroll_student FOREIGN KEY (student_id)
    REFERENCES core.students (student_id) ON DELETE CASCADE;

ALTER TABLE u2_enroll.enrollments
    ADD CONSTRAINT fk_enroll_section FOREIGN KEY (section_id)
    REFERENCES u1_reg.sections (section_id) ON DELETE CASCADE;

ALTER TABLE u2_enroll.enrollments
    ADD CONSTRAINT fk_enroll_course FOREIGN KEY (course_id)
    REFERENCES core.courses (course_id) ON DELETE CASCADE;

-- ================================================================
-- FK: U3_GRADE → U1_REG, U2_ENROLL
-- ================================================================

ALTER TABLE u3_grade.assignments
    ADD CONSTRAINT fk_assgn_section FOREIGN KEY (section_id)
    REFERENCES u1_reg.sections (section_id) ON DELETE CASCADE;

ALTER TABLE u3_grade.student_scores
    ADD CONSTRAINT fk_score_enrollment FOREIGN KEY (enrollment_id)
    REFERENCES u2_enroll.enrollments (enrollment_id) ON DELETE CASCADE;

ALTER TABLE u3_grade.student_scores
    ADD CONSTRAINT fk_score_assignment FOREIGN KEY (assignment_id)
    REFERENCES u3_grade.assignments (assignment_id) ON DELETE CASCADE;

ALTER TABLE u3_grade.attendance
    ADD CONSTRAINT fk_att_enrollment FOREIGN KEY (enrollment_id)
    REFERENCES u2_enroll.enrollments (enrollment_id) ON DELETE CASCADE;

ALTER TABLE u3_grade.grade_change_logs
    ADD CONSTRAINT fk_gradelog_enrollment FOREIGN KEY (enrollment_id)
    REFERENCES u2_enroll.enrollments (enrollment_id) ON DELETE CASCADE;

-- ================================================================
-- FK: U4_FEE → CORE, U2_ENROLL
-- ================================================================

ALTER TABLE u4_fee.invoices
    ADD CONSTRAINT fk_inv_student FOREIGN KEY (student_id)
    REFERENCES core.students (student_id) ON DELETE CASCADE;

ALTER TABLE u4_fee.invoices
    ADD CONSTRAINT fk_inv_semester FOREIGN KEY (semester_id)
    REFERENCES core.semesters (semester_id) ON DELETE CASCADE;

ALTER TABLE u4_fee.invoice_items
    ADD CONSTRAINT fk_invitem_invoice FOREIGN KEY (invoice_id)
    REFERENCES u4_fee.invoices (invoice_id) ON DELETE CASCADE;

ALTER TABLE u4_fee.invoice_items
    ADD CONSTRAINT fk_invitem_enrollment FOREIGN KEY (enrollment_id)
    REFERENCES u2_enroll.enrollments (enrollment_id) ON DELETE SET NULL;

ALTER TABLE u4_fee.invoice_items
    ADD CONSTRAINT fk_invitem_feetype FOREIGN KEY (fee_type_id)
    REFERENCES u4_fee.fee_types (fee_type_id) ON DELETE CASCADE;

ALTER TABLE u4_fee.payments
    ADD CONSTRAINT fk_pay_invoice FOREIGN KEY (invoice_id)
    REFERENCES u4_fee.invoices (invoice_id) ON DELETE CASCADE;

-- ================================================================
-- FK: U6_HR → CORE
-- ================================================================

ALTER TABLE u6_hr.faculty_members
    ADD CONSTRAINT fk_hr_fm_dept FOREIGN KEY (department_id)
    REFERENCES core.departments (department_id) ON DELETE SET NULL;

ALTER TABLE u6_hr.faculty_members
    ADD CONSTRAINT fk_hr_fm_rank FOREIGN KEY (rank_id)
    REFERENCES u6_hr.academic_ranks (rank_id) ON DELETE SET NULL;

ALTER TABLE u6_hr.faculty_members
    ADD CONSTRAINT fk_hr_fm_emptype FOREIGN KEY (employment_type_id)
    REFERENCES u6_hr.employment_types (employment_type_id) ON DELETE SET NULL;

-- *** เชื่อม U6 ↔ U1 : อาจารย์ HR → อาจารย์ทะเบียน ***
ALTER TABLE u6_hr.faculty_members
    ADD CONSTRAINT fk_hr_fm_instructor FOREIGN KEY (instructor_id)
    REFERENCES core.instructors (instructor_id) ON DELETE SET NULL;

ALTER TABLE u6_hr.staff
    ADD CONSTRAINT fk_hr_staff_dept FOREIGN KEY (department_id)
    REFERENCES core.departments (department_id) ON DELETE SET NULL;

ALTER TABLE u6_hr.staff
    ADD CONSTRAINT fk_hr_staff_position FOREIGN KEY (position_id)
    REFERENCES u6_hr.positions (position_id) ON DELETE SET NULL;

ALTER TABLE u6_hr.staff
    ADD CONSTRAINT fk_hr_staff_emptype FOREIGN KEY (employment_type_id)
    REFERENCES u6_hr.employment_types (employment_type_id) ON DELETE SET NULL;

ALTER TABLE u6_hr.asset_allocations
    ADD CONSTRAINT fk_hr_alloc_asset FOREIGN KEY (asset_id)
    REFERENCES u6_hr.assets (asset_id) ON DELETE CASCADE;

ALTER TABLE u6_hr.employee_certifications
    ADD CONSTRAINT fk_hr_empcert_cert FOREIGN KEY (certification_id)
    REFERENCES u6_hr.certifications (certification_id) ON DELETE CASCADE;

ALTER TABLE u6_hr.leave_requests
    ADD CONSTRAINT fk_hr_leave_type FOREIGN KEY (leave_type_id)
    REFERENCES u6_hr.leave_types (leave_type_id) ON DELETE SET NULL;

ALTER TABLE u6_hr.leave_approvals
    ADD CONSTRAINT fk_hr_approval_request FOREIGN KEY (request_id)
    REFERENCES u6_hr.leave_requests (request_id) ON DELETE CASCADE;

ALTER TABLE u6_hr.payroll_details
    ADD CONSTRAINT fk_hr_paydetail_run FOREIGN KEY (payroll_run_id)
    REFERENCES u6_hr.payroll_runs (payroll_run_id) ON DELETE CASCADE;

ALTER TABLE u6_hr.curricula
    ADD CONSTRAINT fk_hr_curriculum_dept FOREIGN KEY (department_id)
    REFERENCES core.departments (department_id) ON DELETE SET NULL;

ALTER TABLE u6_hr.publications
    ADD CONSTRAINT fk_hr_pub_faculty FOREIGN KEY (faculty_member_id)
    REFERENCES u6_hr.faculty_members (faculty_member_id) ON DELETE CASCADE;

ALTER TABLE u6_hr.research_grants
    ADD CONSTRAINT fk_hr_grant_faculty FOREIGN KEY (faculty_member_id)
    REFERENCES u6_hr.faculty_members (faculty_member_id) ON DELETE SET NULL;

ALTER TABLE u6_hr.committee_members
    ADD CONSTRAINT fk_hr_commember_committee FOREIGN KEY (committee_id)
    REFERENCES u6_hr.committees (committee_id) ON DELETE CASCADE;

ALTER TABLE u6_hr.employee_trainings
    ADD CONSTRAINT fk_hr_emptraining_training FOREIGN KEY (training_id)
    REFERENCES u6_hr.internal_trainings (training_id) ON DELETE CASCADE;

ALTER TABLE u6_hr.department_budgets
    ADD CONSTRAINT fk_hr_budget_dept FOREIGN KEY (department_id)
    REFERENCES core.departments (department_id) ON DELETE CASCADE;

-- ================================================================
-- FK: U5_LIB → CORE, U6_HR
-- ================================================================

ALTER TABLE u5_lib.resources
    ADD CONSTRAINT fk_lib_res_category FOREIGN KEY (category_id)
    REFERENCES u5_lib.categories (category_id) ON DELETE SET NULL;

ALTER TABLE u5_lib.resources
    ADD CONSTRAINT fk_lib_res_media_type FOREIGN KEY (media_type_id)
    REFERENCES u5_lib.media_types (media_type_id) ON DELETE SET NULL;

ALTER TABLE u5_lib.resource_items
    ADD CONSTRAINT fk_lib_item_resource FOREIGN KEY (resource_id)
    REFERENCES u5_lib.resources (resource_id) ON DELETE CASCADE;

ALTER TABLE u5_lib.digital_resources
    ADD CONSTRAINT fk_lib_digital_resource FOREIGN KEY (resource_id)
    REFERENCES u5_lib.resources (resource_id) ON DELETE CASCADE;

-- *** เชื่อม U5 ↔ U1 : สมาชิกห้องสมุด → นักศึกษา ***
ALTER TABLE u5_lib.members
    ADD CONSTRAINT fk_lib_member_student FOREIGN KEY (student_id)
    REFERENCES core.students (student_id) ON DELETE SET NULL;

-- *** เชื่อม U5 ↔ U6 : สมาชิกห้องสมุด → อาจารย์ HR ***
ALTER TABLE u5_lib.members
    ADD CONSTRAINT fk_lib_member_hr_faculty FOREIGN KEY (hr_faculty_member_id)
    REFERENCES u6_hr.faculty_members (faculty_member_id) ON DELETE SET NULL;

-- *** เชื่อม U5 ↔ U6 : สมาชิกห้องสมุด → บุคลากร HR ***
ALTER TABLE u5_lib.members
    ADD CONSTRAINT fk_lib_member_hr_staff FOREIGN KEY (hr_staff_id)
    REFERENCES u6_hr.staff (staff_id) ON DELETE SET NULL;

ALTER TABLE u5_lib.borrow_transactions
    ADD CONSTRAINT fk_lib_borrow_member FOREIGN KEY (member_id)
    REFERENCES u5_lib.members (member_id) ON DELETE SET NULL;

ALTER TABLE u5_lib.borrow_transactions
    ADD CONSTRAINT fk_lib_borrow_item FOREIGN KEY (item_id)
    REFERENCES u5_lib.resource_items (item_id) ON DELETE SET NULL;

ALTER TABLE u5_lib.reservations
    ADD CONSTRAINT fk_lib_reserve_member FOREIGN KEY (member_id)
    REFERENCES u5_lib.members (member_id) ON DELETE SET NULL;

ALTER TABLE u5_lib.reservations
    ADD CONSTRAINT fk_lib_reserve_resource FOREIGN KEY (resource_id)
    REFERENCES u5_lib.resources (resource_id) ON DELETE SET NULL;

ALTER TABLE u5_lib.fines
    ADD CONSTRAINT fk_lib_fine_transaction FOREIGN KEY (transaction_id)
    REFERENCES u5_lib.borrow_transactions (transaction_id) ON DELETE CASCADE;

ALTER TABLE u5_lib.room_reservations
    ADD CONSTRAINT fk_lib_roomres_room FOREIGN KEY (room_id)
    REFERENCES u5_lib.meeting_rooms (room_id) ON DELETE SET NULL;

ALTER TABLE u5_lib.room_reservations
    ADD CONSTRAINT fk_lib_roomres_member FOREIGN KEY (member_id)
    REFERENCES u5_lib.members (member_id) ON DELETE SET NULL;


-- ################################################################
-- ##                                                            ##
-- ##   INSERT SAMPLE DATA                                       ##
-- ##                                                            ##
-- ################################################################

-- ================================================================
-- CORE : ข้อมูลพื้นฐาน
-- ================================================================

INSERT INTO core.hr_institutes (institute_code, institute_name, address, established_date) VALUES
('SDU', 'มหาวิทยาลัยสวนดุสิต', '295 ถนนนครราชสีมา เขตดุสิต กรุงเทพฯ 10300', '1934-05-17');

INSERT INTO core.faculties (faculty_id, faculty_name, institute_id) VALUES
('FAC01', 'คณะวิทยาศาสตร์และเทคโนโลยี', 1),
('FAC02', 'คณะครุศาสตร์', 1),
('FAC03', 'คณะวิทยาการจัดการ', 1);

INSERT INTO core.departments (department_id, department_name, faculty_id) VALUES
('DEP01', 'สาขาวิทยาการคอมพิวเตอร์', 'FAC01'),
('DEP02', 'สาขาวิทยาศาสตร์สิ่งแวดล้อม', 'FAC01'),
('DEP03', 'สาขาการศึกษาปฐมวัย', 'FAC02'),
('DEP04', 'สาขาการประถมศึกษา', 'FAC02'),
('DEP05', 'สาขาการบัญชี', 'FAC03'),
('DEP06', 'สาขาการตลาด', 'FAC03');

INSERT INTO core.majors (major_id, major_name, department_id) VALUES
('MAJ01', 'วิทยาการคอมพิวเตอร์', 'DEP01'),
('MAJ02', 'วิทยาศาสตร์สิ่งแวดล้อม', 'DEP02'),
('MAJ03', 'การศึกษาปฐมวัย', 'DEP03'),
('MAJ04', 'การประถมศึกษา', 'DEP04'),
('MAJ05', 'การบัญชี', 'DEP05'),
('MAJ06', 'การตลาดดิจิทัล', 'DEP06');

INSERT INTO core.courses (course_id, course_name, credits, department_id) VALUES
('CS101', 'การเขียนโปรแกรมคอมพิวเตอร์ 1', 3, 'DEP01'),
('CS102', 'โครงสร้างข้อมูล', 3, 'DEP01'),
('CS201', 'ฐานข้อมูลเบื้องต้น', 3, 'DEP01'),
('CS202', 'การพัฒนาเว็บแอปพลิเคชัน', 3, 'DEP01'),
('ED101', 'จิตวิทยาการศึกษา', 3, 'DEP03'),
('ED201', 'หลักสูตรและการสอน', 3, 'DEP04'),
('BA101', 'หลักการบัญชี', 3, 'DEP05'),
('BA201', 'การตลาดดิจิทัล', 3, 'DEP06');

INSERT INTO core.semesters (academic_year, term, start_date, end_date) VALUES
(2026, 1, '2026-06-15', '2026-10-15'),
(2026, 2, '2026-11-01', '2027-03-01');

INSERT INTO core.buildings (building_id, building_name) VALUES
('BLD01', 'อาคารเรียนรวม 1'),
('BLD02', 'อาคารปฏิบัติการคอมพิวเตอร์');

INSERT INTO core.rooms (room_id, building_id, capacity) VALUES
('RM001', 'BLD01', 50),
('RM002', 'BLD01', 40),
('RM003', 'BLD02', 35),
('RM004', 'BLD02', 30);

INSERT INTO core.students (student_id, first_name, last_name, faculty_id, major_id, enrollment_year) VALUES
('6611011001', 'สมชาย', 'ใจดี', 'FAC01', 'MAJ01', 2023),
('6611011002', 'อารียา', 'สุขสันต์', 'FAC01', 'MAJ01', 2023),
('6611011003', 'ณัฐพงษ์', 'วงศ์สว่าง', 'FAC01', 'MAJ01', 2023),
('6611011004', 'กัลยา', 'พานิช', 'FAC03', 'MAJ05', 2023),
('6611011005', 'ปิติ', 'มีสุข', 'FAC01', 'MAJ02', 2023),
('6611011006', 'ธนากร', 'รุ่งเรือง', 'FAC02', 'MAJ03', 2023),
('6611011007', 'กิตติพงษ์', 'วงษ์สว่าง', 'FAC02', 'MAJ04', 2023),
('6611011008', 'ณิชา', 'จินดามณี', 'FAC03', 'MAJ06', 2023),
('6611011009', 'ธนกฤต', 'สุขเจริญ', 'FAC01', 'MAJ01', 2024),
('6611011010', 'ปรียาภรณ์', 'พานิชย์', 'FAC02', 'MAJ03', 2024);

INSERT INTO core.instructors (instructor_id, first_name, last_name, department_id, email) VALUES
('INS001', 'ดร.สมเกียรติ', 'รักการสอน', 'DEP01', 'somkiat@dusit.ac.th'),
('INS002', 'ผศ.ดร.วิภา', 'ศรีงาม', 'DEP03', 'wipa@dusit.ac.th'),
('INS003', 'รศ.ดร.ประภา', 'มั่นคง', 'DEP05', 'prapha@dusit.ac.th'),
('INS004', 'อ.มานพ', 'ก้าวหน้า', 'DEP01', 'manop@dusit.ac.th'),
('INS005', 'ดร.ศิริพร', 'เจริญผล', 'DEP06', 'siriporn@dusit.ac.th');

-- ================================================================
-- U1_REG : ข้อมูลทะเบียนนักศึกษา
-- ================================================================

INSERT INTO u1_reg.prerequisites (course_id, prerequisite_course_id) VALUES
('CS102', 'CS101'),
('CS201', 'CS102'),
('CS202', 'CS201');

INSERT INTO u1_reg.sections (course_id, semester_id, instructor_id, room_id, schedule_time, max_seats) VALUES
('CS101', 1, 'INS001', 'RM003', 'จ. 09:00-12:00', 35),
('CS201', 1, 'INS004', 'RM004', 'อ. 13:00-16:00', 30),
('ED101', 1, 'INS002', 'RM001', 'พ. 09:00-12:00', 50),
('BA101', 1, 'INS003', 'RM002', 'พฤ. 09:00-12:00', 40),
('CS102', 2, 'INS001', 'RM003', 'จ. 09:00-12:00', 35),
('BA201', 2, 'INS005', 'RM002', 'อ. 13:00-16:00', 40);

INSERT INTO u1_reg.advisors (student_id, instructor_id) VALUES
('6611011001', 'INS001'),
('6611011002', 'INS001'),
('6611011003', 'INS004'),
('6611011004', 'INS003'),
('6611011005', 'INS001'),
('6611011006', 'INS002'),
('6611011007', 'INS002'),
('6611011008', 'INS005'),
('6611011009', 'INS004'),
('6611011010', 'INS002');

INSERT INTO u1_reg.scholarships (scholarship_name, fund_amount) VALUES
('ทุนเรียนดี', 30000.00),
('ทุนขาดแคลน', 20000.00),
('ทุนกิจกรรม', 15000.00);

INSERT INTO u1_reg.student_scholarships (student_id, scholarship_id, semester_id) VALUES
('6611011001', 1, 1),
('6611011004', 2, 1),
('6611011006', 3, 1);

-- ================================================================
-- U2_ENROLL : ข้อมูลลงทะเบียนเรียน
-- ================================================================

INSERT INTO u2_enroll.enrollments (student_id, section_id, course_id, enrollment_date, enrollment_status, midterm_score, final_score, letter_grade, grade_point) VALUES
('6611011001', 1, 'CS101', '2026-06-10', 'ENROLLED', 45.00, 42.50, 'A', 4.00),
('6611011002', 1, 'CS101', '2026-06-10', 'ENROLLED', 38.00, 39.00, 'B+', 3.50),
('6611011003', 1, 'CS101', '2026-06-10', 'ENROLLED', 35.00, 37.00, 'B', 3.00),
('6611011001', 2, 'CS201', '2026-06-10', 'ENROLLED', 42.00, 43.00, 'A', 4.00),
('6611011002', 2, 'CS201', '2026-06-10', 'ENROLLED', 30.00, 32.00, 'C+', 2.50),
('6611011005', 2, 'CS201', '2026-06-10', 'ENROLLED', 40.00, 41.00, 'A', 4.00),
('6611011006', 3, 'ED101', '2026-06-11', 'ENROLLED', 33.00, 34.00, 'B', 3.00),
('6611011007', 3, 'ED101', '2026-06-11', 'ENROLLED', 28.00, 27.00, 'C', 2.00),
('6611011010', 3, 'ED101', '2026-06-11', 'ENROLLED', 44.00, 45.00, 'A', 4.00),
('6611011004', 4, 'BA101', '2026-06-11', 'ENROLLED', 46.00, 47.00, 'A', 4.00),
('6611011008', 4, 'BA101', '2026-06-11', 'ENROLLED', 25.00, 26.00, 'D+', 1.50),
('6611011009', 1, 'CS101', '2026-06-12', 'ENROLLED', 39.00, 38.00, 'B+', 3.50),
('6611011003', 2, 'CS201', '2026-06-10', 'ENROLLED', 22.00, 28.00, 'D', 1.00),
('6611011001', 5, 'CS102', '2026-11-01', 'ENROLLED', NULL, NULL, NULL, NULL),
('6611011008', 6, 'BA201', '2026-11-01', 'ENROLLED', NULL, NULL, NULL, NULL);

-- ================================================================
-- U3_GRADE : ข้อมูลผลการเรียน
-- ================================================================

INSERT INTO u3_grade.assignments (section_id, title, max_score, due_date) VALUES
(1, 'แบบฝึกหัด Python พื้นฐาน', 10.00, '2026-07-01'),
(1, 'โปรเจกต์ Mini Game', 20.00, '2026-08-15'),
(1, 'รายงานกลุ่ม Algorithm', 15.00, '2026-09-01'),
(2, 'ออกแบบ ER Diagram', 15.00, '2026-07-15'),
(2, 'โปรเจกต์ฐานข้อมูล', 25.00, '2026-09-01'),
(3, 'รายงานจิตวิทยาเด็ก', 20.00, '2026-08-01'),
(4, 'แบบฝึกหัดบัญชี', 10.00, '2026-07-15');

INSERT INTO u3_grade.student_scores (enrollment_id, assignment_id, score_obtained) VALUES
(1, 1, 9.50), (1, 2, 18.00), (1, 3, 14.00),
(2, 1, 7.00), (2, 2, 15.00), (2, 3, 12.00),
(3, 1, 6.50), (3, 2, 14.00), (3, 3, 11.00),
(4, 4, 13.00), (4, 5, 22.00),
(5, 4, 10.00), (5, 5, 18.00),
(7, 6, 16.00),
(8, 6, 12.00),
(10, 7, 9.00),
(11, 7, 5.00);

INSERT INTO u3_grade.attendance (enrollment_id, class_date, status) VALUES
(1, '2026-06-22', 'Present'), (1, '2026-06-29', 'Present'), (1, '2026-07-06', 'Present'),
(2, '2026-06-22', 'Present'), (2, '2026-06-29', 'Absent'),  (2, '2026-07-06', 'Present'),
(3, '2026-06-22', 'Present'), (3, '2026-06-29', 'Present'), (3, '2026-07-06', 'Late'),
(7, '2026-06-24', 'Present'), (7, '2026-07-01', 'Present'),
(10, '2026-06-25', 'Present'), (10, '2026-07-02', 'Present');

INSERT INTO u3_grade.grade_change_logs (enrollment_id, old_grade, new_grade, changed_by, reason) VALUES
(8, 'D', 'C', 'INS002', 'ตรวจให้คะแนนกิจกรรมเพิ่ม');

-- ================================================================
-- U4_FEE : ข้อมูลค่าเทอม
-- ================================================================

INSERT INTO u4_fee.fee_types (fee_name, description) VALUES
('ค่าหน่วยกิต', 'ค่าหน่วยกิตตามรายวิชาที่ลงทะเบียน'),
('ค่าบำรุงการศึกษา', 'ค่าบำรุงมหาวิทยาลัย'),
('ค่าธรรมเนียมแรกเข้า', 'ค่าธรรมเนียมสำหรับนักศึกษาใหม่');

INSERT INTO u4_fee.invoices (student_id, semester_id, total_amount, issue_date, due_date, is_paid) VALUES
('6611011001', 1, 25000.00, '2026-06-01', '2026-07-15', true),
('6611011002', 1, 22000.00, '2026-06-01', '2026-07-15', true),
('6611011003', 1, 22000.00, '2026-06-01', '2026-07-15', false),
('6611011004', 1, 18000.00, '2026-06-01', '2026-07-15', true),
('6611011005', 1, 18000.00, '2026-06-01', '2026-07-15', true);

INSERT INTO u4_fee.invoice_items (invoice_id, fee_type_id, enrollment_id, amount, description) VALUES
(1, 1, 1, 4500.00, 'CS101 การเขียนโปรแกรม 1 (3 หน่วยกิต)'),
(1, 1, 4, 4500.00, 'CS201 ฐานข้อมูลเบื้องต้น (3 หน่วยกิต)'),
(1, 2, NULL, 16000.00, 'ค่าบำรุงการศึกษา ภาค 1/2026'),
(2, 1, 2, 4500.00, 'CS101 การเขียนโปรแกรม 1 (3 หน่วยกิต)'),
(2, 1, 5, 4500.00, 'CS201 ฐานข้อมูลเบื้องต้น (3 หน่วยกิต)'),
(2, 2, NULL, 13000.00, 'ค่าบำรุงการศึกษา ภาค 1/2026'),
(4, 1, 10, 4500.00, 'BA101 หลักการบัญชี (3 หน่วยกิต)'),
(4, 2, NULL, 13500.00, 'ค่าบำรุงการศึกษา ภาค 1/2026');

INSERT INTO u4_fee.payments (invoice_id, amount_paid, payment_date, payment_method) VALUES
(1, 25000.00, '2026-06-20 10:30:00', 'โอนผ่านธนาคาร'),
(2, 22000.00, '2026-06-25 14:15:00', 'บัตรเครดิต'),
(4, 18000.00, '2026-07-01 09:00:00', 'โอนผ่านธนาคาร'),
(5, 18000.00, '2026-06-28 11:45:00', 'QR Payment');

-- ================================================================
-- U6_HR : ข้อมูลบุคลากร
-- ================================================================

INSERT INTO u6_hr.academic_ranks (rank_name, abbreviation) VALUES
('อาจารย์', 'อ.'),
('ผู้ช่วยศาสตราจารย์', 'ผศ.'),
('รองศาสตราจารย์', 'รศ.'),
('ศาสตราจารย์', 'ศ.');

INSERT INTO u6_hr.employment_types (type_name, description) VALUES
('ข้าราชการ', 'บุคลากรสายข้าราชการ'),
('พนักงานมหาวิทยาลัย', 'พนักงานประจำ'),
('พนักงานราชการ', 'พนักงานราชการ');

INSERT INTO u6_hr.positions (position_title, description, salary_level) VALUES
('นักวิชาการคอมพิวเตอร์', 'ดูแลระบบสารสนเทศ', 15),
('บรรณารักษ์', 'ดูแลห้องสมุดและทรัพยากร', 14),
('นักวิชาการศึกษา', 'ดูแลงานทะเบียนและวัดผล', 14),
('เจ้าหน้าที่บริหารงานทั่วไป', 'งานธุรการและสารบรรณ', 12),
('นักวิชาการเงินและบัญชี', 'ดูแลงานการเงิน', 14);

INSERT INTO u6_hr.faculty_members (employee_code, first_name, last_name, email, phone_number, department_id, rank_id, employment_type_id, instructor_id, hire_date, status) VALUES
('EMP-F001', 'ดร.สมเกียรติ', 'รักการสอน', 'somkiat.hr@dusit.ac.th', '0812345678', 'DEP01', 1, 2, 'INS001', '2018-06-01', 'Active'),
('EMP-F002', 'ผศ.ดร.วิภา', 'ศรีงาม', 'wipa.hr@dusit.ac.th', '0823456789', 'DEP03', 2, 1, 'INS002', '2015-01-15', 'Active'),
('EMP-F003', 'รศ.ดร.ประภา', 'มั่นคง', 'prapha.hr@dusit.ac.th', '0834567890', 'DEP05', 3, 1, 'INS003', '2010-08-01', 'Active'),
('EMP-F004', 'อ.มานพ', 'ก้าวหน้า', 'manop.hr@dusit.ac.th', '0845678901', 'DEP01', 1, 2, 'INS004', '2020-01-10', 'Active'),
('EMP-F005', 'ดร.ศิริพร', 'เจริญผล', 'siriporn.hr@dusit.ac.th', '0856789012', 'DEP06', 1, 2, 'INS005', '2019-06-01', 'Active');

INSERT INTO u6_hr.staff (staff_code, first_name, last_name, email, phone_number, department_id, position_id, employment_type_id, hire_date, status) VALUES
('EMP-S001', 'วิชัย', 'เทคโนดี', 'wichai@dusit.ac.th', '0867890123', 'DEP01', 1, 2, '2019-03-01', 'Active'),
('EMP-S002', 'สุนิสา', 'รักหนังสือ', 'sunisa@dusit.ac.th', '0878901234', 'DEP03', 2, 2, '2017-06-15', 'Active'),
('EMP-S003', 'พรทิพย์', 'ทะเบียนดี', 'porntip@dusit.ac.th', '0889012345', 'DEP01', 3, 3, '2020-01-01', 'Active'),
('EMP-S004', 'สมศักดิ์', 'มุ่งมั่น', 'somsak@dusit.ac.th', '0890123456', 'DEP05', 4, 2, '2021-03-01', 'Active'),
('EMP-S005', 'กนกวรรณ', 'บัญชีเก่ง', 'kanokwan@dusit.ac.th', '0801234567', 'DEP05', 5, 2, '2018-08-01', 'Active');

INSERT INTO u6_hr.curricula (curriculum_name, department_id, effective_year) VALUES
('หลักสูตรวิทยาศาสตรบัณฑิต สาขาวิทยาการคอมพิวเตอร์', 'DEP01', 2023),
('หลักสูตรครุศาสตรบัณฑิต สาขาการศึกษาปฐมวัย', 'DEP03', 2022),
('หลักสูตรบริหารธุรกิจบัณฑิต สาขาการบัญชี', 'DEP05', 2023);

INSERT INTO u6_hr.department_budgets (department_id, fiscal_year, allocated_amount, spent_amount) VALUES
('DEP01', 2026, 5000000.00, 1200000.00),
('DEP03', 2026, 3500000.00, 800000.00),
('DEP05', 2026, 4000000.00, 950000.00);

INSERT INTO u6_hr.publications (faculty_member_id, title, journal_name, published_year, doi_link) VALUES
(1, 'Machine Learning สำหรับการวิเคราะห์ข้อมูลนักศึกษา', 'วารสารวิทยาศาสตร์และเทคโนโลยี', 2025, 'https://doi.org/10.xxxx/ml-student-2025'),
(2, 'นวัตกรรมการจัดการเรียนรู้สำหรับเด็กปฐมวัย', 'วารสารครุศาสตร์', 2024, 'https://doi.org/10.xxxx/early-2024'),
(3, 'การพัฒนาระบบบัญชีอัจฉริยะ', 'วารสารบริหารธุรกิจ', 2025, 'https://doi.org/10.xxxx/smart-acc-2025');

INSERT INTO u6_hr.leave_types (leave_name, max_days_per_year) VALUES
('ลาป่วย', 30),
('ลากิจ', 10),
('ลาพักผ่อน', 10);

-- ================================================================
-- U5_LIB : ข้อมูลห้องสมุด
-- ================================================================

INSERT INTO u5_lib.media_types (media_type_id, type_name) VALUES
('M01', 'หนังสือเล่ม (Printed Book)'),
('M02', 'E-Book / สื่อดิจิทัล'),
('M03', 'วิทยานิพนธ์ / งานวิจัย (Thesis)'),
('M04', 'วารสารและสิ่งพิมพ์ (Journal/Periodical)'),
('M05', 'สื่อโสตทัศน์ / Audio & CD');

INSERT INTO u5_lib.categories (category_id, dewey_code, category_name) VALUES
('C000', '000', 'คอมพิวเตอร์ เทคโนโลยี และสารสนเทศ'),
('C100', '100', 'ปรัชญาและจิตวิทยา'),
('C300', '300', 'สังคมศาสตร์และการศึกษา'),
('C600', '600', 'วิทยาศาสตร์ประยุกต์และเทคโนโลยี'),
('C900', '900', 'ประวัติศาสตร์และภูมิศาสตร์');

INSERT INTO u5_lib.resources (resource_id, title, author, publisher, publish_year, isbn, category_id, media_type_id) VALUES
('RES001', 'การวิเคราะห์และออกแบบระบบฐานข้อมูล', 'อนันต์ ตั้งใจ', 'ซีเอ็ดยูเคชั่น', 2020, '978-616-081-111-0', 'C000', 'M01'),
('RES002', 'จิตวิทยาสำหรับการจัดการเรียนรู้', 'ดร.สุชาดา จิตมั่นคง', 'สำนักพิมพ์ ม.สวนดุสิต', 2022, '978-616-123-456-4', 'C100', 'M01'),
('RES003', 'นวัตกรรมการจัดการเรียนรู้ปฐมวัย (E-Book)', 'ผศ.ดร.วิภา ศรีงาม', 'สำนักพิมพ์ ม.สวนดุสิต', 2023, '978-616-123-456-3', 'C300', 'M02'),
('RES004', 'การพัฒนาเว็บแอปพลิเคชันสมัยใหม่', 'กิตติศักดิ์ ไอที', 'ซีเอ็ดยูเคชั่น', 2022, '978-616-081-222-0', 'C000', 'M01'),
('RES005', 'หลักการบัญชีเบื้องต้น', 'รศ.ดร.ประภา มั่นคง', 'สำนักพิมพ์ ม.สวนดุสิต', 2021, '978-616-123-456-5', 'C600', 'M01');

INSERT INTO u5_lib.resource_items (item_id, resource_id, location_zone, status) VALUES
('ITEM001', 'RES001', 'ชั้น 4 โซน C (คอมพิวเตอร์)', 'Available'),
('ITEM002', 'RES001', 'ชั้น 4 โซน C (คอมพิวเตอร์)', 'Borrowed'),
('ITEM003', 'RES002', 'ชั้น 3 โซน A (จิตวิทยา)', 'Available'),
('ITEM004', 'RES004', 'ชั้น 4 โซน C (คอมพิวเตอร์)', 'Borrowed'),
('ITEM005', 'RES005', 'ชั้น 2 โซน B (บัญชี)', 'Available');

INSERT INTO u5_lib.digital_resources (digital_id, resource_id, file_path_url, file_format, access_level) VALUES
('DIG001', 'RES003', 'https://owl.dusit.ac.th/ebooks/early-childhood-2023.pdf', 'PDF', 'Student Only'),
('DIG002', 'RES004', 'https://owl.dusit.ac.th/ebooks/web-dev-modern.pdf', 'PDF', 'Public');

INSERT INTO u5_lib.members (member_id, first_name, last_name, email, phone, member_type, faculty_department, student_id, hr_faculty_member_id, hr_staff_id) VALUES
('LIB-S001', 'สมชาย', 'ใจดี', 'somchai_lib@dusit.ac.th', '0812345678', 'นักศึกษาปริญญาตรี', 'คณะวิทยาศาสตร์ฯ - วิทยาการคอมพิวเตอร์', '6611011001', NULL, NULL),
('LIB-S002', 'อารียา', 'สุขสันต์', 'areeya_lib@dusit.ac.th', '0823456789', 'นักศึกษาปริญญาตรี', 'คณะวิทยาศาสตร์ฯ - วิทยาการคอมพิวเตอร์', '6611011002', NULL, NULL),
('LIB-S003', 'กัลยา', 'พานิช', 'kanlaya_lib@dusit.ac.th', '0841112233', 'นักศึกษาปริญญาตรี', 'คณะวิทยาการจัดการ - การบัญชี', '6611011004', NULL, NULL),
('LIB-S004', 'ธนากร', 'รุ่งเรือง', 'thanakorn_lib@dusit.ac.th', '0863334455', 'นักศึกษาปริญญาตรี', 'คณะครุศาสตร์ - การศึกษาปฐมวัย', '6611011006', NULL, NULL),
('LIB-F001', 'ดร.สมเกียรติ', 'รักการสอน', 'somkiat_lib@dusit.ac.th', '0874445566', 'อาจารย์', 'คณะวิทยาศาสตร์ฯ', NULL, 1, NULL),
('LIB-F002', 'ผศ.ดร.วิภา', 'ศรีงาม', 'wipa_lib@dusit.ac.th', '0845678901', 'อาจารย์', 'คณะครุศาสตร์', NULL, 2, NULL),
('LIB-T001', 'วิชัย', 'เทคโนดี', 'wichai_lib@dusit.ac.th', '0856789012', 'เจ้าหน้าที่', 'สำนักวิทยบริการฯ', NULL, NULL, 1),
('LIB-T002', 'สุนิสา', 'รักหนังสือ', 'sunisa_lib@dusit.ac.th', '0885556677', 'เจ้าหน้าที่', 'ห้องสมุด', NULL, NULL, 2);

INSERT INTO u5_lib.borrow_transactions (transaction_id, member_id, item_id, borrow_date, due_date, return_date, status) VALUES
('TRX001', 'LIB-S001', 'ITEM002', '2026-07-01', '2026-07-15', NULL, 'Borrowed'),
('TRX002', 'LIB-S002', 'ITEM004', '2026-07-05', '2026-07-19', '2026-07-18', 'Returned'),
('TRX003', 'LIB-F001', 'ITEM001', '2026-07-10', '2026-08-10', NULL, 'Borrowed'),
('TRX004', 'LIB-S003', 'ITEM005', '2026-06-20', '2026-07-04', '2026-07-10', 'Overdue'),
('TRX005', 'LIB-T001', 'ITEM003', '2026-07-15', '2026-07-29', '2026-07-28', 'Returned');

INSERT INTO u5_lib.reservations (reservation_id, member_id, resource_id, reserve_date, status) VALUES
('RSV001', 'LIB-S001', 'RES004', '2026-07-20', 'Pending'),
('RSV002', 'LIB-F002', 'RES002', '2026-07-22', 'Ready for Pickup'),
('RSV003', 'LIB-S004', 'RES003', '2026-07-25', 'Completed');

INSERT INTO u5_lib.fines (fine_id, transaction_id, fine_amount, fine_status, payment_date) VALUES
('FIN001', 'TRX004', 30.00, 'Paid', '2026-07-10');

INSERT INTO u5_lib.meeting_rooms (room_id, room_name, capacity, location_floor, status) VALUES
('ROOM01', 'ห้องกลุ่มย่อย Smart Room 1', 6, 'ชั้น 2 โซน A', 'Available'),
('ROOM02', 'ห้องกลุ่มย่อย Smart Room 2', 6, 'ชั้น 2 โซน A', 'Available'),
('ROOM03', 'ห้องประชุมสัมมนาวิจัย 1', 15, 'ชั้น 3 โซน B', 'Available');

INSERT INTO u5_lib.room_reservations (room_reservation_id, room_id, member_id, booker_name, booker_phone, booking_date, start_time, end_time, purpose, status) VALUES
('RR001', 'ROOM01', 'LIB-S001', 'สมชาย ใจดี', '0812345678', '2026-08-01', '09:00:00', '11:00:00', 'ติวสอบกลุ่มวิชาฐานข้อมูล', 'Confirmed'),
('RR002', 'ROOM03', 'LIB-F002', 'ผศ.ดร.วิภา ศรีงาม', '0845678901', '2026-08-02', '13:00:00', '16:00:00', 'ประชุมทีมวิจัยปฐมวัย', 'Confirmed'),
('RR003', 'ROOM02', 'LIB-S003', 'กัลยา พานิช', '0841112233', '2026-08-05', '10:00:00', '12:00:00', 'ทำรายงานกลุ่มวิชาบัญชี', 'Confirmed');


END;
