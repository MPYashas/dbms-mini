# ER Diagram – Smart Parking Management System

## Entity-Relationship Description

```
┌─────────────┐          ┌─────────────┐
│    Owner    │ 1──────M │   Vehicle   │
│─────────────│          │─────────────│
│ owner_id PK │          │ vehicle_id PK│
│ owner_name  │          │ owner_id FK │
│ phone_number│          │ registration│
│ email       │          │ _number     │
│ address     │          │ vehicle_type│
│ created_at  │          │ vehicle_model│
└─────────────┘          │ vehicle_color│
                         │ created_at  │
                         └──────┬──────┘
                                │ 1
                                │
                                │ M
                         ┌──────┴──────────┐
                         │  Parking_Record  │
                         │─────────────────│
                         │ parking_id PK   │
                         │ vehicle_id FK   │
                         │ slot_id FK      │
                         │ entry_time      │
                         │ exit_time       │
                         │ parking_duration│
                         │ total_amount    │
                         │ parking_status  │
                         └──────┬──────────┘
                                │ 1
                                │
                                │ M
                         ┌──────┴──────┐
                         │   Payment   │
                         │─────────────│
                         │ payment_id PK│
                         │ parking_id FK│
                         │ payment_date│
                         │ amount      │
                         │ payment_method│
                         │ payment_status│
                         │ transaction_│
                         │ reference   │
                         └─────────────┘

┌──────────────┐          ┌─────────────────┐
│ Parking_Lot  │ 1──────M │  Parking_Slot   │
│──────────────│          │─────────────────│
│ lot_id PK    │          │ slot_id PK      │
│ lot_name     │          │ lot_id FK       │
│ location     │          │ slot_number     │
│ total_capacity│         │ slot_type       │
│ opening_time │          │ slot_status     │
│ closing_time │          │ floor_number    │
│ status       │          └────────┬────────┘
└──────────────┘                   │ 1
                                   │
                                   │ M (over time)
                            ───────┘ (Parking_Record.slot_id FK)

┌──────────────────┐
│  Pricing_Rules   │
│──────────────────│
│ rule_id PK       │
│ vehicle_type UQ  │
│ base_charge      │
│ hourly_rate      │
│ daily_max_charge │
│ effective_from   │
│ is_active        │
└──────────────────┘
(Referenced by billing_service.py at runtime, not via FK)

┌─────────────┐
│    Users    │
│─────────────│
│ user_id PK  │
│ username UQ │
│ password_hash│
│ full_name   │
│ role        │
│ is_active   │
│ created_at  │
└─────────────┘
(Authentication only; no FK to other tables)
```

## Relationships Summary

| Relationship | Type | Enforced by |
|---|---|---|
| Owner → Vehicle | One-to-Many | Vehicle.owner_id FK |
| Parking_Lot → Parking_Slot | One-to-Many | Parking_Slot.lot_id FK |
| Vehicle → Parking_Record | One-to-Many | Parking_Record.vehicle_id FK |
| Parking_Slot → Parking_Record | One-to-Many (over time) | Parking_Record.slot_id FK |
| Parking_Record → Payment | One-to-Many | Payment.parking_id FK |

## Relational Schema

```
Users(user_id, username, password_hash, full_name, role, is_active, created_at)

Owner(owner_id, owner_name, phone_number, email, address, created_at)

Vehicle(vehicle_id, owner_id→Owner, registration_number, vehicle_type, 
        vehicle_model, vehicle_color, created_at)

Parking_Lot(lot_id, lot_name, location, total_capacity, 
            opening_time, closing_time, status)

Parking_Slot(slot_id, lot_id→Parking_Lot, slot_number, slot_type, 
             slot_status, floor_number)

Pricing_Rules(rule_id, vehicle_type, base_charge, hourly_rate, 
              daily_max_charge, effective_from, is_active)

Parking_Record(parking_id, vehicle_id→Vehicle, slot_id→Parking_Slot,
               entry_time, exit_time, parking_duration, total_amount, parking_status)

Payment(payment_id, parking_id→Parking_Record, payment_date, amount,
        payment_method, payment_status, transaction_reference)
```

## Cardinality Notation

- **Owner → Vehicle**: One owner can own zero or more vehicles. Each vehicle belongs to exactly one owner.
- **Parking_Lot → Parking_Slot**: One lot contains one or more slots. Each slot belongs to one lot.
- **Vehicle → Parking_Record**: One vehicle can have zero or more parking sessions (records). Each record is for one vehicle.
- **Parking_Slot → Parking_Record**: One slot can be used in many sessions (across time). Each session uses one slot.
- **Parking_Record → Payment**: One parking session can have one or more payment attempts. Each payment is linked to one session.
