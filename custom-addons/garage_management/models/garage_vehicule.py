from odoo import models, fields, api


class GarageVehicule(models.Model):
    _name = 'garage.vehicule'
    _description = 'Véhicule client (auto/moto)'
    _rec_name = 'immatriculation'

    marque = fields.Char(string='Marque', required=True)
    modele = fields.Char(string='Modèle', required=True)
    immatriculation = fields.Char(string='Immatriculation', required=True)
    kilometrage = fields.Integer(string='Kilométrage')
    proprietaire_id = fields.Many2one(
        'res.partner',
        string='Propriétaire',
        required=True
    )
    reparation_ids = fields.One2many(
        'garage.reparation',
        'vehicule_id',
        string='Historique des réparations'
    )