{
    'name': 'Employee Custom Enhancements',
    'version': '1.1',
    'summary': 'Custom HR features: Offer Letters, User Creation, Self-Service Updates, and Certification Tracking',
    'description': """
Enhancements for Odoo HR & Recruitment:
- Send Offer Letters from Applicants
- Create Employee User Login
- Allow Employees to Edit Limited Personal Info
- Track Employee Certifications with Expiry Dates
- Automated Certification Expiry Notifications
- Compliance Management for Employee Certifications
- HR automation and attendance alerts
    """,
    'author': 'Your Name',
    'category': 'Human Resources',
    'depends': [
        'base',
        'hr',
        'hr_recruitment',
        'mail',
        'hr_attendance',
        'hr_holidays',
        'hr_contract',
    ],
    'data': [
    
            'security/ir.model.access.csv',
            'security/employee_self_edit_rule.xml',
            'data/mail_template_data.xml',
            'data/certification_expiry_cron.xml',
            'views/hr_employee_view.xml',
            'views/employee_self_form_view.xml',
            'views/hr_attendance_alert_views.xml',
            'views/hr_employee_certification_views.xml',
            ],

    'installable': True,
    'application': False,
    'auto_install': False,
}