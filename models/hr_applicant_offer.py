# -*- coding: utf-8 -*-
from odoo import api, fields, models

class HrApplicantOffer(models.Model):
    _inherit = 'hr.applicant'

    offer_sent = fields.Boolean(string="Offer Letter Sent", default=False)

    def action_send_offer_letter(self):
        """Send Offer Letter Email using QWeb template."""
        template = self.env.ref('employee_custom.email_template_offer_letter', raise_if_not_found=True)
        for applicant in self:
            # QWeb template will automatically render the variables
            template.send_mail(applicant.id, force_send=True)
            applicant.offer_sent = True
