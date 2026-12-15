from database import Database

db = Database()
print("Connexion reussie !")
print("Tables :", [list(r.values())[0] for r in db.fetch_all("SHOW TABLES")])
print("Nombre de clients :", db.fetch_one("SELECT COUNT(*) AS n FROM client")["n"])
db.close()