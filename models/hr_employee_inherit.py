from odoo import models, fields, api

class HrEmployeePerformanceReview(models.Model):
    _name = 'hr.employee.performance.review'
    _description = 'Employee Performance Review'
    _order = 'review_date desc'

    employee_id = fields.Many2one('hr.employee', string='Employee', required=True, ondelete='cascade')
    review_date = fields.Date(string='Review Date', required=True, default=fields.Date.today)
    review_period = fields.Selection([
        ('q1', 'Q1'),
        ('q2', 'Q2'),
        ('q3', 'Q3'),
        ('q4', 'Q4'),
    ], string='Quarter', required=True)
    year = fields.Integer(string='Year', required=True, default=lambda self: fields.Date.today().year)
    reviewer_id = fields.Many2one('hr.employee', string='Reviewer')
    performance_rating = fields.Selection([
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('satisfactory', 'Satisfactory'),
        ('needs_improvement', 'Needs Improvement'),
    ], string='Performance Rating')
    strengths = fields.Text(string='Strengths')
    areas_for_improvement = fields.Text(string='Areas for Improvement')
    goals_next_quarter = fields.Text(string='Goals for Next Quarter')
    comments = fields.Text(string='Additional Comments')

    _sql_constraints = [
        ('unique_review_period', 'unique(employee_id, review_period, year)', 
         'Only one review per quarter per employee is allowed!')
    ]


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


class EmployeeInherit(models.Model):
    _inherit = 'hr.employee'

    user_login = fields.Char(
        related='user_id.login',
        string="Email",
        readonly=False
    )
    user_password = fields.Char(string="Password")

    address_home_id = fields.Many2one(
        'res.partner',
        string='Home Address',
        help='Private address of the employee'
    )

    # Performance Reviews
    performance_review_ids = fields.One2many(
        'hr.employee.performance.review',
        'employee_id',
        string='Performance Reviews'
    )

    # KPI Notes
    kpi_note_ids = fields.One2many(
        'hr.employee.kpi.note',
        'employee_id',
        string='KPI Notes'
    )
    
    # Computed fields for latest review - WITHOUT store=True
    review_date = fields.Date(
        string='Latest Review Date',
        compute='_compute_latest_review'
    )
    
    review_period = fields.Selection(
        [
            ('q1', 'Q1'),
            ('q2', 'Q2'),
            ('q3', 'Q3'),
            ('q4', 'Q4'),
        ], 
        string='Latest Review Period', 
        compute='_compute_latest_review'
    )
    
    year = fields.Integer(
        string='Latest Review Year',
        compute='_compute_latest_review'
    )
    
    reviewer_id = fields.Many2one(
        'hr.employee',
        string='Latest Reviewer',
        compute='_compute_latest_review'
    )
    
    performance_rating = fields.Selection([
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('satisfactory', 'Satisfactory'),
        ('needs_improvement', 'Needs Improvement'),
    ], string='Latest Performance Rating', compute='_compute_latest_review')
    
    @api.depends('performance_review_ids.review_date', 'performance_review_ids.review_period', 
                 'performance_review_ids.year', 'performance_review_ids.reviewer_id',
                 'performance_review_ids.performance_rating')
    def _compute_latest_review(self):
        for employee in self:
            if employee.performance_review_ids:
                latest_review = employee.performance_review_ids.sorted('review_date', reverse=True)[0]
                employee.review_date = latest_review.review_date
                employee.review_period = latest_review.review_period
                employee.year = latest_review.year
                employee.reviewer_id = latest_review.reviewer_id
                employee.performance_rating = latest_review.performance_rating
            else:
                employee.review_date = False
                employee.review_period = False
                employee.year = False
                employee.reviewer_id = False
                employee.performance_rating = False

    @api.model
    def create(self, vals):
        """Create linked user account if email and password are given"""
        if vals.get('user_password') and vals.get('user_login'):
            user = self.env['res.users'].create({
                'name': vals.get('name'),
                'login': vals.get('user_login'),
                'password': vals.get('user_password'),
            })
            vals['user_id'] = user.id
        return super(EmployeeInherit, self).create(vals)