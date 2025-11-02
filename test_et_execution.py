from interface_foot import construire_interface

if __name__ == "__main__":
    fenetre, creer_table, rafraichir = construire_interface()
    try:
        creer_table()
    except:
        pass
    rafraichir()
    fenetre.mainloop()
