# Database Normalization – Smart Parking Management System

## Overview

The Smart Parking database is normalized to **Third Normal Form (3NF)**.  
This document explains the normalization step by step using the actual tables.

---

## First Normal Form (1NF)

A relation is in 1NF when:
1. Each column holds **atomic (indivisible) values**.
2. There are **no repeating groups**.
3. Every table has a **primary key**.

### How the Smart Parking schema satisfies 1NF

| Table | Evidence |
|---|---|
| Owner | Each cell holds one value: `owner_name` is a single string, `phone_number` is one number. No "multiple phones in one field". |
| Vehicle | `vehicle_type` is a single ENUM value, not a list. Each row describes exactly one vehicle. |
| Parking_Slot | `slot_number` is a single code per slot. The unique constraint `(lot_id, slot_number)` ensures no duplication. |
| Parking_Record | `entry_time` and `exit_time` are single datetime values. There is no repeating group for sessions. |
| Payment | Each row is one payment transaction. Multiple payments for one session appear as separate rows, not as a list in one column. |

**Primary keys confirmed:**  
`owner_id`, `vehicle_id`, `lot_id`, `slot_id`, `parking_id`, `payment_id`, `user_id`, `rule_id`

---

## Second Normal Form (2NF)

A relation is in 2NF when it is in 1NF **and** every non-key attribute is **fully functionally dependent** on the entire primary key (no partial dependencies).  
Partial dependencies can only occur when the primary key is **composite**.

### Tables with composite keys

**Parking_Slot** has a composite unique constraint `(lot_id, slot_number)`.  
The surrogate primary key is `slot_id` (single column), so partial dependency does not arise.

**Parking_Record** — PK is `parking_id` (single column). All attributes (`vehicle_id`, `slot_id`, `entry_time`, etc.) depend on `parking_id` alone.

**Payment** — PK is `payment_id` (single column). `amount`, `payment_method`, etc. depend on `payment_id` alone.

### Conclusion

All tables use single-column surrogate primary keys. There are no composite primary keys; therefore **no partial functional dependencies can exist**. All tables are in 2NF.

---

## Third Normal Form (3NF)

A relation is in 3NF when it is in 2NF **and** every non-key attribute is **non-transitively dependent** on the primary key (no non-key attribute determines another non-key attribute).

### Analysis of each table

#### Owner
Functional dependencies:
- `owner_id → owner_name, phone_number, email, address, created_at`

No transitive dependency. `owner_name` does not determine `email`. Each attribute is directly determined by `owner_id`. ✓

#### Vehicle
Functional dependencies:
- `vehicle_id → owner_id, registration_number, vehicle_type, vehicle_model, vehicle_color`
- `registration_number → vehicle_id` (candidate key)

Could `vehicle_model → vehicle_color`? No — the same model appears in different colors. No transitive dependency. ✓

#### Parking_Lot
Functional dependencies:
- `lot_id → lot_name, location, total_capacity, opening_time, closing_time, status`

No transitive dependency. ✓

#### Parking_Slot
Functional dependencies:
- `slot_id → lot_id, slot_number, slot_type, slot_status, floor_number`

`slot_type` is a property of the slot, not of the lot. If slot type were derived from the lot, that would be a transitive dependency — but it is not; lots can have mixed slot types. ✓

#### Pricing_Rules
Functional dependencies:
- `rule_id → vehicle_type, base_charge, hourly_rate, daily_max_charge`
- `vehicle_type → base_charge, hourly_rate, daily_max_charge` (candidate key)

**Why is Pricing_Rules a separate table?**  
Without this table, pricing attributes (`base_charge`, `hourly_rate`) would have to be stored in `Vehicle` or `Parking_Record`. That would create a transitive dependency:  
`parking_id → vehicle_type → hourly_rate` — a 3NF violation.  
By moving pricing into its own table keyed on `vehicle_type`, we remove the transitive dependency. ✓

#### Parking_Record
Functional dependencies:
- `parking_id → vehicle_id, slot_id, entry_time, exit_time, parking_duration, total_amount, parking_status`

Could `vehicle_id → owner_name`? Yes — but `owner_name` is **not stored** in Parking_Record. It lives in Owner. No transitive dependency within Parking_Record. ✓

#### Payment
Functional dependencies:
- `payment_id → parking_id, payment_date, amount, payment_method, payment_status, transaction_reference`

No attribute determines another. ✓

---

## Anomalies solved by normalization

### Without normalization (denormalized flat table example)

Imagine a single table:  
`AllParking(parking_id, reg_number, owner_name, phone, vehicle_type, hourly_rate, lot_name, slot_number, entry_time, ...)`

#### Insertion anomaly
To add a new owner who has not parked yet, we cannot insert a row because `parking_id`, `entry_time`, etc. would be NULL — violating integrity.  
**Solved:** Owner is a separate table. We insert into Owner without needing a Parking_Record.

#### Update anomaly
If owner "Arjun Reddy" changes his phone number, we would have to update every row where he appears.  
**Solved:** Phone number is stored once in Owner. Update one row; all references via FK reflect the change.

#### Deletion anomaly
Deleting a completed parking record from the flat table would also delete the vehicle's registration number and owner details.  
**Solved:** Separate tables + `ON DELETE RESTRICT` preserve owner and vehicle data even after all parking records are deleted.

---

## Summary table

| Table | 1NF | 2NF | 3NF | Reason |
|---|---|---|---|---|
| Users | ✓ | ✓ | ✓ | Single PK, no transitive deps |
| Owner | ✓ | ✓ | ✓ | Single PK, all attrs depend on owner_id |
| Vehicle | ✓ | ✓ | ✓ | Single PK, pricing moved to Pricing_Rules |
| Parking_Lot | ✓ | ✓ | ✓ | Single PK, no transitive deps |
| Parking_Slot | ✓ | ✓ | ✓ | Single PK, lot name not stored here |
| Pricing_Rules | ✓ | ✓ | ✓ | Isolates price logic from records |
| Parking_Record | ✓ | ✓ | ✓ | No owner/vehicle attrs stored here |
| Payment | ✓ | ✓ | ✓ | Single PK, no transitive deps |
