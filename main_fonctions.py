import sqlite3
from tkinter import messagebox
TABLES_AUTORISEES = ["match", "joueur", "performance"]
def tab_autorise(tab):
    if tab not in TABLES_AUTORISEES:
        messagebox.showerror("Erreur", f"Table '{tab}' non autorisée.")
        return False
    return True
def get_cursor():
    conn = sqlite3.connect("club_de_foot.db")  # Nom de la base
    return (conn, conn.cursor())

def close_connection(con):
    if con:
        con.close()

def creer_table():
    (conn,cursor)= get_cursor()
    try:
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS joueur(
        joueur_id INTEGER PRIMARY KEY AUTOINCREMENT,
        nom TEXT NOT NULL,
        poste TEXT,
        age INTEGER,
        numero INTEGER)
        """)
        cursor.execute("""CREATE TABLE IF NOT EXISTS match(
        match_id INTEGER PRIMARY KEY AUTOINCREMENT,
        date_match TEXT NOT NULL,
        adversaire TEXT NOT NULL,
        score_club INTEGER NOT NULL,
        score_adversaire INTEGER NOT NULL)
                       """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS performance(
        performance_id INTEGER PRIMARY KEY AUTOINCREMENT,
        buts INTEGER NOT NULL,
        passes INTEGER NOT NULL,
        carton_jaune INTEGER NOT NULL,
        carton_rouge INTEGER NOT NULL,
        joueur_id INTEGER,
        match_id INTEGER,
        FOREIGN KEY(joueur_id) REFERENCES joueur(joueur_id) ON DELETE CASCADE,
        FOREIGN KEY(match_id) REFERENCES match(match_id) ON DELETE CASCADE)
            """)
        conn.commit()
        messagebox.showinfo("Succes", "Table creer avec succes")

    except Exception as e:
        messagebox.showerror("Erreur", f"erreur lors de la creation des tables :\n{e}")
    finally:
        close_connection(conn)
def afficher(table):
    if not tab_autorise(table):
        return None,None
    (conn, cursor)= get_cursor()
    try:
        cursor.execute(f"SELECT * FROM {table}")
        rows = cursor.fetchall()
        colonnes=[description[0] for description in cursor.description]
        return colonnes,rows
    except Exception as e:
        messagebox.showerror("Erreur",f"Erreur lors de l'affichage de la table '{table}' :\n{e}")
        return None,None
    finally:
        close_connection(conn)
def insertion_dynamique(table,data):
    if tab_autorise(table)==False:
        messagebox.showerror("Erreur", f"Table '{table}' non autorisée.")
        return False
    (conn,cursor)= get_cursor()
    try :
        colonnes=','.join(data.keys())
        placeholders=','.join(["?"]*len(data.keys()))
        requette=f"INSERT INTO {table} ({colonnes}) VALUES ({placeholders})"
        cursor.execute(requette,tuple(data.values()))
        conn.commit()
        messagebox.showinfo("Succes", "Table inseree avec succes")
        return True
    except Exception as e:
        messagebox.showerror("Erreur", f"Erreur lors de l'insertion dans la '{table}' :\n{e}.")
        return False
    finally :
        close_connection(conn)
def rechercher_par_id(table, id_val):
    if not tab_autorise(table):
        messagebox.showerror("Erreur", f"Table '{table}' non autorisée.")
        return None,None
    conn, cursor = get_cursor()
    try :
        id_colonne=f"{table}_id"
        cursor.execute(f"SELECT * FROM {table} WHERE {id_colonne}=?",(id_val,))
        row = cursor.fetchone()
        colonnes=[description[0] for description in cursor.description]
        if row:
            return colonnes,[row]
        else:
            messagebox.showinfo("Information", f"Aucune ligne trouvée avec {id_colonne} = {id_val}")
            return colonnes,[]
    except Exception as e:
        messagebox.showerror("Erreur", f"Erreur lors de la recherche dans '{table}':\n{e}")
        return None,None
    finally:
        close_connection(conn)
def supprimer_par_id(table, id_val):
    if tab_autorise(table)==False:
        messagebox.showerror("Erreur",f"Table '{table}' est non autorisee.")
        return False
    conn, cursor = get_cursor()
    try :
        id_colonne = f"{table}_id"
        if table == "joueur":
            cursor.execute("DELETE FROM performance WHERE joueur_id=?", (id_val,))
        elif table == "match":
            cursor.execute("DELETE FROM performance WHERE match_id=?", (id_val,))
        cursor.execute(f"DELETE FROM {table} WHERE {id_colonne}=?", (id_val,))
        conn.commit()
        messagebox.showinfo("Succes", "Table suppression avec succes")
        return True
    except Exception as e:
        messagebox.showerror("Erreur",f"Erreur lors de la suppression dans '{table}':\n{e}")
        return False   ,
    finally:
        close_connection(conn)
def modifier_par_id(table, id_val,new_data):
    if tab_autorise(table)==False:
        messagebox.showerror("Erreur",f"la table '{table}' non autorisee")
        return False
    conn,cursor = get_cursor()
    try:
        id_colonne=f"{table}_id"
        sett=",".join([f"{col}=?" for col in new_data.keys()])
        valeurs=list(new_data.values())
        valeurs.append(id_val)
        requette=f"UPDATE {table} SET {sett} WHERE {id_colonne}=?"
        cursor.execute(requette,valeurs)
        conn.commit()
        messagebox.showinfo("Succes", "Table modifiee avec succes")
        return True
    except Exception as e:
        messagebox.showerror("Erreur",f"Erreur lors de la modification dans la table '{table}':\n{e}")
        return False
    finally:
        close_connection(conn)




