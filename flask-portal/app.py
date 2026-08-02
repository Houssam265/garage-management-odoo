from flask import Flask, render_template, request
import xmlrpc.client
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Connexion à Odoo
ODOO_URL = os.getenv('ODOO_URL')
ODOO_DB = os.getenv('ODOO_DB')
ODOO_USER = os.getenv('ODOO_USER')
ODOO_PASSWORD = os.getenv('ODOO_PASSWORD')

def get_odoo_connection():
    common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
    uid = common.authenticate(ODOO_DB, ODOO_USER, ODOO_PASSWORD, {})
    models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
    return uid, models


@app.route('/', methods=['GET', 'POST'])
def index():
    reparation_info = None
    erreur = None

    if request.method == 'POST':
        immatriculation = request.form.get('immatriculation', '').strip()

        try:
            uid, models = get_odoo_connection()

            vehicule_ids = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'garage.vehicule', 'search',
                [[['immatriculation', '=', immatriculation]]]
            )

            if not vehicule_ids:
                erreur = "Aucun véhicule trouvé avec cette immatriculation."
            else:
                reparation_ids = models.execute_kw(
                    ODOO_DB, uid, ODOO_PASSWORD,
                    'garage.reparation', 'search',
                    [[['vehicule_id', '=', vehicule_ids[0]]]],
                    {'order': 'date_entree desc', 'limit': 1}
                )

                if not reparation_ids:
                    erreur = "Aucune réparation en cours pour ce véhicule."
                else:
                    reparation_data = models.execute_kw(
                        ODOO_DB, uid, ODOO_PASSWORD,
                        'garage.reparation', 'read',
                        [reparation_ids],
                        {'fields': ['name', 'statut', 'date_entree', 'date_sortie', 'mecanicien_id']}
                    )
                    reparation_info = reparation_data[0]

        except Exception as e:
            erreur = f"Erreur de connexion à Odoo : {e}"

    return render_template('index.html', reparation=reparation_info, erreur=erreur)


if __name__ == '__main__':
    app.run(debug=True, port=5000)