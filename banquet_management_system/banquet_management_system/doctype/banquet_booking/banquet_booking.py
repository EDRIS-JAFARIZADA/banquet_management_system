# Copyright (c) 2024, Ali Raza and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _
from frappe.utils import money_in_words, cint, get_datetime, now


def time_ranges_overlap(first_start, first_end, second_start, second_end):
    return (
        get_datetime(first_start) < get_datetime(second_end)
        and get_datetime(second_start) < get_datetime(first_end)
    )


class BanquetBooking(Document):
    def validate(self):
        self.posting_datetime = now()
        if not self.selected_menu:
            frappe.throw(_('Please select menu items to proceed to save'))
        
        self.validate_dates()
        self.calculate_totals()
        
        if self.grand_total <= 0:
            frappe.throw(_('Grand Total should be greater than zero'))
        
    
    def calculate_totals(self):
        total_per_person = 0
        for item in self.selected_menu:
            item.amount = item.qty * item.price
            total_per_person += item.amount
            
        self.total_per_person = total_per_person
        self.grand_total = self.total_per_person * cint(self.expected_persons)
        self.total_in_words = money_in_words(self.grand_total)

    def before_submit(self):
        # Lock the venue until the submission transaction commits.
        frappe.db.sql(
            "SELECT name FROM `tabBanquet` WHERE name = %s FOR UPDATE",
            self.banquet,
        )
        existing = frappe.db.sql(
            """
            SELECT name, event_from, event_to
            FROM `tabBanquet Booking`
            WHERE banquet = %(banquet)s
              AND docstatus = 1
              AND name != %(name)s
              AND event_from < %(event_to)s
            """,
            {
                "banquet": self.banquet,
                "name": self.name,
                "event_to": self.event_to,
            },
            as_dict=True,
        )
        for booking in existing:
            if time_ranges_overlap(
                self.event_from, self.event_to, booking.event_from, booking.event_to
            ):
                frappe.throw(
                    _("Banquet {0} is already booked by {1} during this time").format(
                        self.banquet, booking.name
                    )
                )

    def validate_dates(self):
        if self.event_from >= self.event_to:
            frappe.throw(_("Event To must be later than Event From"))
