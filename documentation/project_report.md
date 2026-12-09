# Smart Parking Management System – Project Report

## 1. Project Title
Smart Parking Management System

## 2. Abstract
The Smart Parking Management System is a web-based application built with Python Flask and MariaDB to digitize and automate parking operations. The system manages vehicle registration, parking slot allocation, entry/exit tracking, fee calculation, payment recording, and analytical reporting. It demonstrates end-to-end database application development covering all five Course Outcomes of the DBMS course.

## 3. Introduction
Urban parking management presents a significant operational challenge. Manual methods lead to inaccurate records, slow vehicle processing, revenue leakage, and no historical visibility. A centralized, database-driven system solves these problems by maintaining consistent records, enforcing business rules at the database level, and providing real-time analytics.

## 4. Problem Statement
Parking lots in institutions, malls, and public spaces lack a centralized digital system. Problems include:
- No real-time visibility of slot availability
- Manual fee calculation leading to errors
- No historical records for audit or analysis
- No role-based access control for staff
- Inability to generate revenue or occupancy reports

## 5. Objectives
1. Design a normalized relational database for parking management.
2. Implement CRUD operations for all entities.
3. Automate slot allocation and billing.
4. Enforce data integrity through constraints and triggers.
5. Provide analytical reports and charts.
6. Implement role-based access (admin and operator).

## 6. Scope
- Vehicle entry and exit management
- Owner and vehicle registration
- Parking lot and slot configuration
- Real-time slot availability display
- Automated fee calculation with configurable pricing
- Payment recording (Cash, UPI, Card)
- Historical records and filtering
- Revenue and occupancy analytics
- SQL query demonstration for academic evaluation

## 7. Existing System and Limitations
Manual/paper-based systems:
- No real-time slot status
- Prone to double allocation
- Cannot generate reports
- No audit trail
- Errors in fee calculation

## 8. Proposed System
A three-tier web application:
- **Frontend**: HTML5/CSS3/JavaScript + Bootstrap 5 + Chart.js
- **Backend**: Python Flask with modular blueprints
- **Database**: MariaDB with full normalization, constraints, triggers, and views

## 9. Functional Requirements
- FR-01: Admin login with hashed password
- FR-02: Add, edit, search, delete owners
- FR-03: Register and manage vehicles (linked to owners)
- FR-04: Manage parking lots and slots
- FR-05: Record vehicle entry with slot allocation
- FR-06: Prevent double allocation (transaction + FOR UPDATE lock)
- FR-07: Record vehicle exit and calculate fee
- FR-08: Record payment with method and status
- FR-09: Display active sessions
- FR-10: Filter parking history
- FR-11: Generate revenue and occupancy reports
- FR-12: SQL demonstration with 18+ queries

## 10. Non-Functional Requirements
- NFR-01: Passwords stored as bcrypt hashes
- NFR-02: All queries parameterized (SQL injection prevention)
- NFR-03: Referential integrity enforced at DB level
- NFR-04: Responsive UI for different screen sizes
- NFR-05: Page load under 2 seconds for typical data volumes
- NFR-06: Session-based authentication with 1-hour timeout

## 11. CO Mapping

| CO | Description | Features Covering It |
|---|---|---|
| CO1 | Understand database design and ER modeling | ER diagram, relational schema, 8 tables |
| CO2 | Implement relational database with constraints | PK, FK, UNIQUE, CHECK, NOT NULL, ENUM, indexes |
| CO3 | Write SQL queries for real-world problems | 20 SQL queries in queries.sql and sql_demo.html |
| CO4 | Apply normalization principles | 1NF/2NF/3NF documented in normalization.md |
| CO5 | Develop a full database-backed application | Complete Flask + MariaDB + HTML frontend |

## 12. Technology Stack
- **Frontend**: HTML5, CSS3, Bootstrap 5.3, Chart.js 4.4, JavaScript
- **Backend**: Python 3.x, Flask 3.0
- **Database**: MariaDB (mysql-connector-python 8.4)
- **Security**: bcrypt password hashing, parameterized queries, session management

## 13. Conclusion
The Smart Parking Management System successfully demonstrates end-to-end DBMS application development. The database schema is normalized to 3NF, all five DBMS course outcomes are addressed, and the application functions as a complete working system with no hardcoded data.

## 14. Future Enhancements
- Mobile app integration via REST API
- QR code-based vehicle entry/exit
- Automatic number plate recognition (ANPR)
- Online slot reservation
- Multi-branch parking management
- SMS/email notifications on entry and exit
- Dynamic pricing (surge pricing during peak hours)
