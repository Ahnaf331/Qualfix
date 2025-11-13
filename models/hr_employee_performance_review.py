from odoo import models, fields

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