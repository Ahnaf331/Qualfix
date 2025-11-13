from odoo import models, fields, api
from datetime import datetime, timedelta

class HrAttendanceAlert(models.Model):
    _name = "hr.attendance.alert"
    _description = "Attendance Alerts"
    _order = "date desc, employee_id"

    employee_id = fields.Many2one('hr.employee', string="Employee", required=True)
    date = fields.Date(string="Date", required=True, default=fields.Date.today)
    issue = fields.Char(string="Issue", help="Irregular attendance description")
    state = fields.Selection([
        ('new', 'New'),
        ('reviewed', 'Reviewed'),
    ], default='new', string='Status')

    def generate_attendance_alerts(self):
        """Generate attendance alerts for missing or irregular attendance"""
        # Call the method from hr.attendance model
        self.env['hr.attendance'].generate_attendance_alerts()
        
        # Refresh the view
        return {
            'type': 'ir.actions.client',
            'tag': 'reload',
        }


class HrAttendance(models.Model):
    _inherit = "hr.attendance"

    @api.model
    def generate_attendance_alerts(self):
        """Generate attendance alerts for missing or irregular attendance"""
        Alert = self.env['hr.attendance.alert']
        
        today = fields.Date.today()
        yesterday = today - timedelta(days=1)
        
        # Use datetime for filtering with timezone consideration
        yesterday_start = fields.Datetime.to_datetime(yesterday)
        today_end = fields.Datetime.to_datetime(today) + timedelta(days=1)

        # Only check active employees
        employees = self.env['hr.employee'].search([('active', '=', True)])

        for emp in employees:
            # Fixed: Use proper datetime filtering
            attendances = self.search([
                ('employee_id', '=', emp.id),
                ('check_in', '>=', yesterday_start),
                ('check_in', '<', today_end)
            ])
            
            if not attendances:
                # Check if alert already exists to avoid duplicates
                existing_alert = Alert.search([
                    ('employee_id', '=', emp.id),
                    ('date', '=', yesterday),
                    ('issue', '=', 'No check-in/check-out recorded')
                ])
                if not existing_alert:
                    Alert.create({
                        'employee_id': emp.id,
                        'date': yesterday,
                        'issue': 'No check-in/check-out recorded'
                    })
            else:
                for att in attendances:
                    if att.check_in:
                        # Convert to local time for comparison
                        check_in_local = att.check_in
                        check_in_hour = check_in_local.hour
                        
                        # Late arrival check
                        if check_in_hour > 9:
                            existing_alert = Alert.search([
                                ('employee_id', '=', emp.id),
                                ('date', '=', att.check_in.date()),
                                ('issue', '=', 'Late arrival')
                            ])
                            if not existing_alert:
                                Alert.create({
                                    'employee_id': emp.id,
                                    'date': att.check_in.date(),
                                    'issue': f'Late arrival at {check_in_hour}:{att.check_in.minute:02d}'
                                })
                    
                    if att.check_out:
                        check_out_local = att.check_out
                        check_out_hour = check_out_local.hour
                        
                        # Early departure check
                        if check_out_hour < 17:
                            existing_alert = Alert.search([
                                ('employee_id', '=', emp.id),
                                ('date', '=', att.check_out.date()),
                                ('issue', 'ilike', 'Early departure')
                            ])
                            if not existing_alert:
                                Alert.create({
                                    'employee_id': emp.id,
                                    'date': att.check_out.date(),
                                    'issue': f'Early departure at {check_out_hour}:{att.check_out.minute:02d}'
                                })
                    
                    # Missing check-out alert
                    if att.check_in and not att.check_out:
                        hours_since_checkin = (fields.Datetime.now() - att.check_in).total_seconds() / 3600
                        if hours_since_checkin > 12:  # If more than 12 hours
                            existing_alert = Alert.search([
                                ('employee_id', '=', emp.id),
                                ('date', '=', att.check_in.date()),
                                ('issue', 'ilike', 'Missing check-out')
                            ])
                            if not existing_alert:
                                Alert.create({
                                    'employee_id': emp.id,
                                    'date': att.check_in.date(),
                                    'issue': 'Missing check-out'
                                })
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Success',
                'message': 'Attendance alerts generated successfully',
                'type': 'success',
                'sticky': False,
            }
        }