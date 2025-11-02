import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from main_fonctions import (
    TABLES_AUTORISEES, creer_table, afficher,
    insertion_dynamique, rechercher_par_id,
    supprimer_par_id, modifier_par_id, tab_autorise
)

MODELES = {
    "joueur": [("joueur_id", False), ("nom", True), ("poste", False), ("age", False), ("numero", False)],
    "match": [("match_id", False), ("date_match", True), ("adversaire", True),
              ("score_club", True), ("score_adversaire", True)],
    "performance": [("performance_id", False), ("buts", True), ("passes", True),
                    ("carton_jaune", True), ("carton_rouge", True),
                    ("joueur_id", True), ("match_id", True)]
}


def construire_interface():
    fenetre = tk.Tk()
    fenetre.title("Gestion Club Foot")
    fenetre.geometry("900x500")

    table_choisie = tk.StringVar(value="joueur")
    champs = {}


    tk.Label(fenetre, text="⚽ Gestion du Club de Foot ⚽", font=("Arial", 18, "bold")).pack(pady=10)


    zone_choix = tk.Frame(fenetre)
    zone_choix.pack()
    tk.Label(zone_choix, text="Table :").pack(side="left")
    liste = ttk.Combobox(zone_choix, values=TABLES_AUTORISEES, textvariable=table_choisie, state="readonly", width=15)
    liste.pack(side="left", padx=5)



    cadre_formulaire = tk.LabelFrame(fenetre, text="Formulaire")
    cadre_formulaire.pack(fill="x", padx=10, pady=5)


    cadre_boutons = tk.Frame(fenetre)
    cadre_boutons.pack(pady=5)


    cadre_tableau = tk.Frame(fenetre)
    cadre_tableau.pack(fill="both", expand=True, padx=10, pady=10)
    table_vue = ttk.Treeview(cadre_tableau, show="headings")
    table_vue.pack(side="left", fill="both", expand=True)
    scroll = ttk.Scrollbar(cadre_tableau, command=table_vue.yview)
    scroll.pack(side="right", fill="y")
    table_vue.configure(yscrollcommand=scroll.set)



    def construire_formulaire(table):
        for w in cadre_formulaire.winfo_children():
            w.destroy()
        champs.clear()
        ligne = 0
        for col, obligatoire in MODELES[table]:
            tk.Label(cadre_formulaire, text=f"{col}{' *' if obligatoire else ''}").grid(row=ligne, column=0, padx=5, pady=3, sticky="w")
            if table == "performance" and col in ["joueur_id", "match_id"]:
                cb = ttk.Combobox(cadre_formulaire, width=22, state="readonly")
                if col == "joueur_id":
                    cols, rows = afficher("joueur")
                    cb["values"] = [f"{r[0]} - {r[1]}" for r in rows] if rows else []
                else:
                    cols, rows = afficher("match")
                    cb["values"] = [f"{r[0]} - {r[2]}" for r in rows] if rows else []
                cb.grid(row=ligne, column=1, padx=5, pady=3)
                champs[col] = cb
            else:
                e = tk.Entry(cadre_formulaire, width=25)
                e.grid(row=ligne, column=1, padx=5, pady=3)
                if col.endswith("_id"):
                    e.config(state="readonly")
                champs[col] = e
            ligne += 1

    def afficher_donnees(cols, rows):
        table_vue.delete(*table_vue.get_children())
        table_vue["columns"] = cols
        for c in cols:
            table_vue.heading(c, text=c)
            table_vue.column(c, width=100)
        for r in rows:
            table_vue.insert("", "end", values=r)

    def rafraichir():
        t = table_choisie.get()
        if not tab_autorise(t): return
        construire_formulaire(t)
        cols, rows = afficher(t)
        if cols: afficher_donnees(cols, rows)

    def lire_champs():
        data = {}
        for k, widget in champs.items():
            if isinstance(widget, ttk.Combobox):
                val = widget.get()
                data[k] = val.split(" - ")[0] if val else ""
            elif widget["state"] != "readonly":
                data[k] = widget.get().strip()
        return data

    def inserer():
        t = table_choisie.get()
        insertion_dynamique(t, lire_champs())
        rafraichir()

    def modifier():
        t = table_choisie.get()
        id_col = f"{t}_id"
        id_val = champs[id_col].get().strip()
        if not id_val:
            messagebox.showinfo("Info", "Sélectionnez une ligne d'abord.")
            return
        modifier_par_id(t, id_val, lire_champs())
        rafraichir()

    def supprimer():
        t = table_choisie.get()
        id_col = f"{t}_id"
        id_val = champs[id_col].get().strip()
        if not id_val:
            messagebox.showinfo("Info", "Sélectionnez une ligne d'abord.")
            return
        if messagebox.askyesno("Confirmation", f"Supprimer {t}_id = {id_val} ?"):
            supprimer_par_id(t, id_val)
            rafraichir()

    def rechercher():
        t = table_choisie.get()
        i = simpledialog.askinteger("Recherche", f"Entrez l'ID de {t} :")
        if i is None: return
        c, r = rechercher_par_id(t, i)
        if c: afficher_donnees(c, r)

    def remplir_formulaire(event):
        sel = table_vue.selection()
        if not sel: return
        val = table_vue.item(sel[0])["values"]
        cols = table_vue["columns"]
        for i, c in enumerate(cols):
            if c in champs:
                w = champs[c]
                if isinstance(w, ttk.Combobox):
                    for option in w["values"]:
                        if option.startswith(str(val[i])):
                            w.set(option)
                            break
                else:
                    w.config(state="normal")
                    w.delete(0, tk.END)
                    w.insert(0, str(val[i]))
                    if c.endswith("_id"):
                        w.config(state="readonly")


    for (txt, cmd) in [("Afficher", rafraichir), ("Insérer", inserer),
                       ("Modifier", modifier), ("Supprimer", supprimer),
                       ("Rechercher", rechercher)]:
        tk.Button(cadre_boutons, text=txt, width=10, command=cmd).pack(side="left", padx=5)

    liste.bind("<<ComboboxSelected>>", lambda e: rafraichir())
    table_vue.bind("<<TreeviewSelect>>", remplir_formulaire)


    return fenetre, creer_table, rafraichir
