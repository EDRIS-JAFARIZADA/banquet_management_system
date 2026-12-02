"""Rollback-only phase-zero flow probe for the isolated p00-install.local site."""

import os

import frappe


SITE = "p00-install.local"
os.makedirs("/home/frappe/logs", exist_ok=True)
os.makedirs(f"/home/frappe/frappe-bench/{SITE}/logs", exist_ok=True)
frappe.init(site=SITE, sites_path="/home/frappe/frappe-bench/sites")
frappe.connect()
frappe.set_user("Administrator")

print("site", frappe.local.site)
print("customer_naming", frappe.db.get_single_value("Selling Settings", "cust_master_name"))
print("contract_booking_link", frappe.get_meta("Booking Contract").has_field("banquet_booking"))

try:
    frappe.db.set_single_value("Selling Settings", "cust_master_name", "Auto Name")
    print("customer_naming_test_override", frappe.db.get_single_value("Selling Settings", "cust_master_name"))
    visitor = frappe.get_doc({
        "doctype": "Visitor",
        "customer_name": "P00 Test Customer",
        "phone_no": "0700000000",
        "visit_date": "2027-01-01",
        "email": "p00@example.invalid",
        "address": "Test site only",
    }).insert()
    print("visitor", visitor.name)

    if not frappe.db.exists("Item Group", "All Item Groups"):
        frappe.get_doc({
            "doctype": "Item Group",
            "item_group_name": "All Item Groups",
            "is_group": 1,
        }).insert()
        print("test_root_item_group_created", True)
    if not frappe.db.exists("Item Group", "Services"):
        frappe.get_doc({
            "doctype": "Item Group",
            "item_group_name": "Services",
            "parent_item_group": "All Item Groups",
            "is_group": 0,
        }).insert()
        print("test_item_group_created", True)
    if not frappe.db.exists("UOM", "Nos"):
        frappe.get_doc({"doctype": "UOM", "uom_name": "Nos"}).insert()
        print("test_uom_created", True)
    frappe.defaults.set_global_default("stock_uom", "Nos")
    print("test_stock_uom_default", frappe.defaults.get_global_default("stock_uom"))

    hall = frappe.get_doc({
        "doctype": "Banquet",
        "banquet_name": "P00 Test Hall",
        "persons_capacity": 20,
        "status": "Available",
    }).insert()
    print("hall", hall.name)

    category = frappe.get_doc({
        "doctype": "Menu Category",
        "category_name": "P00 Test Menu",
    }).insert()
    item = frappe.get_doc({
        "doctype": "Menu Item",
        "item_name": "P00 Test Dish",
        "menu_category": category.name,
        "status": "Available",
        "price": 350,
    }).insert()

    booking = frappe.get_doc({
        "doctype": "Banquet Booking",
        "naming_series": "BAN-BOOK-",
        "visitor": visitor.name,
        "banquet": hall.name,
        "event_from": "2027-01-01 10:00:00",
        "event_to": "2027-01-01 14:00:00",
        "expected_persons": 10,
        "selected_menu": [{"menu_item": item.name, "qty": 1, "price": 350}],
    }).insert()
    print("booking", booking.name, booking.grand_total)
    booking.submit()
    print("booking_submitted", booking.docstatus)

    customer = frappe.db.exists("Customer", "0700000000")
    contract = frappe.get_doc({
        "doctype": "Booking Contract",
        "customer": customer,
    }).insert()
    print("contract", contract.name, "customer", bool(contract.customer))
except Exception as exc:
    print("flow_error", type(exc).__name__, str(exc)[:240])
finally:
    frappe.db.rollback()
    print("rolled_back", True)
