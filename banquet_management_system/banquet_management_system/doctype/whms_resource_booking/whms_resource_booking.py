import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, get_datetime

from banquet_management_system.banquet_management_system.doctype.banquet_booking.banquet_booking import (
    time_ranges_overlap,
)


def reserved_quantity(reservations, start, end):
    events = []
    start, end = get_datetime(start), get_datetime(end)
    for row in reservations:
        row_start, row_end = get_datetime(row["start"]), get_datetime(row["end"])
        if time_ranges_overlap(start, end, row_start, row_end):
            events.append((max(start, row_start), cint(row["quantity"])))
            events.append((min(end, row_end), -cint(row["quantity"])))

    occupied = peak = 0
    for _, change in sorted(events):
        occupied += change
        peak = max(peak, occupied)
    return peak


class WHMSResourceBooking(Document):
    def validate(self):
        if get_datetime(self.event_from) >= get_datetime(self.event_to):
            frappe.throw(_("End must be later than Start"))
        if cint(self.quantity) < 1:
            frappe.throw(_("Quantity must be at least one"))

    def before_submit(self):
        # The resource row remains locked until this submission commits.
        resources = frappe.db.sql(
            "SELECT quantity, disabled FROM `tabWHMS Resource` WHERE name = %s FOR UPDATE",
            self.resource,
            as_dict=True,
        )
        if not resources or resources[0].disabled:
            frappe.throw(_("Resource is unavailable"))

        existing = frappe.db.sql(
            """
            SELECT event_from AS start, event_to AS end, quantity
            FROM `tabWHMS Resource Booking`
            WHERE resource = %(resource)s AND docstatus = 1
              AND name != %(name)s
              AND event_from < %(event_to)s
            """,
            {"resource": self.resource, "name": self.name, "event_to": self.event_to},
            as_dict=True,
        )
        if reserved_quantity(existing, self.event_from, self.event_to) + cint(self.quantity) > cint(
            resources[0].quantity
        ):
            frappe.throw(_("Not enough of resource {0} is available for this time").format(self.resource))
