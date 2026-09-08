# PROGRESS WEEK 12 — SDU Student Life Hub

## 1. ข้อมูลโครงงาน

| รายการ | ข้อมูล |
|--------|--------|
| **ชื่อโครงงาน** | SDU Student Life Hub |
| **กลุ่มที่** | กลุ่มที่ 1 |
| **Tech Stack** | Next.js 16 · TypeScript · Prisma ORM · SQLite (dev) / PostgreSQL (prod) · JWT · bcrypt · Tailwind CSS v4 · Recharts · Zod · Docker |

---

## 2. รายชื่อสมาชิกและหน้าที่

| ชื่อ | รหัสนักศึกษา | หน้าที่ |
|------|--------------|---------|
| สมาชิกที่ 1 นายนิธิศ เลิศรัชต์ | 6811011662001 | Full-stack Developer, DB Design, Authentication |
| สมาชิกที่ 2 นายปภาวิน วิริยวิชาการ | 6811011662003 | Frontend (Dashboard, UI/UX), Testing |
| สมาชิกที่ 3 นายอนุกูล บุญทา | 6811011662004 | Backend API, Security (RBAC, Rate Limiting) |

---

## 3. DB (ฐานข้อมูล)

### 3.1 สถาปัตยกรรมฐานข้อมูล

| รายการ | รายละเอียด |
|--------|------------|
| **ORM** | Prisma v5.22.0 |
| **Development DB** | SQLite — ไฟล์ `prisma/dev.db` |
| **Production DB** | PostgreSQL 15 Alpine (ผ่าน Docker Compose) |
| **Schema File** | `prisma/schema.prisma` (927 บรรทัด) |
| **SQL Reference** | `database_schema.sql` (957 บรรทัด) |
| **จำนวน Models** | 42 Models |
| **จำนวน Migrations** | 3 Migrations |

### 3.2 รายการ Migrations

| # | Migration | รายละเอียด |
|---|-----------|------------|
| 1 | `20260616135905_init_sqlite` | สร้างตาราง `User` (id, email, password, role, name, studentId) |
| 2 | `20260616142153_add_task_model` | สร้างตาราง `Task` |
| 3 | `20260616143533_add_task_description` | เพิ่มคอลัมน์ `description` ในตาราง Task |

### 3.3 รายการตารางทั้งหมด (42 Models)

#### กลุ่ม A — ระบบผู้ใช้และความปลอดภัย (User & Security)

| # | Model | คอลัมน์สำคัญ | คำอธิบาย |
|---|-------|-------------|---------|
| 1 | **User** | id, email, password, role (STUDENT/TEACHER/ADMIN), name, studentId, phone, avatarUrl, department, major, year, isActive, emailVerified, failedLoginAttempts, isLocked, lockedUntil, lastLoginAt | ตารางผู้ใช้หลัก รองรับ 3 Roles |
| 2 | **LoginLog** | id, userId, username, ipAddress, userAgent, success, failureReason, location | บันทึก Login ทุกครั้ง (สำเร็จ/ล้มเหลว) |
| 3 | **PasswordReset** | id, userId, token, expiresAt, used, usedAt | Token สำหรับรีเซ็ตรหัสผ่าน |
| 4 | **EmailVerification** | id, userId, token, expiresAt, used | Token ยืนยัน Email |
| 5 | **AuditLog** | id, userId, action (CREATE/UPDATE/DELETE/LOGIN/EXPORT), entityType, entityId, oldValues, newValues, ipAddress, userAgent | บันทึกการกระทำทั้งหมดในระบบ |

#### กลุ่ม B — ระบบงานและการจัดการ (Tasks & Management)

| # | Model | คอลัมน์สำคัญ | คำอธิบาย |
|---|-------|-------------|---------|
| 6 | **Task** | id, userId, label, description, priority, category, completed, completedAt, dueDate, dueTime, reminderAt | ระบบ To-do List |
| 7 | **TaskAttachment** | id, taskId, fileName, fileUrl, fileType, fileSize | ไฟล์แนบในงาน |
| 8 | **TaskShare** | id, taskId, sharedWithUserId, permission (view/edit) | แชร์งานระหว่างผู้ใช้ |

#### กลุ่ม C — ระบบจองห้องและอุปกรณ์ (Room & Equipment Booking)

| # | Model | คอลัมน์สำคัญ | คำอธิบาย |
|---|-------|-------------|---------|
| 9 | **Room** | id, name, code, capacity, type (MEETING/STUDY/CLASSROOM/LAB/EVENT), floor, building, facilities, imageUrl, isActive, requiresApproval | รายการห้อง |
| 10 | **RoomBooking** | id, roomId, userId, title, date, startTime, endTime, purpose, attendees, status (PENDING/APPROVED/REJECTED/CANCELLED/COMPLETED), approvedBy, rejectionReason | การจองห้อง |
| 11 | **RoomBookingRecurring** | id, parentBookingId, frequency, endDate, daysOfWeek | การจองซ้ำ (รายสัปดาห์/รายเดือน) |
| 12 | **RoomAvailabilityException** | id, roomId, date, isAvailable, reason | วันปิดห้องพิเศษ |
| 13 | **Equipment** | id, name, code, type (LAPTOP/PROJECTOR/CAMERA/CABLE/AUDIO/TABLET/OTHER), brand, model, quantity, availableQuantity, location, status, requiresTraining, maxBorrowDays, lateFeePerDay | รายการอุปกรณ์ |
| 14 | **EquipmentBooking** | id, equipmentId, userId, quantity, borrowDate, returnDate, actualReturnDate, purpose, status (PENDING/APPROVED/REJECTED/BORROWED/RETURNED/OVERDUE/DAMAGED/LOST), lateFee | การยืมอุปกรณ์ |
| 15 | **EquipmentMaintenance** | id, equipmentId, maintenanceType, description, cost, performedBy, startDate, endDate, status | บันทึกซ่อมบำรุง |

#### กลุ่ม D — ระบบวิชาการ (Academic)

| # | Model | คอลัมน์สำคัญ | คำอธิบาย |
|---|-------|-------------|---------|
| 16 | **Course** | id, code, name, nameEn, description, credits, hoursPerWeek, instructorId, department, semester, schedule, roomId, maxStudents, isActive | รายวิชาที่เปิดสอน |
| 17 | **CoursePrerequisite** | id, courseId, prerequisiteCourseId, isStrict | วิชาบังคับก่อน |
| 18 | **Enrollment** | id, userId, courseId, semester, status (ACTIVE/DROPPED/COMPLETED/WITHDRAWN), grade, gradePoints, enrollmentDate, completionDate | การลงทะเบียนเรียน |
| 19 | **Attendance** | id, userId, courseId, date, status (PRESENT/LATE/ABSENT/EXCUSED), checkInTime, checkOutTime, method (QR_CODE/MANUAL/GPS/BIOMETRIC), location, notes | การเช็คชื่อเข้าเรียน |
| 20 | **CurriculumSubject** | id, courseCode, courseName, courseNameEn, credits, year, semester, type (REQUIRED/ELECTIVE/FREE_ELECTIVE/GENERAL), category, department, program | หลักสูตรรายวิชา |
| 21 | **CourseEvaluation** | id, userId, courseId, semester, teachingScore, contentScore, materialScore, assessmentScore, overallScore, strengthComment, improvementComment, isSubmitted | ประเมินการสอน |

#### กลุ่ม E — ระบบกิจกรรมและประกาศ (Activities & Announcements)

| # | Model | คอลัมน์สำคัญ | คำอธิบาย |
|---|-------|-------------|---------|
| 22 | **Activity** | id, title, titleEn, description, category (VOLUNTEER/SPORT/ACADEMIC/CULTURAL/ART/MUSIC/CAREER/OTHER), startDate, endDate, location, maxParticipants, currentParticipants, status, isFeatured, viewCount | กิจกรรมของมหาวิทยาลัย |
| 23 | **ActivityRegistration** | id, activityId, userId, status (REGISTERED/WAITLIST/CANCELLED/ATTENDED/NO_SHOW), registrationDate, attendedAt, checkInMethod | ลงทะเบียนกิจกรรม |
| 24 | **ActivityFeedback** | id, activityId, userId, rating (1-5), comment, isAnonymous | รีวิว/ให้คะแนนกิจกรรม |
| 25 | **ActivityTag** | id, name, color, description | แท็กหมวดกิจกรรม |
| 26 | **ActivityTagRelation** | activityId, tagId | ความสัมพันธ์กิจกรรม-แท็ก |
| 27 | **Announcement** | id, title, titleEn, content, summary, type (GENERAL/ACADEMIC/ADMINISTRATIVE/EVENT/EMERGENCY/SCHOLARSHIP/CAREER), priority (LOW/NORMAL/HIGH/URGENT), isPinned, isFeatured, viewCount, targetAudience, publishAt, expireAt | ประกาศข่าวสาร |
| 28 | **AnnouncementRead** | id, announcementId, userId, readAt | บันทึกการอ่านประกาศ |

#### กลุ่ม F — ระบบการเงินและบัตรนักศึกษา (Finance & Student Card)

| # | Model | คอลัมน์สำคัญ | คำอธิบาย |
|---|-------|-------------|---------|
| 29 | **Transaction** | id, userId, type (PAYMENT/REFUND/FINE/SCHOLARSHIP/GRANT/OTHER), category (TUITION/DORMITORY/LIBRARY/etc.), amount, currency (THB), paymentMethod (CASH/BANK_TRANSFER/CREDIT_CARD/MOBILE_BANKING/PROMPTPAY), status | รายการทางการเงิน |
| 30 | **StudentCard** | id, userId, cardNumber, issueDate, expiryDate, photoUrl, barcode, qrCode, isActive, isBlocked | บัตรนักศึกษาดิจิทัล |
| 31 | **StudentCardLog** | id, cardId, userId, location, action (ACCESS_GRANTED/ACCESS_DENIED/CHECK_IN/CHECK_OUT/PAYMENT) | บันทึกการใช้บัตร |

#### กลุ่ม G — ระบบสื่อสาร (Chat & Notification)

| # | Model | คอลัมน์สำคัญ | คำอธิบาย |
|---|-------|-------------|---------|
| 32 | **ChatRoom** | id, name, type (DIRECT/GROUP/COURSE/ANNOUNCEMENT), createdBy, courseId, isActive | ห้องแชท |
| 33 | **ChatRoomMember** | id, roomId, userId, role (ADMIN/MEMBER), nickname, isMuted, lastReadAt | สมาชิกห้องแชท |
| 34 | **ChatMessage** | id, roomId, senderId, type (TEXT/IMAGE/FILE/AUDIO/VIDEO/LOCATION/SYSTEM), content, fileUrl, isEdited, replyToId, isDeleted | ข้อความแชท |
| 35 | **MessageReadReceipt** | id, messageId, userId, readAt | สถานะอ่านข้อความ |
| 36 | **MessageReaction** | id, messageId, userId, emoji | Reaction ข้อความ |
| 37 | **Notification** | id, userId, type (SYSTEM/TASK/BOOKING/COURSE/ACTIVITY/CHAT/ANNOUNCEMENT/FINANCIAL), title, message, data, actionUrl, isRead, sentVia | การแจ้งเตือน |
| 38 | **NotificationPreference** | id, userId, emailEnabled, pushEnabled, smsEnabled, taskReminders, bookingReminders | ตั้งค่าการแจ้งเตือน |

#### กลุ่ม H — ระบบเอกสารและอื่น ๆ (Documents & Others)

| # | Model | คอลัมน์สำคัญ | คำอธิบาย |
|---|-------|-------------|---------|
| 39 | **Petition** | id, userId, type (GENERAL/COURSE_CANCEL/WITHDRAWAL/GRADUATION/LEAVE/OTHER), title, description, semester, status (SUBMITTED/ADVISOR_REVIEW/DEAN_REVIEW/APPROVED/REJECTED/CANCELLED) | คำร้องนักศึกษา |
| 40 | **Appointment** | id, userId, hostId, title, description, date, startTime, endTime, location, type (ADVISOR/DEPARTMENT/FINANCIAL/OTHER), status (PENDING/CONFIRMED/COMPLETED/CANCELLED/NO_SHOW), meetingUrl | นัดหมายอาจารย์ |
| 41 | **File** | id, userId, filename, originalFilename, mimeType, size, path, url, isPublic, entityType, entityId, downloadCount | จัดการไฟล์อัปโหลด |
| 42 | **SystemSetting** | id, key, value, description, isPublic, updatedBy | ตั้งค่าระบบ |

### 3.4 Database Views (6 Views)

| # | View | คำอธิบาย |
|---|------|---------|
| 1 | `v_user_dashboard` | ดึงข้อมูลสรุป Dashboard ของผู้ใช้แต่ละคน |
| 2 | `v_course_attendance` | สรุปการเข้าเรียนแต่ละวิชา |
| 3 | `v_equipment_availability` | สรุปจำนวนอุปกรณ์ที่พร้อมใช้งาน |
| 4 | `v_room_booking_calendar` | ปฏิทินการจองห้อง |
| 5 | `v_activity_stats` | สถิติกิจกรรม (ผู้เข้าร่วม, คะแนน) |
| 6 | `v_user_notifications` | รายการแจ้งเตือนของผู้ใช้ |

### 3.5 Database Triggers (11 Triggers)

| # | Trigger | การทำงาน |
|---|---------|---------|
| 1 | `trg_user_updated` | อัปเดต `updatedAt` อัตโนมัติเมื่อแก้ไข User |
| 2 | `trg_task_updated` | อัปเดต `updatedAt` อัตโนมัติเมื่อแก้ไข Task |
| 3 | `trg_room_booking_updated` | อัปเดต `updatedAt` อัตโนมัติเมื่อแก้ไข RoomBooking |
| 4 | `trg_equipment_booking_updated` | อัปเดต `updatedAt` อัตโนมัติเมื่อแก้ไข EquipmentBooking |
| 5 | `trg_activity_participant_count` | อัปเดตจำนวนผู้เข้าร่วมกิจกรรมอัตโนมัติ |
| 6 | `trg_activity_reg_cancel` | ลดจำนวนผู้เข้าร่วมเมื่อยกเลิกลงทะเบียน |
| 7 | `trg_check_room_overbooking` | ป้องกันการจองห้องซ้อนเวลากัน |
| 8 | `trg_equipment_availability_borrow` | ลดจำนวนอุปกรณ์เมื่อยืม |
| 9 | `trg_equipment_availability_return` | เพิ่มจำนวนอุปกรณ์เมื่อคืน |
| 10 | `trg_enrollment_updated` | อัปเดต `updatedAt` อัตโนมัติเมื่อแก้ไข Enrollment |
| 11 | `trg_announcement_read` | อัปเดตสถานะการอ่านประกาศ |

---

## 4. Tools (เครื่องมือที่ใช้)

### 4.1 Framework & Runtime

| เครื่องมือ | เวอร์ชัน | หน้าที่ |
|-----------|---------|---------|
| **Next.js** | 16.2.9 | Full-stack React Framework (App Router) |
| **React** | 19.2.4 | UI Library |
| **TypeScript** | 5.x (strict) | Static Type Checking |
| **Node.js** | 20.x | JavaScript Runtime |

### 4.2 Styling & UI

| เครื่องมือ | เวอร์ชัน | หน้าที่ |
|-----------|---------|---------|
| **Tailwind CSS** | v4 | Utility-first CSS Framework |
| **Lucide React** | ^1.18.0 | Icon Library (รูปแบบเดียวกับ Feather Icons) |
| **clsx** | ^2.1.1 | Conditional CSS class names |
| **tailwind-merge** | ^3.6.0 | ป้องกัน Tailwind class conflicts |
| **next-themes** | ^0.4.6 | Dark Mode / Light Mode Toggle |
| **Recharts** | ^3.9.0 | Dashboard Charts (Bar, Line, Pie, Area) |
| **Geist Font** | — | Typography หลัก (Google Fonts via next/font) |

### 4.3 Backend & Database

| เครื่องมือ | เวอร์ชัน | หน้าที่ |
|-----------|---------|---------|
| **Prisma ORM** | ^5.22.0 | Object-Relational Mapping + Migrations |
| **SQLite** | — | Development Database (ไฟล์ local) |
| **PostgreSQL** | 15 Alpine | Production Database (via Docker) |

### 4.4 Authentication & Security

| เครื่องมือ | เวอร์ชัน | หน้าที่ |
|-----------|---------|---------|
| **jose** | ^6.2.3 | JWT Token สร้าง/ตรวจสอบ (HMAC SHA-256) |
| **bcrypt** | ^6.0.0 | Password Hashing (salt rounds = 12) |
| **helmet** | ^8.2.0 | HTTP Security Headers |
| **DOMPurify** | ^3.4.10 | XSS Prevention / HTML Sanitization |
| **express-validator** | ^7.3.2 | Input Validation (Server-side) |
| **Zod** | ^4.4.3 | Schema Validation (TypeScript-first) |

### 4.5 Communication & Logging

| เครื่องมือ | เวอร์ชัน | หน้าที่ |
|-----------|---------|---------|
| **nodemailer** | ^9.0.1 | ส่ง Email (Password Reset, Verification) |
| **winston** | ^3.19.0 | Application Logging (console + file transports) |

### 4.6 DevOps & Deployment

| เครื่องมือ | เวอร์ชัน | หน้าที่ |
|-----------|---------|---------|
| **Docker** | — | Containerization (Multi-stage build, Node 20 Alpine) |
| **Docker Compose** | — | Multi-container orchestration (web + db) |
| **GitHub Actions** | — | CI/CD Pipeline (lint, security scan, build) |
| **Netlify** | — | Serverless Deployment (ใช้ `@netlify/plugin-nextjs`) |
| **ESLint** | 9.x | Code Linting + Quality |
| **PostCSS** | — | CSS Processing (Tailwind plugin) |

### 4.7 Security Scanning (CI/CD)

| เครื่องมือ | หน้าที่ |
|-----------|---------|
| **TruffleHog** | สแกนหา Secrets/API Keys ที่หลุดเข้า source code |
| **npm audit** | ตรวจ vulnerabilities ใน dependencies |
| **OWASP ZAP** (simulated) | Web application security scanning |

---

## 5. Insert Real Data Set (ข้อมูลจริงที่ใส่เข้าระบบ)

### 5.1 Seed Script — `prisma/seed.js` (417 บรรทัด)

ข้อมูลจริงทั้งหมดถูกใส่ผ่าน Prisma Seed Script โดยสามารถรันด้วยคำสั่ง:

```bash
npx prisma db seed
```

### 5.2 รายละเอียดข้อมูลที่ใส่

#### Users (ผู้ใช้ — 5 คน)

| # | ชื่อ | Email | Role | รหัสนักศึกษา |
|---|------|-------|------|-------------|
| 1 | นิธิศ เลิศรัชต์ | nitis.ler@sdu.ac.th | STUDENT | 6811011662001 |
| 2 | ปภาวิน วิริยวิชาการ | papawin.vir@sdu.ac.th | STUDENT | 6811011662003 |
| 3 | อนุกูล บุญทา | anukul.boo@sdu.ac.th | STUDENT | 6811011662004 |
| 4 | อาจารย์ สวนดุสิต | staff@sdu.ac.th | TEACHER | — |
| 5 | แอดมิน ระบบ | admin@sdu.ac.th | ADMIN | — |

> รหัสผ่านทุกคน: `password123` (hashed ด้วย bcrypt)

#### Rooms (ห้อง — 4 ห้อง)

| # | ชื่อห้อง | รหัส | ประเภท | ความจุ | ชั้น/อาคาร |
|---|---------|------|--------|-------|-----------|
| 1 | ห้องปฏิบัติการคอมพิวเตอร์ 1 | LAB-101 | LAB | 40 คน | ชั้น 1 / อาคาร IT |
| 2 | ห้องประชุมสวนดุสิต | MEET-201 | MEETING | 20 คน | ชั้น 2 / อาคารสำนักงาน |
| 3 | ห้องอ่านหนังสือ ชั้น 3 | STUDY-301 | STUDY | 30 คน | ชั้น 3 / หอสมุด |
| 4 | ห้องโถงอเนกประสงค์ | EVENT-101 | EVENT | 200 คน | ชั้น 1 / อาคารกิจกรรม |

#### Equipment (อุปกรณ์ — 4 รายการ)

| # | อุปกรณ์ | รหัส | ประเภท | ยี่ห้อ/รุ่น | จำนวน |
|---|---------|------|--------|-----------|-------|
| 1 | MacBook Pro 14" | EQ-LAP-001 | LAPTOP | Apple / MacBook Pro M3 | 10 เครื่อง |
| 2 | iPad Air | EQ-TAB-001 | TABLET | Apple / iPad Air M2 | 15 เครื่อง |
| 3 | Projector | EQ-PRJ-001 | PROJECTOR | Epson / EB-X51 | 5 เครื่อง |
| 4 | DSLR Camera | EQ-CAM-001 | CAMERA | Sony / A7 III | 3 เครื่อง |

#### Courses — ภาคเรียนปัจจุบัน (1/2568 — 4 วิชา)

| # | รหัสวิชา | ชื่อวิชา | หน่วยกิต | ผู้สอน |
|---|---------|---------|---------|--------|
| 1 | IT101 | พื้นฐานเทคโนโลยีสารสนเทศ | 3 | อาจารย์ สวนดุสิต |
| 2 | UX201 | การออกแบบ User Experience | 3 | อาจารย์ สวนดุสิต |
| 3 | DB301 | ระบบฐานข้อมูล | 3 | อาจารย์ สวนดุสิต |
| 4 | SEC401 | ความมั่นคงปลอดภัยสารสนเทศ | 3 | อาจารย์ สวนดุสิต |

#### Courses — ผลการเรียนย้อนหลัง (1/2567 — 5 วิชา)

| # | รหัสวิชา | ชื่อวิชา | หน่วยกิต | เกรด |
|---|---------|---------|---------|------|
| 1 | GE101 | ภาษาอังกฤษพื้นฐาน | 3 | A |
| 2 | GE102 | คณิตศาสตร์สำหรับคอมพิวเตอร์ | 3 | B+ |
| 3 | IT101 | เทคโนโลยีสารสนเทศเบื้องต้น | 3 | A |
| 4 | IT102 | การเขียนโปรแกรมเบื้องต้น | 3 | B+ |
| 5 | IT103 | คณิตศาสตร์ดิสครีต | 3 | B |

#### Activities (กิจกรรม — 4 กิจกรรม)

| # | ชื่อกิจกรรม | ประเภท | สถานที่ | ผู้เข้าร่วมสูงสุด |
|---|-----------|--------|--------|---------------|
| 1 | ค่ายอาสาพัฒนาชุมชน | VOLUNTEER | จังหวัดกาญจนบุรี | 50 คน |
| 2 | กีฬามหาวิทยาลัย 2568 | SPORT | สนามกีฬาสวนดุสิต | 200 คน |
| 3 | สัมมนา AI และอนาคตการศึกษา | ACADEMIC | ห้องประชุมใหญ่ | 100 คน |
| 4 | เทศกาลอาหารสวนดุสิต | CULTURAL | ลานกิจกรรม | 300 คน |

#### Announcements (ประกาศ — 3 รายการ)

| # | หัวข้อ | ประเภท | ความสำคัญ |
|---|-------|--------|---------|
| 1 | กำหนดการลงทะเบียนภาคเรียนที่ 2/2568 | ACADEMIC | HIGH |
| 2 | ทุนการศึกษาสำหรับนักศึกษาดีเด่น | SCHOLARSHIP | NORMAL |
| 3 | แจ้งปิดปรับปรุงระบบเครือข่าย | ADMINISTRATIVE | URGENT |

#### Student Cards (บัตรนักศึกษา — 3 ใบ)

| # | เจ้าของ | เลขบัตร | หมดอายุ |
|---|--------|---------|--------|
| 1 | นิธิศ เลิศรัชต์ | SDU-2568-001 | 2572 |
| 2 | ปภาวิน วิริยวิชาการ | SDU-2568-002 | 2572 |
| 3 | อนุกูล บุญทา | SDU-2568-003 | 2572 |

#### Transactions (รายการการเงิน — 4 รายการ)

| # | ผู้ใช้ | ประเภท | จำนวน (บาท) | สถานะ |
|---|-------|--------|------------|-------|
| 1 | นิธิศ | PAYMENT (TUITION) | 25,000 | COMPLETED |
| 2 | ปภาวิน | PAYMENT (TUITION) | 25,000 | COMPLETED |
| 3 | อนุกูล | PAYMENT (TUITION) | 25,000 | COMPLETED |
| 4 | นิธิศ | FINE (LIBRARY) | 50 | PENDING |

#### Curriculum Subjects (หลักสูตร — 21 รายวิชา)

ครอบคลุมปี 1–4 ของหลักสูตร IT:
- **ปี 1**: วิชาพื้นฐาน (GE) + วิชาเอกพื้นฐาน
- **ปี 2**: วิชาเอกเฉพาะ (OOP, Data Structures, UX, Web Dev)
- **ปี 3**: วิชาเอกขั้นสูง (Database, Network, Security, AI, Cloud)
- **ปี 4**: สหกิจศึกษา + โครงงาน

#### อื่น ๆ

| ข้อมูล | จำนวน |
|--------|-------|
| Tasks (งานของนักศึกษา) | 4 รายการ |
| Course Evaluations (ประเมินการสอน) | 4 รายการ (ยังไม่ส่ง) |
| Petitions (คำร้อง) | 2 รายการ (1 อนุมัติ, 1 รอพิจารณา) |
| Appointments (นัดหมาย) | 2 รายการ (1 ยืนยัน, 1 รอตอบรับ) |

---

## 6. Deploy on Host, Cloud (การ Deploy)

### 6.1 ช่องทาง Deployment ที่รองรับ

ระบบรองรับการ Deploy **3 ช่องทาง** ดังนี้:

---

### 6.1.1 Docker (Self-hosted / VPS)

**ไฟล์:** `Dockerfile` + `docker-compose.yml`

**สถาปัตยกรรม:**

```
┌─────────────────────────────────────────────┐
│              Docker Compose                  │
│                                              │
│  ┌──────────────────┐  ┌──────────────────┐ │
│  │   web (Next.js)  │  │  db (PostgreSQL)  │ │
│  │   Node 20 Alpine │  │    15 Alpine      │ │
│  │   Port: 3000     │──│   Port: 5432      │ │
│  │   Standalone     │  │   Volume: pgdata  │ │
│  └──────────────────┘  └──────────────────┘ │
│                                              │
└─────────────────────────────────────────────┘
```

**Dockerfile — Multi-stage Build:**

| Stage | รายละเอียด |
|-------|------------|
| **deps** | ติดตั้ง dependencies (`npm ci`) |
| **builder** | Build Next.js (`next build`) — standalone output |
| **runner** | Production image (Node 20 Alpine), รัน `node server.js` |

**วิธี Deploy:**

```bash
# 1. สร้างและรัน containers
docker-compose up -d

# 2. รัน migrations
docker-compose exec web npx prisma migrate deploy

# 3. Seed ข้อมูล
docker-compose exec web npx prisma db seed
```

**Docker Compose Services:**

| Service | Image | Port | Health Check |
|---------|-------|------|-------------|
| `web` | Build จาก Dockerfile | 3000:3000 | — |
| `db` | postgres:15-alpine | 5432:5432 | `pg_isready -U sduadmin` |

**Environment Variables (Production):**

| ตัวแปร | ค่า |
|--------|-----|
| `DATABASE_URL` | `postgresql://sduadmin:sdupass@db:5432/sduhub?schema=public` |
| `JWT_SECRET` | (ต้องตั้งค่าเอง — ควรยาว 32+ ตัวอักษร) |
| `NEXT_PUBLIC_APP_URL` | URL ของเว็บไซต์ |
| `SMTP_HOST` | SMTP Server (เช่น smtp.gmail.com) |
| `SMTP_PORT` | 587 |
| `SMTP_USER` | Email สำหรับส่ง |
| `SMTP_PASS` | App Password |

---

### 6.1.2 Netlify (Serverless Cloud)

**ไฟล์:** `netlify.toml`

**การตั้งค่า:**

```toml
[build]
  command = "prisma generate && next build"
  publish = ".next"

[[plugins]]
  package = "@netlify/plugin-nextjs"

[build.environment]
  NODE_VERSION = "20"
```

**URL (Production):** กำหนดใน `.env.production` → `https://sdu-student-life-hub.netlify.app`

**ขั้นตอน Deploy บน Netlify:**

1. เชื่อมต่อ GitHub Repository กับ Netlify
2. ตั้ง Environment Variables ใน Netlify Dashboard:
   - `DATABASE_URL` → ชี้ไป Neon / Supabase / Railway (PostgreSQL cloud)
   - `JWT_SECRET` → Secret key สำหรับ JWT
   - `SMTP_*` → ค่า SMTP สำหรับส่ง email
3. Deploy อัตโนมัติทุกครั้งที่ push ไป `main`

---

### 6.1.3 GitHub Actions CI/CD

**ไฟล์:** `.github/workflows/deploy.yml`

**Pipeline (3 Jobs):**

```
┌──────────────┐    ┌─────────────────┐    ┌──────────────────┐
│  lint-and-   │───▶│  security-scan  │───▶│  build-and-push  │
│  test        │    │                 │    │                  │
│              │    │  • TruffleHog   │    │  • Docker build  │
│  • npm ci    │    │  • npm audit    │    │  • push=false    │
│  • eslint    │    │  • OWASP ZAP    │    │  (ยังไม่ push    │
│              │    │    (simulated)  │    │   ไป registry)   │
└──────────────┘    └─────────────────┘    └──────────────────┘
```

**Trigger:** Push ไป branch `main`

**Jobs รายละเอียด:**

| Job | ขั้นตอน | สถานะ |
|-----|---------|-------|
| **lint-and-test** | `npm ci` → `npx eslint .` | ใช้งานได้ |
| **security-scan** | TruffleHog (secret scanning) → `npm audit` → OWASP ZAP (simulated) | ใช้งานได้ |
| **build-and-push** | Docker build → push (ปิดอยู่, `push: false`) | ใช้งานได้ (ยังไม่ push จริง) |

---

### 6.2 สรุปสถานะ Deployment

| ช่องทาง | สถานะ | หมายเหตุ |
|---------|-------|---------|
| **Docker (Local/VPS)** | ✅ พร้อมใช้งาน | `docker-compose up -d` ได้เลย |
| **Netlify** | ✅ Config พร้อม | ต้องเชื่อม GitHub + ตั้ง env vars บน Dashboard |
| **GitHub Actions** | ✅ Pipeline พร้อม | ทำงานอัตโนมัติเมื่อ push ไป main |
| **Push to Registry** | ⬜ ยังไม่เปิด | Docker push ยังตั้ง `push: false` |

---

## 7. Send Clip (คลิปนำเสนอ)

### 7.1 แผนการถ่ายคลิป

| รายการ | รายละเอียด |
|--------|------------|
| **ความยาว** | 5–8 นาที |
| **รูปแบบ** | Demo walkthrough พร้อมคำบรรยาย |
| **ความละเอียด** | 1080p (Full HD) |

### 7.2 โครงสร้างคลิป (Storyboard)

| ช่วงเวลา | เนื้อหา | รายละเอียด |
|----------|---------|------------|
| **0:00–0:30** | เปิดตัวโครงงาน | ชื่อโครงงาน, สมาชิก, Tech Stack หลัก |
| **0:30–1:30** | หน้า Landing Page | แสดง Hero Section, Services, รองรับ Dark/Light Mode |
| **1:30–2:30** | ระบบ Login & Register | สาธิต Login, แสดง Rate Limiting, Account Lockout, Security Logs |
| **2:30–4:00** | Dashboard — นักศึกษา | ตารางเรียน, ตารางสอบ, เกรด, ลงทะเบียน, จองห้อง, ยืมอุปกรณ์, To-do |
| **4:00–5:00** | Dashboard — อาจารย์ | จัดการเช็คชื่อ, ให้เกรด, จัดการประกาศ, พิจารณาคำร้อง |
| **5:00–5:45** | Dashboard — Admin | จัดการผู้ใช้, ดูสถิติระบบ, Admin Panel |
| **5:45–6:30** | ระบบกิจกรรม & ประกาศ | ลงทะเบียนกิจกรรม, อ่านประกาศ, บัตรนักศึกษาดิจิทัล |
| **6:30–7:15** | Security & DevOps | แสดง Security Headers, CI/CD Pipeline, Docker Compose |
| **7:15–8:00** | สรุปและปิดท้าย | สรุปฟีเจอร์, แผนพัฒนาต่อ, ขอบคุณ |

### 7.3 สถานะคลิป

| รายการ | สถานะ |
|--------|-------|
| เขียน Storyboard | ✅ เสร็จแล้ว |
| ถ่ายหน้าจอ (Screen Recording) | 🔄 กำลังดำเนินการ |
| บรรยายเสียง (Voice-over) | ⬜ ยังไม่เริ่ม |
| ตัดต่อและ Export | ⬜ ยังไม่เริ่ม |
| อัปโหลดส่งอาจารย์ | ⬜ ยังไม่เริ่ม |

---

## 8. เปอร์เซ็นต์ความสำเร็จโดยรวม (สัปดาห์ 12)

```
Authentication & Session     ████████████████████  100%
Database (42 Models + Seed)  ████████████████████  100%
Role-Based Access Control    ████████████████████  100%
Security Measures            ████████████████████  100%
UI / Dashboard               ████████████████░░░░   80%
Insert Real Data Set         ████████████████████  100%
Deployment Config            ████████████████████  100%
Deploy to Cloud (Live)       ██████████░░░░░░░░░░   50%
Email / Notifications        ████████░░░░░░░░░░░░   40%
Send Clip                    ████░░░░░░░░░░░░░░░░   20%
AI Features                  ░░░░░░░░░░░░░░░░░░░░    0%

Overall Progress:             ████████████████░░░░  ~81%
```

---

## 9. แผนพัฒนาสัปดาห์ที่ 13

- [ ] Deploy ระบบขึ้น Cloud จริง (Netlify + PostgreSQL Cloud)
- [ ] เปิด Docker push ใน CI/CD pipeline
- [ ] ถ่ายคลิป Demo ตาม Storyboard (5–8 นาที)
- [ ] ตัดต่อคลิปและอัปโหลดส่ง
- [ ] Integration test สำหรับ Login flow, RBAC, Database operations
- [ ] OWASP Top 10 vulnerability assessment
- [ ] ปรับปรุง UI ให้ Responsive บน Mobile ครบทุกหน้า
- [ ] ทดสอบ Email Password Reset flow ด้วย SMTP จริง

---

*อัปเดตล่าสุด: สัปดาห์ที่ 12 — 8 กันยายน 2569*
