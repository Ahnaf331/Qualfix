from odoo import models, fields, api
from datetime import timedelta
from odoo.exceptions import UserError


class EmployeeCertification(models.Model):
    _name = 'hr.employee.certification'
    _description = 'Employee Certification'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'expiry_date asc, issue_date desc'

    name = fields.Char(
        string='Certification Name',
        required=True,
        tracking=True,
        help='Name of the certification (e.g., PMP, AWS Certified, First Aid)'
    )
    employee_id = fields.Many2one(
        'hr.employee',
        string='Employee',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    certification_type_id = fields.Many2one(
        'hr.certification.type',
        string='Certification Type',
        tracking=True
    )
    issuing_organization = fields.Char(
        string='Issuing Organization',
        tracking=True,
        help='Organization that issued the certification'
    )
    certification_number = fields.Char(
        string='Certification Number',
        tracking=True,
        help='Unique certification ID or number'
    )
    issue_date = fields.Date(
        string='Issue Date',
        required=True,
        tracking=True,
        default=fields.Date.today
    )
    expiry_date = fields.Date(
        string='Expiry Date',
        tracking=True,
        help='Date when certification expires'
    )
    renewal_date = fields.Date(
        string='Renewal Date',
        compute='_compute_renewal_date',
        store=True,
        help='Recommended renewal date (30 days before expiry)'
    )
    days_to_expiry = fields.Integer(
        string='Days to Expiry',
        compute='_compute_days_to_expiry',
        store=False
    )
    status = fields.Selection([
        ('valid', 'Valid'),
        ('expiring_soon', 'Expiring Soon'),
        ('expired', 'Expired'),
        ('no_expiry', 'No Expiry')
    ], string='Status', compute='_compute_status', store=True)
    
    document_ids = fields.Many2many(
        'ir.attachment',
        string='Certification Documents',
        help='Upload certification documents, scans, or PDFs'
    )
    notes = fields.Text(string='Notes')
    is_mandatory = fields.Boolean(
        string='Mandatory for Role',
        default=False,
        help='Is this certification mandatory for the employee role?'
    )
    active = fields.Boolean(default=True)

    @api.depends('expiry_date')
    def _compute_renewal_date(self):
        for record in self:
            if record.expiry_date:
                record.renewal_date = record.expiry_date - timedelta(days=30)
            else:
                record.renewal_date = False

    @api.depends('expiry_date')
    def _compute_days_to_expiry(self):
        today = fields.Date.today()
        for record in self:
            if record.expiry_date:
                delta = record.expiry_date - today
                record.days_to_expiry = delta.days
            else:
                record.days_to_expiry = 0

    @api.depends('expiry_date', 'days_to_expiry')
    def _compute_status(self):
        today = fields.Date.today()
        for record in self:
            if not record.expiry_date:
                record.status = 'no_expiry'
            elif record.expiry_date < today:
                record.status = 'expired'
            elif record.days_to_expiry <= 30:
                record.status = 'expiring_soon'
            else:
                record.status = 'valid'

    @api.constrains('issue_date', 'expiry_date')
    def _check_dates(self):
        for record in self:
            if record.expiry_date and record.issue_date:
                if record.expiry_date < record.issue_date:
                    raise UserError('Expiry date cannot be before issue date.')

    def action_renew_certification(self):
        """Create a new certification record as a renewal"""
        self.ensure_one()
        return {
            'name': 'Renew Certification',
            'type': 'ir.actions.act_window',
            'res_model': 'hr.employee.certification',
            'view_mode': 'form',
            'context': {
                'default_employee_id': self.employee_id.id,
                'default_name': self.name,
                'default_certification_type_id': self.certification_type_id.id,
                'default_issuing_organization': self.issuing_organization,
                'default_is_mandatory': self.is_mandatory,
            },
            'target': 'new',
        }


class CertificationType(models.Model):
    _name = 'hr.certification.type'
    _description = 'Certification Type'
    _order = 'name'

    name = fields.Char(string='Certification Type', required=True)
    description = fields.Text(string='Description')
    validity_period = fields.Integer(
        string='Validity Period (Months)',
        help='Default validity period in months'
    )
    is_compliance_required = fields.Boolean(
        string='Compliance Required',
        default=False,
        help='Is this certification required for compliance?'
    )
    active = fields.Boolean(default=True)


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    certification_ids = fields.One2many(
        'hr.employee.certification',
        'employee_id',
        string='Certifications'
    )
    certification_count = fields.Integer(
        string='Certification Count',
        compute='_compute_certification_count'
    )
    expired_certification_count = fields.Integer(
        string='Expired Certifications',
        compute='_compute_expired_certification_count'
    )
    expiring_soon_count = fields.Integer(
        string='Expiring Soon',
        compute='_compute_expiring_soon_count'
    )

    @api.depends('certification_ids')
    def _compute_certification_count(self):
        for employee in self:
            employee.certification_count = len(employee.certification_ids)

    @api.depends('certification_ids.status')
    def _compute_expired_certification_count(self):
        for employee in self:
            employee.expired_certification_count = len(
                employee.certification_ids.filtered(lambda c: c.status == 'expired')
            )

    @api.depends('certification_ids.status')
    def _compute_expiring_soon_count(self):
        for employee in self:
            employee.expiring_soon_count = len(
                employee.certification_ids.filtered(lambda c: c.status == 'expiring_soon')
            )

    def action_view_certifications(self):
        self.ensure_one()
        return {
            'name': 'Employee Certifications',
            'type': 'ir.actions.act_window',
            'res_model': 'hr.employee.certification',
            'view_mode': 'tree,form',
            'domain': [('employee_id', '=', self.id)],
            'context': {'default_employee_id': self.id},
        }