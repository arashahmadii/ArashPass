import secrets  # Tolid character haye tasadofi amn baraye password generator
import string  # Dastresi be horoof, adad va alamat haye khas
import webbrowser  # Baz kardan link GitHub dar browser pishfarz
from pathlib import Path  # Modiriat masir file ha
from tkinter import Canvas, messagebox  # Canvas baraye tasvir paszamine va messagebox baraye payam ha

import customtkinter as ctk  # Sakhtan rabete karbari desktop ba CustomTkinter
from PIL import Image, ImageDraw, ImageOps, ImageTk  # Pardazesh va namayesh tasvir dar Tkinter

from database import (  # Import tabe haye database baraye hesab va ramz ha
    add_password,  # Tabe zakhire ramz jadid dar SQLite
    delete_password,  # Tabe hazf record motalegh be karbar
    get_passwords_for_user,  # Tabe gereftan list ramz haye karbar
    get_user_by_username,  # Tabe jostojoo karbar az username
    init_db,  # Tabe ijad table haye database
    login_user,  # Tabe barrasi username va master password
    register_user,  # Tabe sabtenam user ba hash master password
    update_password,  # Tabe virayesh record ramznegari shode
)
from security import decrypt_password, derive_encryption_key  # Tabe haye ramzgoshaei va sakhtan kelid az master password


BG = "#071B15"  # Rang paszamine moshtarak safahat
SIDEBAR = "#091D17"  # Rang paszamine Sidebar
CONTENT_BG = "#0B211A"  # Rang paszamine ghsemat asli Dashboard
CARD = "#112D23"  # Rang card haye Dashboard
ROW = "#19382D"  # Rang radif haye list va field ha
BORDER = "#2A624A"  # Rang border card va field
GREEN = "#29A775"  # Rang dokme haye asli
GREEN_HOVER = "#23865E"  # Rang hover dokme haye asli
TEXT = "#F0FFF6"  # Rang matn asli rabete karbari
MUTED = "#A6C6B6"  # Rang matn haye kamrang va rahnama
RED = "#E65C65"  # Rang khatar va hazf

current_user = None  # Etelaat karbar faal faghat dar hafeze negahdari mishavad
IMAGE_PATH = Path(__file__).resolve().parent / "assets" / "welcome.png"  # Masir tasvir kenar file main.py
welcome_source = Image.open(IMAGE_PATH).convert("RGB")  # Khandan tasvir asli baraye safahat Login va Register


def generate_password():  # Tabe tolid yek password 16-characteri tasadofi
    characters = string.ascii_letters + string.digits + string.punctuation  # Majmooe character haye momken
    password = ""  # Shoroo ba yek reshte khali
    for _ in range(16):  # 16 bar yek character tasadofi entekhab mikonim
        password += secrets.choice(characters)  # Entekhab character tasadofi ba secrets
    return password  # Bargardan password kamel be seda zanande


def fill_generated_password():  # Tabe gharar dadan ramz tolid shode dar form
    site_password_entry.delete(0, "end")  # Pak kardan meghdar ghabli field password
    site_password_entry.insert(0, generate_password())  # Gharar dadan ramz jadid dar field password


def toggle_site_password():  # Tabe namayesh ya makhfi kardan password form
    if site_password_entry.cget("show") == "*":  # Barrasi vaziyat faeli field password
        site_password_entry.configure(show="")  # Namayesh ramz be sorate matn
        toggle_site_password_button.configure(text="Verbergen")  # Taghir neveshte dokme be Verbergen
    else:  # Dar gheyr in soorat field az ghabl namayesh dade shode
        site_password_entry.configure(show="*")  # Makhfi kardan dobare ramz
        toggle_site_password_button.configure(text="Anzeigen")  # Bargardan neveshte dokme be Anzeigen


def clear_register_passwords():  # Pak kardan do field password dar Register
    register_password_entry.delete(0, "end")  # Pak kardan Master-Passwort az field aval
    register_password_bes_entry.delete(0, "end")  # Pak kardan tekrar Master-Passwort


def login():  # Tabe barrasi etebar va vorood karbar
    global current_user  # Emkan taghir current_user dar scope asli
    username = username_entry.get().strip()  # Khandan username va hazf fasele haye ezafi
    password = password_entry.get()  # Khandan master password bedoon strip baraye hefz meghdar asli

    if not username:  # Barrasi khali boodan username
        login_canvas.itemconfigure(login_error_id, text="Bitte Benutzername eingeben!", fill="#FF9595")  # Namayesh payam khata rooye Canvas bedoon rectangle
        return  # Tavaghof Login dar soorat username khali
    if not password:  # Barrasi khali boodan master password
        login_canvas.itemconfigure(login_error_id, text="Bitte Master-Passwort eingeben!", fill="#FF9595")  # Namayesh khata baraye password khali
        return  # Tavaghof Login dar soorat password khali

    login_canvas.itemconfigure(login_error_id, text="")  # Pak kardan payam ghabli
    if not login_user(username, password):  # Barrasi dorosti username va master password
        login_canvas.itemconfigure(login_error_id, text="Benutzername oder Passwort falsch!", fill="#FF9595")  # Namayesh payam vaghti etebarsanji rad mishavad
        return  # Edame nadadan dar soorat vorood namovafagh

    user = get_user_by_username(username)  # Daryaft user_id va salt baad az etebarsanji
    fernet_key = derive_encryption_key(password, user[3])  # Sakhtan kelid ramzgoshaei ba master password
    password_entry.delete(0, "end")  # Pak kardan master password az field Login
    current_user = {"id": user[0], "username": user[1], "fernet_key": fernet_key}  # Session faal dar hafeze
    welcome_label.configure(text=f"Hallo {username}")  # Namayesh payam khosh amad ba username
    show_dashboard()  # Raftan be Dashboard pas az vorood movafagh


def register():  # Tabe sabtenam hesab jadid
    username = register_username_entry.get().strip()  # Khandan username az form Register
    password = register_password_entry.get()  # Khandan master password jadid
    confirm_password = register_password_bes_entry.get()  # Khandan tekrar master password

    if not username:  # Barrasi khali naboodan username
        register_canvas.itemconfigure(register_error_id, text="Bitte Benutzername eingeben!", fill="#FF9595")  # Payam khata baraye username khali
        clear_register_passwords()  # Pak kardan field haye hasas
    elif not password:  # Barrasi khali boodan master password
        register_canvas.itemconfigure(register_error_id, text="Bitte Master-Passwort eingeben!", fill="#FF9595")  # Namayesh khataye master password
        clear_register_passwords()  # Pak kardan password ha pas az khata
    elif not confirm_password:  # Barrasi khali boodan field tekrar password
        register_canvas.itemconfigure(register_error_id, text="Bitte Master-Passwort bestätigen!", fill="#FF9595")  # Namayesh payam baraye tekrar password
        clear_register_passwords()  # Pak kardan field haye password
    elif password != confirm_password:  # Barrasi barabari do password
        register_canvas.itemconfigure(register_error_id, text="Passwörter stimmen nicht überein!", fill="#FF9595")  # Namayesh payam nahamkhani password ha
        clear_register_passwords()  # Pak kardan field haye password
    else:  # Dar soorat dorost boodan tamam input ha
        registered = register_user(username, password)  # Sabt karbar ba hash master password dar SQLite
        if registered:  # Barrasi movafagh boodan insert user
            register_username_entry.delete(0, "end")  # Pak kardan username form pas az sabtenam
            clear_register_passwords()  # Pak kardan password haye register
            login_canvas.itemconfigure(  # Namayesh payam sabtenam rooye Canvas Login
                login_error_id, text="Konto erfolgreich erstellt! Bitte anmelden.", fill="#7EE3A2"  # Matn movafaghiat sabtenam ba rang sabz
            )  # Payam movafaghiat bad az bargasht be Login
            show_login()  # Bargasht be Login baraye vorood hesab jadid
        else:  # Dar soorat username tekrari ya khataye sabt
            register_canvas.itemconfigure(register_error_id, text="Benutzername bereits vergeben!", fill="#FF9595")  # Namayesh khata username tekrari
            clear_register_passwords()  # Pak kardan password haye form
            register_username_entry.delete(0, "end")  # Pak kardan username baraye tekrar sabtenam


def show_register():  # Tabe namayesh safhe Register
    register_canvas.itemconfigure(register_error_id, text="")  # Pak kardan khataye ghabli Register
    login_canvas.itemconfigure(login_error_id, text="")  # Pak kardan khataye ghabli Login
    password_entry.delete(0, "end")  # Pak kardan field password Login
    register_password_entry.configure(show="*")  # Makhfi negah dashtan password aval Register
    register_password_bes_entry.configure(show="*")  # Makhfi negah dashtan password tekrar Register
    login_frame.pack_forget()  # Makhfi kardan frame Login
    dashboard_frame.pack_forget()  # Makhfi kardan Dashboard
    register_frame.pack(fill="both", expand=True)  # Register ham tamame panjere 1000x700 ra por mikonad


def show_login():  # Tabe namayesh safhe Login
    password_entry.delete(0, "end")  # Pak kardan master password ghabli
    password_entry.configure(show="*")  # Bargardan namayesh setare baraye password
    clear_register_passwords()  # Pak kardan password haye Register
    register_frame.pack_forget()  # Makhfi kardan safhe Register
    dashboard_frame.pack_forget()  # Makhfi kardan Dashboard
    login_frame.pack(fill="both", expand=True)  # Bargashte mostaghim be safhe Login


def show_dashboard():  # Tabe namayesh va refresh Dashboard
    if current_user is None:  # Barrasi vojood session karbar
        dashboard_frame.pack_forget()  # Makhfi kardan Dashboard baraye karbar logout shode
        show_login()  # Bargasht be Login dar soorat session khali
        return  # Khorooj az tabe baraye jelogiri az dastoorsi ghairmojaz

    register_frame.pack_forget()  # Bastan Register ghabl az Dashboard
    login_frame.pack_forget()  # Bastan Login ghabl az Dashboard
    dashboard_frame.pack(fill="both", expand=True)  # Namayesh Dashboard dar kole panjere
    passwords = get_passwords_for_user(current_user["id"])  # Faghat password haye karbar faal
    search_text = search_entry.get().strip().casefold()  # Jostojoo bedoon hassasiat be bozorgi horoof
    filtered_passwords = [  # Sakhtan list record haye filter shode
        record for record in passwords  # Peymayesh tamam record haye karbar
        if search_text in record[2].casefold() or search_text in record[3].casefold()  # Barrasi website ya username be soorat case-insensitive
    ]  # Filter shodan record ha bar asas Website ya Username

    password_count_label.configure(text=f"{len(passwords)} Einträge")  # Namayesh tedad kolle password haye karbar
    search_result_label.configure(text=f"{len(filtered_passwords)} Treffer")  # Namayesh tedad natayej jostojoo
    for widget in password_list_frame.winfo_children():  # Peymayesh widget haye list ghabli
        widget.destroy()  # Pak kardan list ghabli ghabl az refresh

    if not filtered_passwords:  # Barrasi naboodan natayej jostojoo
        empty_text = "Noch keine Passwörter gespeichert." if not passwords else "Keine Einträge gefunden."  # Entekhab matn monaseb baraye list khali ya jostojoo bi natije
        ctk.CTkLabel(  # Namayesh matn empty state dar list
            password_list_frame,  # Parent frame ya meghdar positional baraye widget
            text=empty_text,  # Matn namayesh dade shode dar widget
            text_color=MUTED,  # Rang matn baraye khanaei dar theme tire
            font=("Calibri", 15),  # Tanzim noe va andaze font
        ).pack(pady=34)  # Namayesh matn empty state dar list
        return  # Khorooj az tabe chun recordi baraye namayesh nist

    for record in filtered_passwords:  # Peymayesh natayej filter shode
        record_frame = ctk.CTkFrame(  # Sakhtan frame monfasel baraye har record
            password_list_frame,  # Parent frame ya meghdar positional baraye widget
            fg_color=ROW,  # Tanzim rang paszamine widget
            corner_radius=10,  # Mizan gerd boodan gooshe haye widget
            height=58,  # Tanzim ertefa widget be pixel
        )  # Sakhtan frame monfasel baraye har record
        record_frame.pack(fill="x", padx=2, pady=5)  # Chideman record dar yek radif ba fasele monaseb
        record_frame.pack_propagate(False)  # Hefz ertefa sabet har radif

        ctk.CTkButton(  # Sakhtan dokme namayesh password hamin record
            record_frame, text="Anzeigen", width=82, height=32, fg_color="#246E54", hover_color="#1C5843",  # Tanzim rang va andaze dokme Anzeigen
            command=lambda encrypted=record[4]: show_saved_password(encrypted)  # Hefz ciphertext hamin record dar callback
        ).pack(side="right", padx=(4, 10))  # Hefz encrypted_password motalegh be har record

        ctk.CTkButton(  # Sakhtan dokme hazf hamin record
            record_frame, text="Löschen", width=76, height=32, fg_color="#9E3440", hover_color="#822B35",  # Tanzim zaher va rang ghermez dokme Loeschen
            command=lambda password_id=record[0]: remove_saved_password(password_id)  # Ersal ID hamin record be tabe hazf
        ).pack(side="right", padx=4)  # Hazf faghat ID hamon record

        ctk.CTkButton(  # Sakhtan dokme virayesh hamin record
            record_frame, text="Bearbeiten", width=88, height=32, fg_color="#235C47", hover_color="#1A4737",  # Tanzim zaher dokme Bearbeiten
            command=lambda selected_record=record: show_edit_password(selected_record)  # Hefz record jari dar callback ba default argument
        ).pack(side="right", padx=4)  # lambda ba default argument record dorost ra hefz mikonad

        record_info = ctk.CTkFrame(record_frame, fg_color="transparent")  # Sakhtan container etelaat website va username
        record_info.pack(side="left", fill="both", expand=True, padx=(12, 4), pady=5)  # Gostaresh container etelaat dar samt chap
        website_text = record[2][:29] + "…" if len(record[2]) > 29 else record[2]  # Kootah kardan nam website toolani baraye hefz layout
        username_text = record[3][:32] + "…" if len(record[3]) > 32 else record[3]  # Kootah kardan username toolani baraye hefz layout
        ctk.CTkLabel(  # Namayesh website ba font bold
            record_info,  # Parent frame ya meghdar positional baraye widget
            text=website_text,  # Matn namayesh dade shode dar widget
            text_color=TEXT,  # Rang matn baraye khanaei dar theme tire
            font=("Calibri", 14, "bold"),  # Tanzim noe va andaze font
            anchor="w",  # Tanzim jahat gharargiri matn
        ).pack(fill="x")  # Namayesh website ba font bold
        ctk.CTkLabel(  # Namayesh username ba rang kamrang
            record_info,  # Parent frame ya meghdar positional baraye widget
            text=username_text,  # Matn namayesh dade shode dar widget
            text_color=MUTED,  # Rang matn baraye khanaei dar theme tire
            font=("Calibri", 12),  # Tanzim noe va andaze font
            anchor="w",  # Tanzim jahat gharargiri matn
        ).pack(fill="x")  # Namayesh username ba rang kamrang


def logout():  # Tabe khorooj az hesab va pak kardan session
    global current_user  # Emkan taghir current_user dar scope asli
    current_user = None  # Hazf etelaat session az hafeze
    password_entry.delete(0, "end")  # Pak kardan password form Login
    password_entry.configure(show="*")  # Makhfi kardan password Login
    site_password_entry.delete(0, "end")  # Pak kardan password form Dashboard
    site_password_entry.configure(show="*")  # Makhfi kardan password Dashboard
    toggle_site_password_button.configure(text="Anzeigen")  # Bargardan neveshte dokme be Anzeigen
    website_entry.delete(0, "end")  # Pak kardan website az form
    site_username_entry.delete(0, "end")  # Pak kardan username az form
    search_entry.delete(0, "end")  # Pak kardan matn jostojoo
    dashboard_frame.pack_forget()  # Makhfi kardan Dashboard
    login_canvas.itemconfigure(login_error_id, text="")  # Pak kardan payam khataye Login
    login_frame.pack(fill="both", expand=True)  # Namayesh dobare Login
    for widget in app.winfo_children():  # Peymayesh panjere haye farzand app
        if isinstance(widget, ctk.CTkToplevel):  # Barrasi inke widget yek popup Toplevel ast
            widget.destroy()  # Bastan popup haye baz hengam Logout


def save_password():  # Tabe zakhire yek password jadid
    if current_user is None:  # Barrasi login boodan karbar
        return  # Khorooj agar karbar session nadarad
    website = website_entry.get().strip()  # Khandan website va hazf fasele haye ezafi
    username = site_username_entry.get().strip()  # Khandan username website va hazf fasele haye ezafi
    password = site_password_entry.get()  # Khandan password be hamon soorat vared shode
    if not website or not username or not password:  # Barrasi por boodan hame field ha
        messagebox.showwarning("Fehlende Angaben", "Bitte Website, Benutzername und Passwort eingeben!", parent=app)  # Namayesh warning agar etelaat naghes ast
        return  # Tavaghof zakhire dar soorat field khali

    add_password(current_user["id"], website, username, password, current_user["fernet_key"])  # Encrypt va sabt dar SQLite
    website_entry.delete(0, "end")  # Pak kardan website pas az zakhire
    site_username_entry.delete(0, "end")  # Pak kardan username pas az zakhire
    site_password_entry.delete(0, "end")  # Pak kardan password pas az zakhire
    site_password_entry.configure(show="*")  # Makhfi kardan dobare password form
    toggle_site_password_button.configure(text="Anzeigen")  # Bargardan neveshte dokme Anzeigen
    show_dashboard()  # Refresh kardan list password ha


def handle_enter(event):  # Tabe modiriat dokme Enter motabegh safhe faal
    if login_frame.winfo_ismapped():  # Barrasi namayesh Login
        login()  # Seda zadan Login ba Enter
    elif register_frame.winfo_ismapped():  # Barrasi namayesh Register
        register()  # Seda zadan Register ba Enter
    elif dashboard_frame.winfo_ismapped():  # Barrasi namayesh Dashboard
        save_password()  # Seda zadan zakhire password ba Enter


def show_saved_password(encrypted_password):  # Tabe popup namayesh password zakhire shode
    if current_user is None:  # Barrasi session faal
        return  # Khorooj agar karbar login nist
    plain_password = decrypt_password(current_user["fernet_key"], encrypted_password)  # Ramzgoshaei dar hafeze
    password_window = ctk.CTkToplevel(app, fg_color=CONTENT_BG)  # Sakhtan panjere popup ba zaher moshtarak
    password_window.title("Passwort anzeigen")  # Tanzim title popup
    password_window.geometry("420x225")  # Tanzim andaze panjere popup
    password_window.transient(app)  # Vabaste kardan popup be panjere asli
    password_window.lift()  # Avardan popup be jelo

    ctk.CTkLabel(  # Namayesh title dar panjere password
        password_window,  # Parent frame ya meghdar positional baraye widget
        text="Gespeichertes Passwort",  # Matn namayesh dade shode dar widget
        text_color=TEXT,  # Rang matn baraye khanaei dar theme tire
        font=("Calibri", 20, "bold"),  # Tanzim noe va andaze font
    ).pack(pady=(20, 12))  # Namayesh title dar panjere password
    decrypted_password_entry = ctk.CTkEntry(  # Sakhtan field password ba halat makhfi
        password_window,  # Parent frame ya meghdar positional baraye widget
        width=325,  # Tanzim arz widget be pixel
        height=40,  # Tanzim ertefa widget be pixel
        show="*",  # Makhfi kardan character haye password
        corner_radius=8,  # Mizan gerd boodan gooshe haye widget
    )  # Sakhtan field password ba halat makhfi
    decrypted_password_entry.insert(0, plain_password)  # Gharar dadan password ramzgoshaei shode dar field
    decrypted_password_entry.configure(state="readonly")  # Gheirefaal kardan edit password dar popup namayesh
    decrypted_password_entry.pack(pady=8)  # Namayesh field password dar popup

    def toggle_password_visibility():  # Tabe toggle namayesh password popup
        decrypted_password_entry.configure(show="" if decrypted_password_entry.cget("show") == "*" else "*")  # Taghir namayesh setare va matn ba shart kootah

    ctk.CTkButton(password_window, text="Anzeigen / Verbergen", width=210, height=38,  # Sakhtan dokme toggle password popup
                  command=toggle_password_visibility, fg_color=GREEN, hover_color=GREEN_HOVER).pack(pady=12)  # Vasl dokme be toggle_password_visibility


def remove_saved_password(password_id):  # Tabe hazf password ba confirmation
    if current_user is None:  # Barrasi session faal ghabl az hazf
        return  # Tavaghof hazf bedoon session
    confirmed = messagebox.askyesno("Bestätigung", "Möchten Sie dieses Passwort wirklich löschen?", parent=app)  # Porsesh taeed az karbar ghabl az hazf
    if confirmed:  # Barrasi taeed karbar
        delete_password(password_id, current_user["id"])  # SQL WHERE id va user_id ra check mikonad
        show_dashboard()  # Refresh list pas az hazf


def show_edit_password(record):  # Tabe sakht popup virayesh password
    if current_user is None:  # Barrasi session faal ghabl az virayesh
        return  # Khorooj agar session nadarim
    edit_window = ctk.CTkToplevel(app, fg_color=CONTENT_BG)  # Sakhtan popup virayesh ba theme tire
    edit_window.title("Passwort bearbeiten")  # Tanzim title popup virayesh
    edit_window.geometry("450x385")  # Tanzim andaze popup virayesh
    edit_window.transient(app)  # Vabaste kardan popup be app
    edit_window.lift()  # Avardan popup baraye namayesh jelo

    ctk.CTkLabel(  # Namayesh header popup virayesh
        edit_window,  # Parent frame ya meghdar positional baraye widget
        text="Passwort bearbeiten",  # Matn namayesh dade shode dar widget
        font=("Calibri", 22, "bold"),  # Tanzim noe va andaze font
        text_color=TEXT,  # Rang matn baraye khanaei dar theme tire
    ).pack(pady=(16, 10))  # Namayesh header popup virayesh
    edit_website_entry = ctk.CTkEntry(  # Sakhtan field Website baraye virayesh
        edit_window,  # Parent frame ya meghdar positional baraye widget
        width=330,  # Tanzim arz widget be pixel
        height=36,  # Tanzim ertefa widget be pixel
        placeholder_text="Website",  # Matn rahnama hengam khali boodan field
    )  # Sakhtan field Website baraye virayesh
    edit_website_entry.insert(0, record[2])  # Gharar dadan website ghabli az record
    edit_website_entry.pack(pady=8)  # Namayesh field website dar popup
    edit_username_entry = ctk.CTkEntry(  # Sakhtan field Username baraye virayesh
        edit_window,  # Parent frame ya meghdar positional baraye widget
        width=330,  # Tanzim arz widget be pixel
        height=36,  # Tanzim ertefa widget be pixel
        placeholder_text="Benutzername",  # Matn rahnama hengam khali boodan field
    )  # Sakhtan field Username baraye virayesh
    edit_username_entry.insert(0, record[3])  # Gharar dadan username ghabli az record
    edit_username_entry.pack(pady=8)  # Namayesh field username dar popup
    edit_password_entry = ctk.CTkEntry(edit_window, width=330, height=36, show="*")  # Sakhtan field Password makhfi baraye virayesh
    plain_password = decrypt_password(current_user["fernet_key"], record[4])  # Namayesh ramz ghabli baraye virayesh
    edit_password_entry.insert(0, plain_password)  # Por kardan field az password ramzgoshaei shode
    edit_password_entry.pack(pady=8)  # Namayesh field password dar popup

    def toggle_edit_password():  # Tabe toggle password dar popup virayesh
        edit_password_entry.configure(show="" if edit_password_entry.cget("show") == "*" else "*")  # Taghir halat password be matn ya setare

    ctk.CTkButton(edit_window, text="Anzeigen / Verbergen", width=210, height=34,  # Sakhtan dokme namayesh ya makhfi kardan password
                  command=toggle_edit_password, fg_color="#235C47", hover_color="#1A4737").pack(pady=7)  # Chideman dokme toggle dar popup

    def save_edited_password():  # Tabe zakhire etelaat virayesh shode
        website = edit_website_entry.get().strip()  # Khandan website jadid
        username = edit_username_entry.get().strip()  # Khandan username jadid
        password = edit_password_entry.get()  # Khandan password jadid ya bedoon taghir
        if not website or not username or not password:  # Barrasi khali naboodan field ha
            messagebox.showwarning("Fehler", "Bitte alle Felder ausfüllen!", parent=edit_window)  # Namayesh warning ghabl az update
            return  # Tavaghof update dar soorat field khali
        update_password(  # Ersal meghdar haye jadid be database
            record[0], current_user["id"], website, username, password, current_user["fernet_key"]  # Ersal record id va user id baraye update amn
        )  # UPDATE parameterisiert va password ramznegari mishavad
        edit_window.destroy()  # Bastan popup bad az update
        show_dashboard()  # Refresh Dashboard pas az virayesh

    ctk.CTkButton(edit_window, text="Änderungen speichern", width=240, height=38,  # Sakhtan dokme zakhire taghirat
                  command=save_edited_password, fg_color=GREEN, hover_color=GREEN_HOVER).pack(pady=12)  # Vasl dokme be save_edited_password


def draw_auth_background(canvas, image_id, width, height, card_top):  # Tabe moshtarak sakhtan paszamine Login va Register
    background = ImageOps.fit(welcome_source, (width, height), method=Image.Resampling.LANCZOS)  # Por kardan kole background bedoon navar
    background = background.convert("RGBA")  # Tabdil image be RGBA baraye layer haye shafaf
    panel = Image.new("RGBA", (width, height), (0, 0, 0, 0))  # Sakhtan layer shafaf hamandaze background
    draw = ImageDraw.Draw(panel)  # Sakhtan ghabeliat naghashi rooye layer
    draw.rounded_rectangle(  # Keshidan card shishei rooye background
        (int(width * 0.615), int(height * card_top), int(width * 0.985), int(height * 0.945)),  # Mahdoude nesbi card dar samt rast tasvir
        radius=22, fill=(4, 19, 15, 205), outline=(69, 179, 129, 135), width=2,  # Tanzim radius va rang va border card
    )  # Sakhtan card nime shafaf rooye tasvir asli
    photo = ImageTk.PhotoImage(Image.alpha_composite(background, panel))  # Tarkib image va panel ba alpha composite
    canvas.itemconfigure(image_id, image=photo)  # Namayesh photo dar Canvas ba image ID
    canvas.image = photo  # Hefz reference aks ta az hafeze hazf nashavad


def update_login_background(event):  # Tabe update paszamine Login ba taghir andaze
    if event.width < 100 or event.height < 100:  # Barrasi andaze moaghat ya bisyar koochak
        return  # Khorooj dar soorat andaze gheire motabar
    width, height = event.width, event.height  # Daryaft arz va ertefa paszamine Login
    draw_auth_background(login_canvas, login_background_id, width, height, 0.335)  # Sakhtan tasvir va card Login dar andaze jadid
    login_canvas.coords(login_title_id, int(width * 0.80), int(height * 0.422))  # Moghiyat onvan Login dar samt rast
    login_canvas.coords(login_subtitle_id, int(width * 0.80), int(height * 0.478))  # Moghiyat zir onvan Login dar samt rast
    login_canvas.coords(login_error_id, int(width * 0.80), int(height * 0.717))  # Moghiyat matn khata rooye tasvir


def update_register_background(event):  # Tabe update paszamine Register
    if event.width < 100 or event.height < 100:  # Barrasi andaze moaghat ya bisyar koochak
        return  # Khorooj dar soorat andaze gheire motabar
    width, height = event.width, event.height  # Daryaft arz va ertefa Register
    draw_auth_background(register_canvas, register_background_id, width, height, 0.235)  # Sakhtan tasvir va card sabtenam
    register_canvas.coords(register_title_id, int(width * 0.80), int(height * 0.310))  # Moghiyat onvan Register
    register_canvas.coords(register_subtitle_id, int(width * 0.80), int(height * 0.370))  # Moghiyat zir onvan Register
    register_canvas.coords(register_error_id, int(width * 0.80), int(height * 0.701))  # Moghiyat payam khata rooye Canvas


init_db()  # Eteminan az vojood jadval haye database dar ebteda
ctk.set_appearance_mode("dark")  # Tanzim mode tire baraye tamame safahat
ctk.set_default_color_theme("green")  # Tanzim rang default dokme ha rooye green
app = ctk.CTk()  # Sakhtan panjere asli CustomTkinter
app.iconbitmap(str(Path(__file__).resolve().parent / "assets" / "arashpass.ico"))  # Namayesh icon barname dar title bar Windows
app.title("ArashPass - Passwortmanager")  # Tanzim title panjere asli
app.geometry("1000x700")  # Tanzim arz 1000 va ertefa 700
app.resizable(False, False)  # Sabit boodan arz va ertefa baraye har se safhe

login_frame = ctk.CTkFrame(app, corner_radius=0, fg_color=BG)  # Sakhtan frame asli Login
login_frame.pack(fill="both", expand=True)  # Namayesh Login hengam shoroo barname
register_frame = ctk.CTkFrame(app, corner_radius=0, fg_color=BG)  # Sakhtan frame Register bedoon namayesh avalie
dashboard_frame = ctk.CTkFrame(app, corner_radius=0, fg_color=CONTENT_BG)  # Sakhtan frame Dashboard bedoon namayesh avalie

login_canvas = Canvas(login_frame, bg=BG, highlightthickness=0, bd=0)  # Namayesh aks va matn rooye Canvas Login
login_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)  # Por kardan tamame safhe Login ba Canvas
login_background_id = login_canvas.create_image(0, 0, anchor="nw")  # Sakhtan image item baraye background Login
login_title_id = login_canvas.create_text(0, 0, text="Willkommen zurück", fill=TEXT, font=("Calibri", 29, "bold"))  # Sakhtan title mostaghim rooye Canvas
login_subtitle_id = login_canvas.create_text(0, 0, text="Melde dich bei deinem Konto an.", fill=MUTED, font=("Calibri", 13))  # Sakhtan zir onvan mostaghim rooye Canvas
login_error_id = login_canvas.create_text(0, 0, text="", fill="#FF9595", font=("Calibri", 13))  # Sakhtan text item baraye payam khata Login
login_frame.bind("<Configure>", update_login_background, add="+")  # Vasl event taghir andaze be background Login

username_entry = ctk.CTkEntry(  # Sakhtan field Username dar Login
    login_frame,  # Parent frame ya meghdar positional baraye widget
    width=295,  # Tanzim arz widget be pixel
    height=42,  # Tanzim ertefa widget be pixel
    placeholder_text="Benutzername",  # Matn rahnama hengam khali boodan field
    corner_radius=9,  # Mizan gerd boodan gooshe haye widget
)  # Sakhtan field Username dar Login
username_entry.place(relx=0.80, rely=0.570, anchor="center")  # Moghiyat field Username rooye card Login
password_entry = ctk.CTkEntry(  # Sakhtan field Master-Passwort ba setare
    login_frame,  # Parent frame ya meghdar positional baraye widget
    width=295,  # Tanzim arz widget be pixel
    height=42,  # Tanzim ertefa widget be pixel
    placeholder_text="Master-Passwort",  # Matn rahnama hengam khali boodan field
    show="*",  # Makhfi kardan character haye password
    corner_radius=9,  # Mizan gerd boodan gooshe haye widget
)  # Sakhtan field Master-Passwort ba setare
password_entry.place(relx=0.80, rely=0.657, anchor="center")  # Moghiyat field Master-Passwort rooye card
login_button = ctk.CTkButton(login_frame, width=295, height=43, text="Anmelden", command=login,  # Sakhtan dokme Anmelden ba tabe login
                             corner_radius=9, fg_color=GREEN, hover_color=GREEN_HOVER)  # Tanzim zaher dokme Anmelden
login_button.place(relx=0.80, rely=0.793, anchor="center")  # Moghiyat dokme Anmelden rooye card
register_button = ctk.CTkButton(login_frame, width=295, height=43, text="Registrieren", command=show_register,  # Sakhtan dokme Registrieren ba tabe show_register
                                corner_radius=9, fg_color="#102C22", hover_color="#194932",  # Tanzim zaher dokme sabtenam
                                border_color="#55DDA1", border_width=1, text_color=TEXT)  # Tanzim border va rang text dokme sabtenam
register_button.place(relx=0.80, rely=0.878, anchor="center")  # Moghiyat dokme Registrieren rooye card

register_canvas = Canvas(register_frame, bg=BG, highlightthickness=0, bd=0)  # Namayesh aks moshtarak va card sabtenam
register_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)  # Por kardan tamame safhe Register ba Canvas
register_background_id = register_canvas.create_image(0, 0, anchor="nw")  # Sakhtan image item background Register
register_title_id = register_canvas.create_text(0, 0, text="Neues Konto erstellen", fill=TEXT, font=("Calibri", 25, "bold"))  # Namayesh title register rooye Canvas
register_subtitle_id = register_canvas.create_text(0, 0, text="Sichere deine Zugangsdaten.", fill=MUTED, font=("Calibri", 13))  # Namayesh zir onvan Register rooye Canvas
register_error_id = register_canvas.create_text(0, 0, text="", fill="#FF9595", font=("Calibri", 12))  # Sakhtan text item khata baraye Register
register_frame.bind("<Configure>", update_register_background, add="+")  # Vasl update background be event taghir frame

register_username_entry = ctk.CTkEntry(  # Sakhtan field username dar Register
    register_frame,  # Parent frame ya meghdar positional baraye widget
    width=295,  # Tanzim arz widget be pixel
    height=40,  # Tanzim ertefa widget be pixel
    placeholder_text="Benutzername",  # Matn rahnama hengam khali boodan field
    corner_radius=9,  # Mizan gerd boodan gooshe haye widget
)  # Sakhtan field username dar Register
register_username_entry.place(relx=0.80, rely=0.454, anchor="center")  # Moghiyat username dar card sabtenam
register_password_entry = ctk.CTkEntry(  # Sakhtan field Master-Passwort dar Register
    register_frame,  # Parent frame ya meghdar positional baraye widget
    width=295,  # Tanzim arz widget be pixel
    height=40,  # Tanzim ertefa widget be pixel
    placeholder_text="Master-Passwort",  # Matn rahnama hengam khali boodan field
    show="*",  # Makhfi kardan character haye password
    corner_radius=9,  # Mizan gerd boodan gooshe haye widget
)  # Sakhtan field Master-Passwort dar Register
register_password_entry.place(relx=0.80, rely=0.540, anchor="center")  # Moghiyat master password dar card
register_password_bes_entry = ctk.CTkEntry(  # Sakhtan field tekrar Master-Passwort
    register_frame,  # Parent frame ya meghdar positional baraye widget
    width=295,  # Tanzim arz widget be pixel
    height=40,  # Tanzim ertefa widget be pixel
    placeholder_text="Master-Passwort bestätigen",  # Matn rahnama hengam khali boodan field
    show="*",  # Makhfi kardan character haye password
    corner_radius=9,  # Mizan gerd boodan gooshe haye widget
)  # Sakhtan field tekrar Master-Passwort
register_password_bes_entry.place(relx=0.80, rely=0.626, anchor="center")  # Moghiyat field tekrar password
create_account_button = ctk.CTkButton(register_frame, width=295, height=43, text="Konto erstellen", command=register,  # Sakhtan dokme Konto erstellen
                                      corner_radius=9, fg_color=GREEN, hover_color=GREEN_HOVER)  # Tanzim rang va callback sabtenam
create_account_button.place(relx=0.80, rely=0.788, anchor="center")  # Moghiyat dokme sabtenam
back_button = ctk.CTkButton(register_frame, width=295, height=43, text="Zurück zur Anmeldung", command=show_login,  # Sakhtan dokme bargasht be Login
                            corner_radius=9, fg_color="#102C22", hover_color="#194932",  # Tanzim rang va border dokme bargasht
                            border_color="#55DDA1", border_width=1, text_color=TEXT)  # Tanzim rooykard dokme bargasht
back_button.place(relx=0.80, rely=0.870, anchor="center")  # Moghiyat dokme bargasht be Login

sidebar_frame = ctk.CTkFrame(dashboard_frame, width=208, corner_radius=0, fg_color=SIDEBAR)  # Menu sabet dar samt chap Dashboard
sidebar_frame.pack(side="left", fill="y")  # Chideman Sidebar dar samt chap
sidebar_frame.pack_propagate(False)  # Jelogiri az taghir arz sidebar ba widget ha

ctk.CTkLabel(  # Namayesh icon brande ArashPass
    sidebar_frame,  # Parent frame ya meghdar positional baraye widget
    text="◆",  # Matn namayesh dade shode dar widget
    text_color="#77EFB4",  # Rang matn baraye khanaei dar theme tire
    font=("Calibri", 31, "bold"),  # Tanzim noe va andaze font
).pack(pady=(30, 0))  # Namayesh icon brande ArashPass
sidebar_title = ctk.CTkLabel(  # Sakhtan label name ArashPass dar Sidebar
    sidebar_frame,  # Parent frame ya meghdar positional baraye widget
    text="ArashPass",  # Matn namayesh dade shode dar widget
    text_color=TEXT,  # Rang matn baraye khanaei dar theme tire
    font=("Calibri", 25, "bold"),  # Tanzim noe va andaze font
)  # Sakhtan label name ArashPass dar Sidebar
sidebar_title.pack(pady=(0, 1))  # Namayesh label brand dar Sidebar
ctk.CTkLabel(  # Namayesh sharhe PASSWORTMANAGER
    sidebar_frame,  # Parent frame ya meghdar positional baraye widget
    text="PASSWORTMANAGER",  # Matn namayesh dade shode dar widget
    text_color=MUTED,  # Rang matn baraye khanaei dar theme tire
    font=("Calibri", 11),  # Tanzim noe va andaze font
).pack(pady=(0, 32))  # Namayesh sharhe PASSWORTMANAGER
password_menu_button = ctk.CTkButton(sidebar_frame, text="Meine Passwörter", width=178, height=43,  # Sakhtan dokme Meine Passwoerter dar Sidebar
                                     command=show_dashboard, fg_color="#176D4F", hover_color="#1D8963")  # Vasl dokme menu be show_dashboard
password_menu_button.pack(padx=14)  # Namayesh dokme menu ba fasele monaseb
ctk.CTkLabel(  # Namayesh peygham LOCAL VERSCHLUESSELT
    sidebar_frame,  # Parent frame ya meghdar positional baraye widget
    text="LOKAL  •  VERSCHLÜSSELT",  # Matn namayesh dade shode dar widget
    text_color="#689B82",  # Rang matn baraye khanaei dar theme tire
    font=("Calibri", 10),  # Tanzim noe va andaze font
).pack(side="bottom", pady=(0, 19))  # Namayesh peygham LOCAL VERSCHLUESSELT
github_label = ctk.CTkLabel(  # Link clickable be profile GitHub developer
    sidebar_frame, text="Developed by Arash Ahmadi", text_color="#70E1AB", font=("Calibri", 11),
)  # Namayesh nam developer ba rang mosha-khas
# Ba click chap mouse safhe Github dar browser baz mishavad
# Widget ro dar paeen sidebar va ghabl az logout dokme gharar midahim
github_label.pack(side="bottom", padx=14, pady=(0, 10))  # Gharar dadan link dar paeen Sidebar
github_label.bind("<Button-1>", lambda event: webbrowser.open_new_tab("https://github.com/arashahmadii"))  # Baz kardan Github ba click

logout_button = ctk.CTkButton(sidebar_frame, text="Abmelden", width=178, height=40, command=logout,  # Sakhtan dokme Abmelden dar Sidebar
                              fg_color="#173D30", hover_color="#255E48", border_width=1, border_color=BORDER)  # Tanzim rang va border dokme Logout
logout_button.pack(side="bottom", padx=14, pady=(0, 20))  # Chideman dokme Abmelden dar paeen Sidebar

content_frame = ctk.CTkFrame(dashboard_frame, fg_color=CONTENT_BG, corner_radius=0)  # Sakhtan ghsemat asli Dashboard
content_frame.pack(side="left", fill="both", expand=True)  # Gostaresh content_frame dar fazaye baghimande

header_frame = ctk.CTkFrame(content_frame, fg_color="transparent")  # Sakhtan Header dashboard
header_frame.pack(fill="x", padx=22, pady=(17, 12))  # Chideman Header ba fasele az kenare ha
header_left = ctk.CTkFrame(header_frame, fg_color="transparent")  # Sakhtan section samt chap Header
header_left.pack(side="left")  # Namayesh section chap Header
ctk.CTkLabel(  # Namayesh title Meine Passwoerter dar Header
    header_left,  # Parent frame ya meghdar positional baraye widget
    text="Meine Passwörter",  # Matn namayesh dade shode dar widget
    text_color=TEXT,  # Rang matn baraye khanaei dar theme tire
    font=("Calibri", 28, "bold"),  # Tanzim noe va andaze font
    anchor="w",  # Tanzim jahat gharargiri matn
).pack(anchor="w")  # Namayesh title Meine Passwoerter dar Header
welcome_label = ctk.CTkLabel(  # Sakhtan label payam khosh amad karbar
    header_left,  # Parent frame ya meghdar positional baraye widget
    text="",  # Matn namayesh dade shode dar widget
    text_color=MUTED,  # Rang matn baraye khanaei dar theme tire
    font=("Calibri", 14),  # Tanzim noe va andaze font
    anchor="w",  # Tanzim jahat gharargiri matn
)  # Sakhtan label payam khosh amad karbar
welcome_label.pack(anchor="w", pady=(0, 0))  # Chideman label Welcome dar Header
password_count_label = ctk.CTkLabel(header_frame, text="0 Einträge", text_color="#8AEBB5",  # Sakhtan label tedad record ha
                                    fg_color="#163C2C", corner_radius=12, width=115, height=34,  # Tanzim rang va paszamine badge tedad
                                    font=("Calibri", 13, "bold"))  # Tanzim andaze font badge tedad
password_count_label.pack(side="right", padx=(8, 0), pady=10)  # Namayesh badge dar samt rast Header

form_card = ctk.CTkFrame(  # Sakhtan card form password
    content_frame,  # Parent frame ya meghdar positional baraye widget
    fg_color=CARD,  # Tanzim rang paszamine widget
    border_width=1,  # Zekhamat border widget
    border_color=BORDER,  # Rang border widget
    corner_radius=15,  # Mizan gerd boodan gooshe haye widget
)  # Sakhtan card form password
form_card.pack(fill="x", padx=22, pady=(0, 14))  # Chideman card ba fasele az kenar
ctk.CTkLabel(  # Namayesh onvan form zakhire record
    form_card,  # Parent frame ya meghdar positional baraye widget
    text="Neuen Eintrag speichern",  # Matn namayesh dade shode dar widget
    text_color=TEXT,  # Rang matn baraye khanaei dar theme tire
    font=("Calibri", 18, "bold"),  # Tanzim noe va andaze font
).pack(anchor="w", padx=17, pady=(12, 3))  # Namayesh onvan form zakhire record
form_top = ctk.CTkFrame(form_card, fg_color="transparent")  # Sakhtan radif aval form
form_top.pack(fill="x", padx=17, pady=(6, 9))  # Chideman radif aval dar card
website_entry = ctk.CTkEntry(  # Sakhtan field Website
    form_top,  # Parent frame ya meghdar positional baraye widget
    height=38,  # Tanzim ertefa widget be pixel
    placeholder_text="Website",  # Matn rahnama hengam khali boodan field
    corner_radius=8,  # Mizan gerd boodan gooshe haye widget
    fg_color=ROW,  # Tanzim rang paszamine widget
    border_color=BORDER,  # Rang border widget
)  # Sakhtan field Website
website_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))  # Gostaresh field Website dar radif
site_username_entry = ctk.CTkEntry(  # Sakhtan field Benutzername site
    form_top,  # Parent frame ya meghdar positional baraye widget
    height=38,  # Tanzim ertefa widget be pixel
    placeholder_text="Benutzername",  # Matn rahnama hengam khali boodan field
    corner_radius=8,  # Mizan gerd boodan gooshe haye widget
    fg_color=ROW,  # Tanzim rang paszamine widget
    border_color=BORDER,  # Rang border widget
)  # Sakhtan field Benutzername site
site_username_entry.pack(side="left", fill="x", expand=True, padx=(6, 0))  # Gostaresh field Benutzername dar radif

form_bottom = ctk.CTkFrame(form_card, fg_color="transparent")  # Sakhtan radif dovom form
form_bottom.pack(fill="x", padx=17, pady=(0, 8))  # Chideman radif dovom dar card
site_password_entry = ctk.CTkEntry(  # Sakhtan field Password ba halat makhfi
    form_bottom,  # Parent frame ya meghdar positional baraye widget
    width=216,  # Tanzim arz widget be pixel
    height=38,  # Tanzim ertefa widget be pixel
    placeholder_text="Passwort",  # Matn rahnama hengam khali boodan field
    show="*",  # Makhfi kardan character haye password
    corner_radius=8,  # Mizan gerd boodan gooshe haye widget
    fg_color=ROW,  # Tanzim rang paszamine widget
    border_color=BORDER,  # Rang border widget
)  # Sakhtan field Password ba halat makhfi
site_password_entry.pack(side="left", fill="x", expand=True, padx=(0, 7))  # Gostaresh field Password dar radif
toggle_site_password_button = ctk.CTkButton(form_bottom, text="Anzeigen", width=98, height=38, command=toggle_site_password,  # Sakhtan dokme Anzeigen password form
                                            fg_color="#235D46", hover_color="#1B4938")  # Tanzim rang dokme namayesh
toggle_site_password_button.pack(side="left", padx=(0, 7))  # Chideman dokme namayesh kenar password
generate_button = ctk.CTkButton(form_bottom, text="Generieren", width=113, height=38, command=fill_generated_password,  # Sakhtan dokme Generieren
                                fg_color="#235D46", hover_color="#1B4938")  # Tanzim rang dokme generate
generate_button.pack(side="left", padx=(0, 7))  # Chideman dokme generate kenar password
save_password_button = ctk.CTkButton(form_bottom, text="Speichern", width=111, height=38, command=save_password,  # Sakhtan dokme Speichern ba callback
                                     fg_color=GREEN, hover_color=GREEN_HOVER)  # Tanzim rang dokme zakhire
save_password_button.pack(side="left")  # Chideman dokme Speichern dar radif
ctk.CTkLabel(form_card, text="Deine Passwörter werden verschlüsselt gespeichert.", text_color=MUTED,  # Namayesh rahnamaye zakhire amn password
             font=("Calibri", 12)).pack(anchor="w", padx=18, pady=(0, 11))  # Chideman matn rahnama dar paeen card

search_toolbar = ctk.CTkFrame(content_frame, fg_color="transparent")  # Sakhtan toolbar jostojoo
search_toolbar.pack(fill="x", padx=22, pady=(0, 10))  # Chideman toolbar zir form
search_entry = ctk.CTkEntry(  # Sakhtan field jostojoo website ya username
    search_toolbar,  # Parent frame ya meghdar positional baraye widget
    height=38,  # Tanzim ertefa widget be pixel
    placeholder_text="Website oder Benutzername suchen...",  # Matn rahnama hengam khali boodan field
    corner_radius=8,  # Mizan gerd boodan gooshe haye widget
    fg_color=ROW,  # Tanzim rang paszamine widget
    border_color=BORDER,  # Rang border widget
)  # Sakhtan field jostojoo website ya username
search_entry.pack(side="left", fill="x", expand=True, padx=(0, 12))  # Gostaresh field Search dar toolbar
search_entry.bind("<KeyRelease>", lambda event: show_dashboard())  # Search bar ba har key refresh mishavad
search_result_label = ctk.CTkLabel(  # Sakhtan label tedad natayej jostojoo
    search_toolbar,  # Parent frame ya meghdar positional baraye widget
    text="0 Treffer",  # Matn namayesh dade shode dar widget
    text_color=MUTED,  # Rang matn baraye khanaei dar theme tire
    font=("Calibri", 13),  # Tanzim noe va andaze font
    width=85,  # Tanzim arz widget be pixel
)  # Sakhtan label tedad natayej jostojoo
search_result_label.pack(side="right")  # Namayesh tedad natayej samt rast toolbar

list_card = ctk.CTkFrame(  # Sakhtan card list password ha
    content_frame,  # Parent frame ya meghdar positional baraye widget
    fg_color=CARD,  # Tanzim rang paszamine widget
    border_width=1,  # Zekhamat border widget
    border_color=BORDER,  # Rang border widget
    corner_radius=15,  # Mizan gerd boodan gooshe haye widget
)  # Sakhtan card list password ha
list_card.pack(fill="both", expand=True, padx=22, pady=(0, 17))  # Gostaresh card list dar fazaye baghimande
ctk.CTkLabel(list_card, text="Gespeicherte Zugangsdaten", text_color=TEXT,  # Namayesh title list zakhire ha
             font=("Calibri", 17, "bold")).pack(anchor="w", padx=16, pady=(11, 4))  # Chideman title list dar balaye record ha
password_list_frame = ctk.CTkScrollableFrame(list_card, fg_color="transparent", corner_radius=0,  # Sakhtan scrollable frame baraye list
                                             scrollbar_button_color="#295B46", scrollbar_button_hover_color="#347B5A")  # Tanzim scrollbar va background list
password_list_frame.pack(fill="both", expand=True, padx=9, pady=(0, 9))  # Gostaresh list ba scroll dar card

app.bind("<Return>", handle_enter)  # Kelid Enter motabegh safhe faal amal mikonad
app.mainloop()  # Shoroo event loop va namayesh rabete karbari
