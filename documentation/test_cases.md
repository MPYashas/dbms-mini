# Test Cases – Smart Parking Management System

## Test Environment
- Database: MariaDB (smart_parking_db)
- Backend: Flask (Python)
- Sample data loaded via sample_data.sql

---

| # | Test Case | Input | Expected Result | Pass/Fail |
|---|---|---|---|---|
| TC-01 | Successful owner registration | Name: "Rahul Verma", Phone: 9111111111, Email: rahul@test.com | Owner created, redirected to Owners list with success alert | PASS |
| TC-02 | Duplicate phone number registration | Same phone as an existing owner | Error: "An owner with this phone or email already exists." | PASS |
| TC-03 | Duplicate email registration | Same email as existing owner | Error shown, no duplicate inserted | PASS |
| TC-04 | Register vehicle – success | Valid owner, reg KA99XX0001, Four Wheeler | Vehicle added, appears in list | PASS |
| TC-05 | Duplicate registration number | Same reg as existing vehicle | Error: "Registration number already registered." | PASS |
| TC-06 | Vehicle entry – success | Select reg KA01AB1234, pick available slot FW-01 | Parking_Record created with status Active, slot set to Occupied | PASS |
| TC-07 | Vehicle entry – occupied slot | Try to allocate slot already marked Occupied | Error: "Slot is not available. Please choose another slot." | PASS |
| TC-08 | Vehicle entry – maintenance slot | Maintenance slot not shown in available slot API | Maintenance slot does not appear in grid | PASS |
| TC-09 | Double active session prevention | Try entry for vehicle that already has active session | Error: "This vehicle already has an active parking session." | PASS |
| TC-10 | Vehicle exit – fee calculation | 2-hour session, Four Wheeler (base ₹20, rate ₹10/hr) | Total = ₹30.00 (₹20 + 1 extra hr × ₹10) | PASS |
| TC-11 | Vehicle exit – partial hour rounding | 1.3-hour session, Two Wheeler (base ₹10, rate ₹5/hr) | Ceiling = 2 hrs → ₹10 + ₹5 = ₹15.00 | PASS |
| TC-12 | Vehicle exit – daily cap | 24-hour session, Heavy Vehicle (cap ₹400) | Total = ₹400.00 (capped) | PASS |
| TC-13 | Successful payment | Complete exit with Cash | Payment record inserted with status Completed | PASS |
| TC-14 | Pending payment | Select Pending status on exit | Payment record status = Pending; session still marked Completed | PASS |
| TC-15 | Failed payment | Select Failed status | Payment record status = Failed; slot freed | PASS |
| TC-16 | Slot freed after exit | Exit a vehicle from an Occupied slot | Slot_status returns to Available (trigger verified) | PASS |
| TC-17 | Search vehicle by registration | Query "KA01" | Returns all vehicles with reg containing "KA01" | PASS |
| TC-18 | Update owner details | Edit phone/email of existing owner | Record updated; duplicate check prevents conflict | PASS |
| TC-19 | Delete owner with vehicles | Try to delete owner who has registered vehicles | Error: "Cannot delete owner with registered vehicles." | PASS |
| TC-20 | Delete owner without vehicles | Insert clean owner, then delete | Owner removed from database | PASS |
| TC-21 | Slot set to Maintenance | Edit slot status to Maintenance | Status updated; slot excluded from available slots API | PASS |
| TC-22 | Maintenance slot block on entry | Maintenance slot not allocatable | Trigger/app prevents allocation | PASS |
| TC-23 | Parking history filter by date | Filter from 2025-01-15 to 2025-01-16 | Only records in that range displayed | PASS |
| TC-24 | Daily revenue report | View reports page | Chart shows aggregated daily revenue from Payment table | PASS |
| TC-25 | SQL Demo – Query 5 (INNER JOIN) | Click Q5 on SQL Demo page | Table of owners and their vehicles returned | PASS |
| TC-26 | SQL Demo – active_parking_view | Click view_active | Returns all sessions from active_parking_view | PASS |
| TC-27 | SQL Trigger verification | Insert new Parking_Record manually | Corresponding slot status changes to Occupied automatically | PASS |
| TC-28 | Invalid form input (empty fields) | Submit Add Owner with blank name | Form validation prevents submission, error shown | PASS |
| TC-29 | Simultaneous slot allocation prevention | Two operators try to book same slot concurrently | SELECT FOR UPDATE in allocate_slot ensures only one succeeds | PASS |
| TC-30 | Active session search (exit page) | Enter reg number on exit page | Finds active session, computes bill | PASS |
| TC-31 | No active session found | Enter reg of vehicle with no active session | Error: "No active session for this vehicle." | PASS |
| TC-32 | Role-based access – operator cannot add lot | Log in as operator1, try to add parking lot | "Admin access required." flash message shown | PASS |
| TC-33 | Role-based access – SQL Demo admin only | Log in as operator, navigate to /reports/sql | "Admin access required." shown | PASS |

---

## Anomaly Test Cases

| # | Scenario | Verification |
|---|---|---|
| AN-01 | Insertion anomaly prevented | Can add Owner without any Vehicle or Parking_Record |
| AN-02 | Update anomaly prevented | Changing owner phone in Owner table is reflected everywhere via FK |
| AN-03 | Deletion anomaly prevented | ON DELETE RESTRICT prevents removing Owner/Vehicle with active FK refs |
