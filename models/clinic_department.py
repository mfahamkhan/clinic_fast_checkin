# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ClinicDepartment(models.Model):
    _name = 'clinic.department'
    _description = 'Clinic Department'
    _order = 'name asc'
    _rec_name = 'name'

    name = fields.Char(
        string='Department Name',
        required=True,
        help='Full name of the department (e.g., Radiology, OPD)',
    )
    code = fields.Char(
        string='Department Code',
        required=True,
        size=10,
        help='Short uppercase code used in token generation (e.g., RAD, OPD, LAB)',
    )
    active = fields.Boolean(
        string='Active',
        default=True,
        help='Uncheck to archive the department without deleting records.',
    )

    # Computed count of doctors for informational display
    doctor_count = fields.Integer(
        string='Doctors',
        compute='_compute_doctor_count',
        store=False,
    )

    @api.depends()
    def _compute_doctor_count(self):
        for rec in self:
            rec.doctor_count = self.env['clinic.doctor'].search_count(
                [('department_id', '=', rec.id), ('active', '=', True)]
            )

    @api.constrains('code')
    def _check_code_unique(self):
        for rec in self:
            duplicate = self.search([
                ('code', '=', rec.code),
                ('id', '!=', rec.id),
            ], limit=1)
            if duplicate:
                raise ValidationError(
                    _('Department code "%s" is already used by "%s". '
                      'Each department must have a unique code.') % (rec.code, duplicate.name)
                )

    @api.constrains('code')
    def _check_code_format(self):
        import re
        for rec in self:
            if not re.match(r'^[A-Za-z0-9]+$', rec.code):
                raise ValidationError(
                    _('Department code "%s" must contain only letters and digits '
                      '(no spaces or special characters).') % rec.code
                )

    def name_get(self):
        result = []
        for rec in self:
            result.append((rec.id, '[%s] %s' % (rec.code, rec.name)))
        return result