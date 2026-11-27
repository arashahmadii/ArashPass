import secrets  # Sakhtan meghdar tasadofi amn ba entropy system
import base64  # Tabdil kelid binary be Base64 baraye Fernet
from argon2 import PasswordHasher  # Import class PasswordHasher baraye hash Argon2
from argon2.exceptions import VerifyMismatchError  # Import exception password hash na-motabegh
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt  # Import Scrypt baraye derivation kelid amn
from cryptography.fernet import Fernet  # Import Fernet baraye ramznegari motagharen


password_hasher = PasswordHasher()  # Sakhtan instance hasher baraye password ha


def hash_master_password(password):  # Tabe hash kardan Master-Passwort
    return password_hasher.hash(password)  # Bargardan hash Argon2 baraye zakhire database


def verify_master_password(stored_hash, password):  # Tabe barrasi Master-Passwort ba hash zakhire shode
    try:  # Shoroo try baraye verification
        return password_hasher.verify(stored_hash, password)  # Barrasi sahih boodan password ba hash Argon2
    except VerifyMismatchError:  # Gereftan khataye password eshtebah
        return False  # Bargardan False dar soorat password eshtebah


def generate_encryption_salt():  # Sakhtan salt amn baraye har user
    return secrets.token_bytes(16)  # Bargardan 16 byte tasadofi az secrets


def derive_encryption_key(master_password, encryption_salt):  # Sakhtan kelid Fernet az Master-Passwort va salt
    kdf = Scrypt(  # KDF baraye sakhtan kelid ramznegari az Master-Passwort
        salt=encryption_salt,  # Salt makhsus har karbar dar database
        length=32,  # Andaze kelid khoroji 32 byte ya 256 bit
        n=2 ** 15,  # Hazine mohasebati Scrypt baraye sakht tar shodan hamle brute force
        r=8,  # Parameter masraf hafeze va andaze block Scrypt
        p=1,  # Tedad computation haye parallel dar Scrypt
    )

    password_bytes = master_password.encode("utf-8")  # Tabdil master_password (string) be byte
    key = kdf.derive(password_bytes)  # Tolide kelid ramznegari 32 Byte az Master Password va Salt ba estefade az Scrypt

    fernet_key = base64.urlsafe_b64encode(key)  # Tabdil kelid 32 Byte be format URL-safe Base64 baraye Fernet
    return fernet_key  # Bargardandan kelid amade baraye ramznegari


def encrypt_password(fernet_key, plain_password):  # Tabe ramznegari password site
    cipher = Fernet(fernet_key)  # Sakhtan object az class Fernet ba kelid ramznegari

    encrypted_password = cipher.encrypt(plain_password.encode("utf-8"))  # Tabdil ramze asli be Bytes va ramznegari an ba Fernet
    return encrypted_password  # Bargardandan ramze ramznegari shode baraye zakhire dar Database


def decrypt_password(fernet_key, encrypted_password):  # Tabe ramzgoshaei password site

    cipher = Fernet(fernet_key)  # Sakhtan object Fernet ba haman kelid ghabli

    password_bytes = cipher.decrypt(encrypted_password)  # Ramzgoshaei password va tabdil ciphertext be bytes asli

    decoded_password = password_bytes.decode("utf-8")  # Tabdil bytes be string ba estefade az UTF-8

    return decoded_password  # Bargardandan password asli ba format string


if __name__ == "__main__":  # Ejraye test faghat vaghti security.py mostaghim run shavad
    salt = generate_encryption_salt()  # Sakhtan salt azmai shi bara test
    fernet_key = derive_encryption_key("MyMaster123!", salt)  # Sakhtan kelid Fernet az master password test
    encrypted_password = encrypt_password(fernet_key, "Test1234!")  # Ramznegari yek password namoone
    decrypted_password = decrypt_password(fernet_key, encrypted_password)  # Ramzgoshaei password test

    print(f"Password : Test1234!")  # Chap password namoone (faghat baraye test)
    print(f"Encrypted : {encrypted_password}")  # Chap ciphertext namoone baraye barrasi
    print(f"decrypt_password : {decrypted_password}")  # Chap natije ramzgoshaei dar test
