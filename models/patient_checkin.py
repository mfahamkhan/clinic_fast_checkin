# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from datetime import date


class PatientCheckin(models.Model):
    _name = 'patient.checkin'
    _description = 'Patient Check-In'
    _order = 'booking_date desc, token_number asc'
    _rec_name = 'name'

    name = fields.Char(
        string='Patient Name',
        required=True,
        help='Full name of the patient being registered.',
    )
    department_id = fields.Many2one(
        comodel_name='clinic.department',
        string='Department',
        required=True,
        ondelete='restrict',
        help='Department to which the patient is being routed.',
    )
    doctor_id = fields.Many2one(
        comodel_name='clinic.doctor',
        string='Assigned Doctor',
        ondelete='restrict',
        help='Doctor selected for this consultation.',
    )
    token_number = fields.Char(
        string='Token No.',
        readonly=True,
        copy=False,
        help='Auto-generated daily sequential token (e.g., RAD-001).',
    )
    amount = fields.Float(
        string='Fee Amount',
        digits=(10, 2),
        help='Consultation fee auto-populated from the doctor record.',
    )
    booking_date = fields.Date(
        string='Booking Date',
        default=fields.Date.context_today,
        required=True,
        help='Date of patient registration.',
    )
    state = fields.Selection(
        selection=[
            ('draft', 'Waiting'),
            ('done', 'Visited'),
        ],
        string='Status',
        default='draft',
        required=True,
        help='draft = patient is waiting; done = consultation completed.',
    )

    # ------------------------------------------------------------------
    # Onchange: filter doctors to the selected department
    # ------------------------------------------------------------------
    @api.onchange('department_id')
    def _onchange_department_id(self):
        """Clear doctor selection and restrict domain to chosen department."""
        self.doctor_id = False
        self.amount = 0.0
        if self.department_id:
            return {
                'domain': {
                    'doctor_id': [
                        ('department_id', '=', self.department_id.id),
                        ('active', '=', True),
                    ]
                }
            }
        return {'domain': {'doctor_id': [('id', '=', False)]}}

    # ------------------------------------------------------------------
    # Onchange: auto-populate fee from the chosen doctor
    # ------------------------------------------------------------------
    @api.onchange('doctor_id')
    def _onchange_doctor_id(self):
        """Pull the doctor's standard fee into the amount field."""
        if self.doctor_id:
            self.amount = self.doctor_id.fees
        else:
            self.amount = 0.0

    # ------------------------------------------------------------------
    # Constraint: doctor must belong to the selected department
    # ------------------------------------------------------------------
    @api.constrains('department_id', 'doctor_id')
    def _check_doctor_department(self):
        for rec in self:
            if rec.doctor_id and rec.department_id:
                if rec.doctor_id.department_id != rec.department_id:
                    raise ValidationError(
                        _('Doctor "%s" does not belong to the "%s" department. '
                          'Please select a doctor from the correct department.')
                        % (rec.doctor_id.name, rec.department_id.name)
                    )

    # ------------------------------------------------------------------
    # Token generation helper
    # ------------------------------------------------------------------
    def _generate_token(self, department, booking_date):
        """
        Generate a daily sequential token in the format DEPTCODE-NNN.
        Counts today's existing records for that department and increments.
        No ir.sequence dependency — fully self-contained.
        """
        dept_code = (department.code or 'GEN').upper()
        today_count = self.search_count([
            ('department_id', '=', department.id),
            ('booking_date', '=', booking_date),
        ])
        # today_count is the number of ALREADY saved records for today;
        # the new record gets the next slot.
        next_number = today_count + 1
        return '%s-%03d' % (dept_code, next_number)

    # ------------------------------------------------------------------
    # Override create — multi-record safe
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        """
        Assign a unique daily token to each new check-in record.
        Uses a per-department daily counter rather than ir.sequence XML
        to keep the module fully self-contained and portable.
        """
        for vals in vals_list:
            # Only generate a token if one hasn't been pre-set
            if not vals.get('token_number'):
                dept_id = vals.get('department_id')
                booking_date = vals.get('booking_date') or str(date.today())
                if dept_id:
                    department = self.env['clinic.department'].browse(dept_id)
                    # Lock: count records that are already committed for this
                    # dept+date, including those in the current batch before us.
                    existing_count = self.search_count([
                        ('department_id', '=', dept_id),
                        ('booking_date', '=', booking_date),
                    ])
                    # Account for any tokens already assigned in this same
                    # multi-create batch (siblings before current index).
                    batch_offset = sum(
                        1 for v in vals_list[:vals_list.index(vals)]
                        if v.get('department_id') == dept_id
                        and (v.get('booking_date') or str(date.today())) == str(booking_date)
                        and not v.get('token_number')
                    )
                    next_number = existing_count + batch_offset + 1
                    dept_code = (department.code or 'GEN').upper()
                    vals['token_number'] = '%s-%03d' % (dept_code, next_number)
                else:
                    vals['token_number'] = 'GEN-001'

        return super().create(vals_list)

    # ------------------------------------------------------------------
    # Action: mark as visited
    # ------------------------------------------------------------------
    def action_mark_visited(self):
        self.ensure_one()
        self.state = 'done'

    # ------------------------------------------------------------------
    # Action: reset to waiting
    # ------------------------------------------------------------------
    def action_reset_waiting(self):
        self.ensure_one()
        self.state = 'draft'