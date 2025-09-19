employee_password

from odoo import models, fields, api
from datetime import timedelta

class EmployeePassword(models.Model):
    _name = 'employee.password'
    _description = 'Employee System Password'
    _inherit = ['mail.thread']  # Optional: for chatter logging

    employee_id = fields.Many2one('hr.employee', string='Employee', required=True)
    system = fields.Char(string='System', required=True)
    username = fields.Char(string='Username')
    password = fields.Char(string='Password', required=True, password=True)
    notes = fields.Text(string='Notes')
    last_updated = fields.Date(string='Last Updated', default=fields.Date.context_today)
    is_expired = fields.Boolean(string='Expired', compute='_compute_is_expired', store=True)

    @api.depends('last_updated')
    def _compute_is_expired(self):
        for record in self:
            if record.last_updated:
                record.is_expired = (fields.Date.today() - record.last_updated) >= timedelta(days=45)
            else:
                record.is_expired = True

    def _notify_expired_passwords(self):
        expired_passwords = self.search([('is_expired', '=', True)])
        for record in expired_passwords:
            record.message_post(
                body=f"Password for <b>{record.system}</b> (Employee: {record.employee_id.name}) is expired. Please update it.",
                subtype_xmlid="mail.mt_note"
            )
