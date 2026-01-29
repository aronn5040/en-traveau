import json
import os
import win32print
import win32ui
import customtkinter as ctk

donner = "donees.json"



def lire_json():
    if not os.path.exists(donner):
        return []
    try:
        with open(donner, "r", encoding="utf-8") as f:
            data = json.load(f)
            return [p for p in data if isinstance(p, dict)]
    except json.JSONDecodeError:
        return []



def afficher_personne(personne):
    if not personne:
        return
    win = ctk.CTkToplevel(app)
    win.title(f"{personne.get('prenom','')} {personne.get('nom_de_famille','')}")
    win.geometry("400x300")

    texte = (
        f"Nom : {personne.get('nom_de_famille','')}\n"
        f"Prénom : {personne.get('prenom','')}\n"
        f"Date de naissance : {personne.get('date_naissance','')}\n"
        f"Lieu de naissance : {personne.get('lieu_naissance','')}\n"
        f"Téléphone : {personne.get('numero_tel','')}\n"
        f"Adresse : {personne.get('adresse','')}"
    )

    textbox = ctk.CTkTextbox(win, width=380, height=250)
    textbox.pack(padx=10, pady=10)
    textbox.insert("0.0", texte)
    textbox.configure(state="disabled")

def sorti_nom_prenom_(nom, prenom):
    data = lire_json()
    trouve = False
    for personne in data:
        if (personne.get("nom_de_famille","").lower() == nom.lower() and
            personne.get("prenom","").lower() == prenom.lower()):
            trouve = True
            afficher_personne(personne)
    if not trouve:
        win = ctk.CTkToplevel(app)
        win.title("Résultat")
        ctk.CTkLabel(win, text="Aucune personne trouvée").pack(padx=20, pady=20)

def sorti_donees_gui(nom):
    data = lire_json()
    personnes_trouvees = [p for p in data if p.get("nom_de_famille","").lower() == nom.lower()]

    if not personnes_trouvees:
        win = ctk.CTkToplevel(app)
        win.title("Résultat")
        ctk.CTkLabel(win, text="Aucune personne trouvée avec ce nom de famille.").pack(padx=20, pady=20)
        return

    if len(personnes_trouvees) == 1:
        afficher_personne(personnes_trouvees[0])
    else:
        win = ctk.CTkToplevel(app)
        win.title(f"{len(personnes_trouvees)} personnes trouvées")
        win.geometry("300x150")
        ctk.CTkLabel(win, text="Sélectionnez le prénom").pack(pady=5)
        prenoms = [p.get("prenom","") for p in personnes_trouvees]
        choix_menu = ctk.CTkOptionMenu(win, values=prenoms,
                                       command=lambda val: sorti_nom_prenom_(nom, val))
        choix_menu.pack(pady=10)



def creer_fichier_texte(personnes, nom_fichier="fiche_personnes.txt"):
    if not personnes:
        return nom_fichier
    
   
    toutes_cles = set()
    for p in personnes:
        if isinstance(p, dict):
            toutes_cles.update(p.keys())
    toutes_cles = sorted(toutes_cles)
    
   
    largeur = {}
    for cle in toutes_cles:
        largeur[cle] = max(len(str(p.get(cle, ""))) for p in personnes)
        largeur[cle] = max(largeur[cle], len(cle))
    
    with open(nom_fichier, "w", encoding="utf-8") as f:
       
        header = " | ".join(f"{cle.capitalize():<{largeur[cle]}}" for cle in toutes_cles)
        f.write(header + "\n")
        f.write("-" * len(header) + "\n")
        
      
        for p in personnes:
            ligne = " | ".join(f"{str(p.get(cle, '')):<{largeur[cle]}}" for cle in toutes_cles)
            f.write(ligne + "\n")
    
    return nom_fichier


import win32print
import win32ui
import win32con

def imprimer_fichier_texte(nom_fichier):
    printer_name = win32print.GetDefaultPrinter()
    hDC = win32ui.CreateDC()
    hDC.CreatePrinterDC(printer_name)
    hDC.StartDoc(nom_fichier)
    
    font = win32ui.CreateFont({"name": "Consolas", "height": 75})
    hDC.SelectObject(font)
    
    ligne_hauteur = 100 
    page_height = hDC.GetDeviceCaps(win32con.VERTRES)  
    y = 0
    
    hDC.StartPage()
    
    with open(nom_fichier, "r", encoding="utf-8") as f:
        for line in f:
            if y + ligne_hauteur > page_height:  
                hDC.EndPage()
                hDC.StartPage()
                y = 0  
            hDC.TextOut(0, y, line.rstrip("\n"))
            y += ligne_hauteur
    
    hDC.EndPage()
    hDC.EndDoc()
    hDC.DeleteDC()




def input_info():
    def submit():
        nom_val = nom_entry.get().strip()
        prenom_val = prenom_entry.get().strip()
        date_val = date_entry.get().strip()
        tel_val = numero_entry.get().strip()
        lieu_val = lieu_entry.get().strip()
        adresse_val = adresse_entry.get().strip()

        if not (nom_val and prenom_val and date_val and tel_val and lieu_val and adresse_val):
            error_label.configure(text="Tous les champs doivent être remplis")
            return

        try:
            data_personne = {
                "nom_de_famille": nom_val,
                "prenom": prenom_val,
                "date_naissance": int(date_val) if date_val.isdigit() else date_val,
                "lieu_naissance": lieu_val,
                "numero_tel": int(tel_val) if tel_val.isdigit() else tel_val,
                "adresse": adresse_val
            }
        except ValueError:
            error_label.configure(text="Date et téléphone doivent être numériques")
            return

        all_data = lire_json()
        all_data.append(data_personne)

        with open(donner, "w", encoding="utf-8") as f:
            json.dump(all_data, f, indent=4, ensure_ascii=False)

        info.destroy()

    info = ctk.CTkToplevel(app)
    info.title("Formulaire")
    info.geometry("400x420")

    nom_entry = ctk.CTkEntry(info, placeholder_text="Nom de famille"); nom_entry.pack(pady=5)
    prenom_entry = ctk.CTkEntry(info, placeholder_text="Prénom"); prenom_entry.pack(pady=5)
    date_entry = ctk.CTkEntry(info, placeholder_text="Date de naissance"); date_entry.pack(pady=5)
    lieu_entry = ctk.CTkEntry(info, placeholder_text="Lieu de naissance"); lieu_entry.pack(pady=5)
    numero_entry = ctk.CTkEntry(info, placeholder_text="Numéro de téléphone"); numero_entry.pack(pady=5)
    adresse_entry = ctk.CTkEntry(info, placeholder_text="Adresse"); adresse_entry.pack(pady=5)
    error_label = ctk.CTkLabel(info, text="", text_color="red"); error_label.pack(pady=5)
    ctk.CTkButton(info, text="Enregistrer", command=submit).pack(pady=10)



def two(nom_recherche=None):
    if not nom_recherche:
        return
    data = lire_json()
    personnes = [p for p in data if p.get("nom_de_famille","").lower() == nom_recherche.lower()]

    if not personnes:
        win = ctk.CTkToplevel(app)
        win.title("Aucun résultat")
        ctk.CTkLabel(win, text="Aucune personne trouvée").pack(padx=20, pady=20)
        return

    win = ctk.CTkToplevel(app)
    win.title("Modifier une personne")
    win.geometry("420x520")
    personne = personnes[0]

    if len(personnes) > 1:
        noms = [f"{p.get('prenom','')} {p.get('nom_de_famille','')}" for p in personnes]

        def choisir(choice):
            nonlocal personne
            personne = personnes[noms.index(choice)]
            remplir()
        menu = ctk.CTkOptionMenu(win, values=noms, command=choisir)
        menu.pack(pady=10)
        menu.set(noms[0])

    entry_nom = ctk.CTkEntry(win); entry_nom.pack(pady=5)
    entry_prenom = ctk.CTkEntry(win); entry_prenom.pack(pady=5)
    entry_date = ctk.CTkEntry(win); entry_date.pack(pady=5)
    entry_lieu = ctk.CTkEntry(win); entry_lieu.pack(pady=5)
    entry_tel = ctk.CTkEntry(win); entry_tel.pack(pady=5)
    entry_adresse = ctk.CTkEntry(win); entry_adresse.pack(pady=5)

    def remplir():
        entry_nom.delete(0,"end"); entry_prenom.delete(0,"end")
        entry_date.delete(0,"end"); entry_lieu.delete(0,"end")
        entry_tel.delete(0,"end"); entry_adresse.delete(0,"end")

        entry_nom.insert(0, personne.get("nom_de_famille",""))
        entry_prenom.insert(0, personne.get("prenom",""))
        entry_date.insert(0, personne.get("date_naissance",""))
        entry_lieu.insert(0, personne.get("lieu_naissance",""))
        entry_tel.insert(0, personne.get("numero_tel",""))
        entry_adresse.insert(0, personne.get("adresse",""))

    remplir()

    erreur = ctk.CTkLabel(win, text=""); erreur.pack(pady=5)

    def sauvegarder():
        try:
            personne["nom_de_famille"] = entry_nom.get().strip()
            personne["prenom"] = entry_prenom.get().strip()
            personne["date_naissance"] = int(entry_date.get().strip()) if entry_date.get().strip().isdigit() else entry_date.get().strip()
            personne["lieu_naissance"] = entry_lieu.get().strip()
            personne["numero_tel"] = int(entry_tel.get().strip()) if entry_tel.get().strip().isdigit() else entry_tel.get().strip()
            personne["adresse"] = entry_adresse.get().strip()

            with open(donner, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            win.destroy()
        except ValueError:
            erreur.configure(text="Date et téléphone doivent être numériques")

    ctk.CTkButton(win, text="Enregistrer", command=sauvegarder).pack(pady=15)


def recherche():
    win = ctk.CTkToplevel(app)
    win.title("Recherche")
    win.geometry("300x150")

    ctk.CTkLabel(win, text="Nom de famille").pack(pady=5)
    nom_entry = ctk.CTkEntry(win, placeholder_text="Entrer le nom de famille"); nom_entry.pack(pady=5)
    ctk.CTkButton(win, text="Modifier / Rechercher", command=lambda: two(nom_entry.get().strip())).pack(pady=10)

def afficher_toutes_donees():
    win = ctk.CTkToplevel(app)
    win.title("Afficher toutes données")
    win.geometry("350x150")
    nom_entry = ctk.CTkEntry(win, placeholder_text="Entrer le nom"); nom_entry.pack(pady=5)
    ctk.CTkButton(win, text="Afficher", command=lambda: [sorti_donees_gui(nom_entry.get().strip()), win.destroy()]).pack(pady=10)

def creer_fichier_pour_impression():
    data = lire_json()
    if not data:
        win = ctk.CTkToplevel(app)
        win.title("Erreur")
        ctk.CTkLabel(win, text="Aucune donnée à enregistrer").pack(padx=20, pady=20)
        return
    nom_fichier = creer_fichier_texte(data)
    win = ctk.CTkToplevel(app)
    win.title("Succès")
    ctk.CTkLabel(win, text=f"Fichier créé : {nom_fichier}").pack(padx=20, pady=20)

def imprimer_toutes_donnees():
    nom_fichier = "fiche_personnes.txt"
    if not os.path.exists(nom_fichier):
        win = ctk.CTkToplevel(app)
        win.title("Erreur")
        ctk.CTkLabel(win, text="Fichier introuvable. Créez-le d'abord").pack(padx=20, pady=20)
        return
    imprimer_fichier_texte(nom_fichier)
    win = ctk.CTkToplevel(app)
    win.title("Impression")
    ctk.CTkLabel(win, text="Impression lancée").pack(padx=20, pady=20)



app = ctk.CTk()

def main():
    app.title("Bienvenue")
    app.geometry("800x500")
    frame = ctk.CTkFrame(app)
    frame.pack(expand=True, fill="both")

    ctk.CTkLabel(frame, text="Renseignement").pack(pady=10)
    ctk.CTkButton(frame, text="Entrer renseignement", command=input_info).pack(pady=10)

    ctk.CTkLabel(frame, text="Chercher un utilisateur").pack(pady=10)
    ctk.CTkButton(frame, text="Chercher / Modifier", command=recherche).pack(pady=10)

    ctk.CTkLabel(frame, text="Autres actions").pack(pady=20)
    ctk.CTkButton(frame, text="Afficher toutes données par nom", command=afficher_toutes_donees).pack(pady=10)
    ctk.CTkButton(frame, text="Créer fichier texte pour impression", command=creer_fichier_pour_impression).pack(pady=10)
    ctk.CTkButton(frame, text="Imprimer toutes données", command=imprimer_toutes_donnees).pack(pady=10)

if __name__ == "__main__":
    main()
    app.mainloop()
