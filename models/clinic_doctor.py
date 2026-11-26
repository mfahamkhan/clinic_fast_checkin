# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ClinicDoctor(models.Model):
    _name = 'clinic.doctor'
    _description = 'Clinic Doctor'
    _order = 'name asc'
    _rec_name = 'name'

    name = fields.Char(
        string='Doctor Name',
        required=True,
        help='Full name including title (e.g., Dr. Ayesha Khan)',
    )
    department_id = fields.Many2one(
        comodel_name='clinic.department',
        string='Department',
        required=True,
        ondelete='restrict',
        help='The department this doctor belongs to.',
    )
    fees = fields.Float(
        string='Consultation Fee',
        required=True,
        digits=(10, 2),
        help='Standard consultation fee charged to the patient.',
    )
    active = fields.Boolean(
        string='Active',
        default=True,
        help='Uncheck to archive without deleting records.',
    )

    @api.constrains('fees')
    def _check_fees_positive(self):
        for rec in self:
            if rec.fees < 0:
                raise ValidationError(
                    _('Consultation fee for Dr. %s cannot be negative.') % rec.name
                )

    def name_get(self):
        result = []
        for rec in self:
            result.append((rec.id, '%s (%s)' % (rec.name, rec.department_id.code or '')))
        return result