import os  # Dastresi be environment variable haye Windows
import sqlite3  # Etesal va kar ba database SQLite
from pathlib import Path  # Modiriat masir file ha ba Path

from security import (  # Tabe haye amniati mored estefade dar database
    encrypt_password,  # Ramznegari password site ghabl az zakhire
    generate_encryption_salt,  # Sakhtan salt monhaser be fard baraye user
    hash_master_password,  # Hash kardan Master-Passwort ba Argon2
    verify_master_password,  # Barrasi master password ba hash zakhire shode
)


APP_DATA_DIR = Path(os.environ["LOCALAPPDATA"]) / "ArashPass"  # Masir daemi data dar AppData Local karbar
APP_DATA_DIR.mkdir(parents=True, exist_ok=True)  # Sakhtan folder dar soorat vojood nadashtan
DB_PATH = APP_DATA_DIR / "arashpass.db"  # Masir asli file SQLite; na kenar exe


def get_connection():  # Sakhtan connection jadid be SQLite
    connection = sqlite3.connect(DB_PATH)  # Baz kardan database az masir daemi
    connection.execute("PRAGMA foreign_keys = ON;")  # Faal kardan mahdoodiat Foreign Key
    return connection  # Bargasht connection be seda zanande


def init_db():  # Sakhtan table ha dar ebteda agar vojood nadarand
    connection = get_connection()  # Etesal baraye ijad table ha
    connection.execute(  # Ijad table user ba hash va salt
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            encryption_salt BLOB NOT NULL
        );
        """
    )
    connection.execute(  # Ijad table password va rabete be user
        """
        CREATE TABLE IF NOT EXISTS passwords (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            website TEXT NOT NULL,
            username TEXT NOT NULL,
            encrypted_password BLOB NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """
    )
    connection.commit()  # Sabt jadval haye ijad shode
    connection.close()  # Bastan connection database


def register_user(username, password):  # Sabt hesab jadid ba Master-Passwort
    password_hash = hash_master_password(password)  # Zakhire hash be jaye password asli
    encryption_salt = generate_encryption_salt()  # Sakhtan salt monhaser baraye har user
    connection = get_connection()  # Baz kardan connection baraye INSERT
    try:  # Modiriat khataye ehtemali saat INSERT
        connection.execute(  # INSERT amn ba placeholder be jaye string concatenation
            """
            INSERT INTO users (username, password_hash, encryption_salt)
            VALUES (?, ?, ?)
            """,
            (username, password_hash, encryption_salt),  # Ersal meghdar ha joda az SQL
        )
        connection.commit()  # Sabt karbar dar database
        return True  # Sabtenam movafagh bood
    except sqlite3.IntegrityError:  # Username tekrari ya violation database
        connection.rollback()  # Laghv taghirat namevafagh
        return False  # Sabtenam namovafagh bood
    finally:  # Ejra dar har halat, hata ba khata
        connection.close()  # Bastan connection baraye jelogiri az leak


def get_user_by_username(username):  # Peyda kardan etelaat user ba username
    connection = get_connection()  # Baz kardan connection baraye SELECT
    try:  # Eteminan az bastan connection ba finally
        cursor = connection.execute(  # Daryaft ID, username, hash va salt user
            """
            SELECT id, username, password_hash, encryption_salt
            FROM users
            WHERE username = ?
            """,
            (username,),  # User input be soorat parameterized
        )
        return cursor.fetchone()  # Bargasht yek record ya None
    finally:  # Eteminan az bastan connection
        connection.close()  # Bastan connection pas az jostojoo


def login_user(username, password):  # Barrasi dorosti etelaat vorood
    user = get_user_by_username(username)  # Daryaft record karbar
    if not user:  # Agar username vojood nadarad
        return False  # Login rad mishavad
    return verify_master_password(user[2], password)  # Verify hash Argon2 ba password vared shode


def get_passwords_for_user(user_id):  # Gereftan list password haye yek user
    connection = get_connection()  # Baz kardan connection baraye SELECT
    try:  # Modiriat connection ba finally
        cursor = connection.execute(  # Filter kardan password ha ba user_id
            """
            SELECT * FROM passwords WHERE user_id = ?
            """,
            (user_id,),  # Jologiri az SQL Injection ba placeholder
        )
        return cursor.fetchall()  # Bargasht list record haye user
    finally:  # Bastan connection dar har halat
        connection.close()  # Azad kardan connection


def add_password(user_id, website, username, plain_password, fernet_key):  # Sabt yek password jadid
    encrypted_password = encrypt_password(fernet_key, plain_password)  # Ramznegari password ghabl az INSERT
    connection = get_connection()  # Baz kardan connection baraye INSERT
    try:  # Eteminan az bastan connection
        connection.execute(  # Sabt etelaat site va password ramznegari shode
            """
            INSERT INTO passwords (user_id, website, username, encrypted_password)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, website, username, encrypted_password),  # Ersal etelaat parameterized
        )
        connection.commit()  # Sabt daemi record dar SQLite
    finally:  # Bastan connection baad az INSERT
        connection.close()  # Bastan connection


def delete_password(password_id, user_id):  # Hazf yek record faghat baraye sahebe an
    connection = get_connection()  # Baz kardan connection baraye DELETE
    try:  # Eteminan az bastan connection
        connection.execute(  # Hazf record ba ID va user_id
            """
            DELETE FROM passwords WHERE id = ? AND user_id = ?
            """,
            (password_id, user_id),  # Mahdood kardan hazf be karbar faal
        )
        connection.commit()  # Sabt amal hazf dar database
    finally:  # Bastan connection dar har halat
        connection.close()  # Azad kardan connection


def update_password(password_id, user_id, website, username, plain_password, fernet_key):  # Virayesh yek password
    encrypted_password = encrypt_password(fernet_key, plain_password)  # Ramznegari password jadid ghabl az UPDATE
    connection = get_connection()  # Baz kardan connection baraye UPDATE
    try:  # Modiriat connection ba finally
        connection.execute(  # UPDATE faghat baraye record user faal
            """
            UPDATE passwords
            SET website = ?, username = ?, encrypted_password = ?
            WHERE id = ? AND user_id = ?
            """,
            (website, username, encrypted_password, password_id, user_id),  # Meghdar haye query parameterized
        )
        connection.commit()  # Sabt taghirat record dar SQLite
    finally:  # Ejraye hatmi bastan connection
        connection.close()  # Bastan connection database


if __name__ == "__main__":  # Test faghat hengam ejraye mostaghim database.py
    print(DB_PATH)  # Namayesh masir file database baraye test
    init_db()  # Eteminan az ijad table ha dar ejraye test
