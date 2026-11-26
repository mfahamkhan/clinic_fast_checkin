# -*- coding: utf-8 -*-
{
    'name': 'Clinic Fast Check-In',
    'version': '18.0.1.0.0',
    'summary': 'High-speed single-pane patient registration dashboard for clinics & diagnostic labs',
    'description': """
        Clinic Fast Check-In
        ====================
        A POS-style patient registration dashboard providing:
        - Instant patient check-in with auto-generated daily tokens
        - Department & doctor management with dynamic filtering
        - Auto-pricing from doctor fee records
        - Browser-based thermal receipt printing (80mm roll, no PDF server)
        - Live today's ledger panel alongside the registration form
    """,
    'category': 'Healthcare',
    'author': 'Clinic Fast Check-In',
    'license': 'LGPL-3',
    'depends': ['base', 'web'],
    'data': [
        'security/ir.model.access.csv',
        'views/clinic_department_views.xml',
        'views/clinic_doctor_views.xml',
        'views/patient_checkin_views.xml',
        'views/menu_views.xml',
        'report/patient_checkin_report.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'clinic_fast_checkin/static/src/css/checkin_dashboard.css',
            'clinic_fast_checkin/static/src/js/checkin_dashboard.js',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}
