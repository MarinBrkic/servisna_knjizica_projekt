from pony.orm import Database, Required, PrimaryKey, Set
from datetime import date

# Inicijalizacija baze
db = Database()

class Vozilo(db.Entity):
    broj_sasije = PrimaryKey(str)
    naziv = Required(str)
    model = Required(str)
    godiste = Required(int)
    kilometraza = Required(int)
    # Relacija: Jedno vozilo može imati više servisa
    servisi = Set('Servis') 

class Servis(db.Entity):
    id_servis = PrimaryKey(int, auto=True)
    vozilo = Required(Vozilo) # Poveznica (strani ključ) na vozilo
    datum = Required(date)
    opis = Required(str)
    kilometraza = Required(int)