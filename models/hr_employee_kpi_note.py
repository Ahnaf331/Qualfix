from odoo import models, fields

class HrEmployeeKpiNote(models.Model):
    _name = 'hr.employee.kpi.note'
    _description = 'Employee KPI Note'
    _order = 'date desc'

    employee_id = fields.Many2one('hr.employee', string='Employee', required=True, ondelete='cascade')
    date = fields.Date(string='Date', required=True, default=fields.Date.today)
    manager_id = fields.Many2one('hr.employee', string='Manager', required=True)
    kpi_category = fields.Selection([
        ('productivity', 'Productivity'),
        ('quality', 'Quality'),
        ('attendance', 'Attendance'),
        ('teamwork', 'Teamwork'),
        ('communication', 'Communication'),
        ('other', 'Other'),
    ], string='KPI Category', required=True)
    notes = fields.Text(string='Notes', required=True)
    follow_up_required = fields.Boolean(string='Follow-up Required', default=False)