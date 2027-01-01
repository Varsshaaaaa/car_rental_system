-- Sample fleet and rentals for local testing.
-- Dates are anchored around late December 2026 so overlap checks are easy to demo.

INSERT INTO cars (make, model, year, daily_rate, available) VALUES
    ('Toyota', 'Camry', 2022, 45.00, 1),
    ('Honda', 'Civic', 2021, 40.00, 1),
    ('Ford', 'Mustang', 2023, 85.00, 1),
    ('Tesla', 'Model 3', 2024, 95.00, 1),
    ('Hyundai', 'Tucson', 2020, 55.00, 1);

-- Car 1 is booked for New Year week. Adjacent booking starts when this one ends.
INSERT INTO rentals (car_id, user_name, start_date, end_date) VALUES
    (1, 'Ada Lovelace', '2026-12-30 10:00:00', '2027-01-02 10:00:00'),
    (2, 'Alan Turing', '2027-01-05 09:00:00', '2027-01-08 09:00:00');
