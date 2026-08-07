from odoo import models, fields, api
from odoo.exceptions import UserError


class GarageReparation(models.Model):
    _name = 'garage.reparation'
    _description = 'Réparation véhicule'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_entree desc'

    name = fields.Char(string='Référence', default='Nouvelle réparation', tracking=True)
    vehicule_id = fields.Many2one('garage.vehicule', string='Véhicule', required=True, tracking=True)
    mecanicien_id = fields.Many2one('res.users', string='Mécanicien assigné', tracking=True)
    piece_ids = fields.Many2many('product.product', string='Pièces utilisées')
    statut = fields.Selection([
        ('diagnostic', 'Diagnostic'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
        ('facture', 'Facturé'),
    ], string='Statut', default='diagnostic', required=True, tracking=True,
    group_expand='_read_group_statut')
    date_entree = fields.Datetime(string='Date d\'entrée', default=fields.Datetime.now)
    date_sortie = fields.Datetime(string='Date de sortie')

    currency_id = fields.Many2one(
        'res.currency',
        string='Devise',
        default=lambda self: self.env.company.currency_id
    )
    cout_main_oeuvre = fields.Monetary(string="Coût main d'œuvre", currency_field='currency_id')
    montant_pieces = fields.Monetary(
        string='Total pièces',
        compute='_compute_montant_pieces',
        currency_field='currency_id',
        store=True
    )
    montant_total = fields.Monetary(
        string='Montant total',
        compute='_compute_montant_total',
        currency_field='currency_id',
        store=True
    )
    facture_id = fields.Many2one('account.move', string='Facture', readonly=True, copy=False)

    @api.depends('piece_ids')
    def _compute_montant_pieces(self):
        for rec in self:
            rec.montant_pieces = sum(rec.piece_ids.mapped('list_price'))

    @api.depends('montant_pieces', 'cout_main_oeuvre')
    def _compute_montant_total(self):
        for rec in self:
            rec.montant_total = rec.montant_pieces + rec.cout_main_oeuvre

    @api.model
    def _read_group_statut(self, domain, order):
        return [key for key, val in self._fields['statut'].selection]
         
    def write(self, vals):
        result = super().write(vals)
        if vals.get('statut') == 'termine':
            for reparation in self:
                reparation._send_email_reparation_terminee()
        if vals.get('statut') == 'facture':
            for reparation in self:
                if not reparation.facture_id:
                    reparation.action_create_facture()
        return result

    def _send_email_reparation_terminee(self):
        template = self.env.ref(
            'garage_management.email_template_reparation_terminee',
            raise_if_not_found=False
        )
        if template:
            template.send_mail(self.id, force_send=True)

    def action_create_facture(self):
        self.ensure_one()
        partner = self.vehicule_id.proprietaire_id
        if not partner:
            raise UserError("Le véhicule n'a pas de propriétaire défini, impossible de créer la facture.")

        lignes = []
        for piece in self.piece_ids:
            lignes.append((0, 0, {
                'product_id': piece.id,
                'quantity': 1,
                'price_unit': piece.list_price,
                'name': piece.name,
            }))
        if self.cout_main_oeuvre:
            lignes.append((0, 0, {
                'name': "Main d'œuvre",
                'quantity': 1,
                'price_unit': self.cout_main_oeuvre,
            }))

        facture = self.env['account.move'].sudo().create({
            'move_type': 'out_invoice',
            'partner_id': partner.id,
            'invoice_origin': self.name,
            'invoice_line_ids': lignes,
        })
        self.facture_id = facture.id
        return facture

    def action_view_facture(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Facture',
            'res_model': 'account.move',
            'view_mode': 'form',
            'res_id': self.facture_id.id,
        }
