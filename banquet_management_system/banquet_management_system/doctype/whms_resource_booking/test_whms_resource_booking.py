from datetime import datetime
from unittest import TestCase

from .whms_resource_booking import reserved_quantity


class TestWHMSResourceBooking(TestCase):
    def test_sequential_reservations_use_peak_not_total_capacity(self):
        reservations = [
            {"start": datetime(2026, 12, 5, 10), "end": datetime(2026, 12, 5, 14), "quantity": 3},
            {"start": datetime(2026, 12, 5, 14), "end": datetime(2026, 12, 5, 18), "quantity": 4},
        ]
        self.assertEqual(
            reserved_quantity(reservations, datetime(2026, 12, 5, 12), datetime(2026, 12, 5, 15)),
            4,
        )

    def test_simultaneous_reservations_share_capacity(self):
        reservations = [
            {"start": datetime(2026, 12, 5, 10), "end": datetime(2026, 12, 5, 14), "quantity": 2},
            {"start": datetime(2026, 12, 5, 12), "end": datetime(2026, 12, 5, 16), "quantity": 3},
        ]
        self.assertEqual(
            reserved_quantity(reservations, datetime(2026, 12, 5, 11), datetime(2026, 12, 5, 13)),
            5,
        )

    def test_adjacent_reservation_does_not_consume_capacity(self):
        reservations = [
            {"start": datetime(2026, 12, 5, 10), "end": datetime(2026, 12, 5, 14), "quantity": 3}
        ]
        self.assertEqual(
            reserved_quantity(reservations, datetime(2026, 12, 5, 14), datetime(2026, 12, 5, 16)),
            0,
        )
