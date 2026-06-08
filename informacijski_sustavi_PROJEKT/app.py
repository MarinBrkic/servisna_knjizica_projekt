from flask import Flask, render_template, request, jsonify
from pony.orm import db_session, commit, select
from models import db, Vozilo, Servis
from datetime import datetime

app = Flask(__name__)

# Povezivanje PonyORM baze na SQLite datoteku
# Baza će se automatski kreirati lokalno u istoj mapi
db.bind(provider='sqlite', filename='servisna_knjizica.sqlite', create_db=True)
db.generate_mapping(create_tables=True)

# Glavna ruta koja vraća naš frontend
@app.route('/')
@db_session
def index():
    # Dohvaćamo sva vozila iz baze (ako ih ima) da ih možemo proslijediti u HTML
    sva_vozila = select(v for v in Vozilo)[:]
    return render_template('index.html', vozila=sva_vozila)

# Ruta za primanje podataka i spremanje novog vozila (POST metoda)
@app.route('/api/vozila', methods=['POST'])
@db_session
def dodaj_vozilo():
    podaci = request.json
    
    # 1. PROVJERA: Koristimo PonyORM exists() metodu
    if Vozilo.exists(broj_sasije=podaci['broj_sasije']):
        return jsonify({"greska": "Vozilo s ovim brojem šasije već postoji u bazi!"}), 400
        
    try:
        # 2. Ako ne postoji, kreiramo novo vozilo
        Vozilo(
            broj_sasije=podaci['broj_sasije'],
            naziv=podaci['naziv'],
            model=podaci['model'],
            godiste=int(podaci['godiste']),
            kilometraza=int(podaci['kilometraza'])
        )
        commit() 
        
        return jsonify({"poruka": "Vozilo uspješno dodano!"}), 201
    except Exception as e:
        return jsonify({"greska": str(e)}), 400


# Ruta za ažuriranje vozila (PUT metoda)
@app.route('/api/vozila/<broj_sasije>', methods=['PUT'])
@db_session
def azuriraj_vozilo(broj_sasije):
    podaci = request.json
    # Pokušavamo pronaći vozilo u bazi prema broju šasije
    vozilo = Vozilo.get(broj_sasije=broj_sasije)
    
    if not vozilo:
        return jsonify({"greska": "Vozilo nije pronađeno"}), 404
    
    try:
        # Ažuriramo atribute vozila novim podacima (šasiju ne mijenjamo jer je primarni ključ!)
        vozilo.naziv = podaci['naziv']
        vozilo.model = podaci['model']
        vozilo.godiste = int(podaci['godiste'])
        vozilo.kilometraza = int(podaci['kilometraza'])
        commit() # Spremamo promjene u bazu
        
        return jsonify({"poruka": "Vozilo uspješno ažurirano!"}), 200
    except Exception as e:
        return jsonify({"greska": str(e)}), 400

# Ruta za brisanje vozila (DELETE metoda)
@app.route('/api/vozila/<broj_sasije>', methods=['DELETE'])
@db_session
def obrisi_vozilo(broj_sasije):
    vozilo = Vozilo.get(broj_sasije=broj_sasije)
    
    if not vozilo:
        return jsonify({"greska": "Vozilo nije pronađeno"}), 404
    
    try:
        vozilo.delete() # PonyORM automatski briše vozilo
        commit()
        return jsonify({"poruka": "Vozilo uspješno obrisano!"}), 200
    except Exception as e:
        return jsonify({"greska": str(e)}), 400

# Ruta za dohvaćanje svih servisa za ODREĐENO vozilo (GET metoda)
@app.route('/api/vozila/<broj_sasije>/servisi', methods=['GET'])
@db_session
def dohvati_servise(broj_sasije):
    vozilo = Vozilo.get(broj_sasije=broj_sasije)
    if not vozilo:
        return jsonify({"greska": "Vozilo nije pronađeno"}), 404
        
    # Dohvaćamo sve servise tog vozila i pretvaramo ih u listu rječnika
    servisi_lista = []
    for s in vozilo.servisi:
        servisi_lista.append({
            "id_servis": s.id_servis,
            "datum": s.datum,
            "opis": s.opis,
            "kilometraza": s.kilometraza
        })
        
    return jsonify(servisi_lista), 200

# Ruta za dodavanje NOVOG servisa za određeno vozilo (POST metoda)
@app.route('/api/vozila/<broj_sasije>/servisi', methods=['POST'])
@db_session
def dodaj_servis(broj_sasije):
    vozilo = Vozilo.get(broj_sasije=broj_sasije)
    if not vozilo:
        return jsonify({"greska": "Vozilo nije pronađeno"}), 404
        
    podaci = request.json
    try:
        Servis(
            datum=podaci['datum'],
            opis=podaci['opis'],
            kilometraza=int(podaci['kilometraza']),
            vozilo=vozilo # Ovdje povezujemo servis s pronađenim vozilom!
        )
        commit()
        return jsonify({"poruka": "Servis uspješno evidentiran!"}), 201
    except Exception as e:
        return jsonify({"greska": str(e)}), 400


# 1. RUTA ZA PRIKAZ STRANICE SERVISA (HTML)
@app.route('/vozila/<broj_sasije>/servisi')
@db_session
def servisi_stranica(broj_sasije):
    vozilo = Vozilo.get(broj_sasije=broj_sasije)
    if not vozilo:
        return "Vozilo nije pronađeno", 404
    # Dohvaćamo servise i sortiramo ih od novijih prema starijima
    servisi = vozilo.servisi.select().order_by(lambda s: s.datum)
    return render_template('servisi.html', vozilo=vozilo, servisi=servisi)

# 2. RUTA ZA BRISANJE SERVISA
@app.route('/api/servisi/<int:id_servis>', methods=['DELETE'])
@db_session
def obrisi_servis(id_servis):
    servis = Servis.get(id_servis=id_servis)
    if not servis:
        return jsonify({"greska": "Servis nije pronađen"}), 404
    try:
        servis.delete()
        commit()
        return jsonify({"poruka": "Servis uspješno obrisan!"}), 200
    except Exception as e:
        return jsonify({"greska": str(e)}), 400

# 3. RUTA ZA UREĐIVANJE SERVISA (PUT metoda)
@app.route('/api/servisi/<int:id_servis>', methods=['PUT'])
@db_session
def azuriraj_servis(id_servis):
    servis = Servis.get(id_servis=id_servis)
    if not servis:
        return jsonify({"greska": "Servis nije pronađen"}), 404
    podaci = request.json
    try:
        servis.datum = podaci['datum']
        servis.opis = podaci['opis']
        servis.kilometraza = int(podaci['kilometraza'])
        commit()
        return jsonify({"poruka": "Servis uspješno ažuriran!"}), 200
    except Exception as e:
        return jsonify({"greska": str(e)}), 400


if __name__ == '__main__':
    # host='0.0.0.0' je ključan za kasnije kada budemo ovo stavljali u Docker!
    app.run(debug=True, host='0.0.0.0', port=5000)