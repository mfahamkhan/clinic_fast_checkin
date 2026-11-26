# Clinic Fast Check-In

Clinic Fast Check-In is an Odoo 18 custom module designed to simplify patient registration and daily check-in management for clinics and diagnostic centers.

The module provides a dedicated registration dashboard where staff can register patients, assign departments and doctors, generate tokens, and keep track of daily patient visits without navigating through multiple screens.

## Features

- **Patient Registration:** Register patients with their department, assigned doctor, consultation fee and booking date.
- **Automatic Token Generation:** Generate sequential daily tokens based on department codes, such as `RAD-001` and `OPD-001`.
- **Doctor and Department Management:** Maintain doctor records, consultation fees and clinic departments.
- **Automatic Fee Assignment:** Populate the consultation fee when a doctor is selected.
- **Department-Based Filtering:** Display doctors according to the selected department.
- **Daily Check-In Dashboard:** View today's patient records alongside the registration form.
- **Search and Filters:** Find patients by name or token and filter records by waiting or visited status.
- **Visit Status Management:** Mark patients as visited or return them to the waiting list.
- **Receipt Printing:** Print patient token receipts through the browser, with a layout designed for 80mm thermal printers.
- **PDF Reports:** Generate patient token receipts using Odoo QWeb reporting.

## Technologies Used

- Python
- Odoo 18
- PostgreSQL
- XML
- JavaScript
- CSS
- QWeb

## Module Structure

```text
clinic_fast_checkin/
├── models/
│   ├── patient_checkin.py
│   ├── clinic_department.py
│   └── clinic_doctor.py
├── security/
│   └── ir.model.access.csv
├── views/
│   ├── menu_views.xml
│   ├── clinic_department_views.xml
│   ├── clinic_doctor_views.xml
│   └── patient_checkin_views.xml
├── report/
│   └── patient_checkin_report.xml
├── static/
│   └── src/
│       ├── css/
│       │   └── checkin_dashboard.css
│       └── js/
│           └── checkin_dashboard.js
├── __init__.py
└── __manifest__.py
```

## Installation

1. Clone this repository:

   ```bash
   git clone https://github.com/YOUR_USERNAME/clinic_fast_checkin.git
   ```

2. Copy the `clinic_fast_checkin` directory into an Odoo custom addons directory.

3. Make sure the custom addons directory is included in your Odoo configuration.

4. Restart the Odoo server.

5. Log in to Odoo, activate Developer Mode and update the Apps List.

6. Search for **Clinic Fast Check-In** and install the module.

The module depends on Odoo's `base` and `web` modules.

## How It Works

Start by creating clinic departments and adding doctors under their respective departments. Set the consultation fee for each doctor.

When registering a patient, select the department and assigned doctor. The consultation fee is populated automatically, and a token is generated when the record is saved.

The dashboard displays the day's check-in records, allowing staff to search for patients, filter their status and monitor the registration activity.

After registration, the patient token receipt can be printed for the patient.

## Compatibility

- Odoo 18.0
- Python version supported by the Odoo 18 installation

## Notes

This is a custom Odoo module developed for clinic check-in and patient registration workflows. It is intended as a starting point for further customization according to a clinic's operational requirements.

For testing, use fictional patient information rather than real patient records.

## License

LGPL-3

