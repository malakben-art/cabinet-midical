"""Classe Database : une seule responsabilite -> parler a MySQL."""

import mysql.connector

from config import DB_CONFIG


class Database:
    def __init__(self):
        self.conn = mysql.connector.connect(**DB_CONFIG)

    def fetch_all(self, sql, params=None):
        """Retourne une liste de dictionnaires (une ligne = un dict)."""
        cur = self.conn.cursor(dictionary=True)
        try:
            cur.execute(sql, params or ())
            return cur.fetchall()
        finally:
            cur.close()

    def fetch_one(self, sql, params=None):
        """Retourne un seul dictionnaire (ou None)."""
        cur = self.conn.cursor(dictionary=True)
        try:
            cur.execute(sql, params or ())
            return cur.fetchone()
        finally:
            cur.close()

    def execute(self, sql, params=None):
        """INSERT / UPDATE / DELETE. Retourne l'id genere (si INSERT)."""
        cur = self.conn.cursor()
        try:
            cur.execute(sql, params or ())
            self.conn.commit()
            return cur.lastrowid
        finally:
            cur.close()

    def close(self):
        self.conn.close()