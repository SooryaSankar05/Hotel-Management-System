-- One-time upgrade for databases created before bookings were kept after check-out.
-- Back up first, then run: mysql -u root -p hotel < database/upgrade_history.sql

-- Rooms used to be marked Occupied as soon as they were booked.
UPDATE room SET Status = IF(
    EXISTS (
        SELECT 1 FROM guest
        WHERE guest.Room = room.Roomno AND guest.Status = 'Checked In'
    ),
    'Occupied',
    'Vacant'
);

-- Last, because it is the only step that fails if the script is run twice.
ALTER TABLE guest
    ADD COLUMN Charge DECIMAL(10, 2),
    ADD COLUMN ClosedAt DATETIME;
