# Copyright (c) 2024, Ali Raza and Contributors
# See license.txt

from datetime import datetime
from unittest import TestCase

from .banquet_booking import time_ranges_overlap

class TestBanquetBooking(TestCase):
	def test_overlapping_intervals_conflict_even_for_different_visitors(self):
		self.assertTrue(
			time_ranges_overlap(
				datetime(2026, 12, 5, 10),
				datetime(2026, 12, 5, 14),
				datetime(2026, 12, 5, 12),
				datetime(2026, 12, 5, 16),
			)
		)

	def test_adjacent_intervals_are_available(self):
		self.assertFalse(
			time_ranges_overlap(
				datetime(2026, 12, 5, 10),
				datetime(2026, 12, 5, 14),
				datetime(2026, 12, 5, 14),
				datetime(2026, 12, 5, 16),
			)
		)

	def test_document_date_strings_overlap_database_datetimes(self):
		self.assertTrue(
			time_ranges_overlap(
				"2026-12-05 12:00:00",
				"2026-12-05 16:00:00",
				datetime(2026, 12, 5, 10),
				datetime(2026, 12, 5, 14),
			)
		)
