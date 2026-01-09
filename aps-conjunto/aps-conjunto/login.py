import json
import hashlib
import os
from cryptography.fernet import Fernet
import keyManager

USERS_FILE = "users.json"


def loadUsers():
    if not os.path.exists(USERS_FILE):
        return []

    with open(USERS_FILE, "rb") as f:
        encryptedData = f.read()

    try:
        for fernet in keyManager.getAllKeys():
            try:
                decrypted = fernet.decrypt(encryptedData)
                return json.loads(decrypted.decode("utf-8"))
            except Exception:
                continue
    except Exception as e:
        print("Erro ao descriptografar usuários:", e)
        return []

    return []


def saveUsers(users):
    key = keyManager.getActiveKey()
    fernet = Fernet(key)

    encryptedData = fernet.encrypt(json.dumps(users, ensure_ascii=False, indent=2).encode("utf-8"))

    with open(USERS_FILE, "wb") as f:
        f.write(encryptedData)



def registerUser(adminUser=None):

    users = loadUsers()

    if not users:
        print("Nenhum usuário encontrado. O primeiro será ADMIN.")
        role = "admin"

    else:
        if not adminUser or adminUser.get("role") != "admin":
            print("Apenas administradores podem cadastrar novos usuários.")
            return None

        print("\n*** CADASTRO DE NOVO USUÁRIO ***")
        print("1 - Cadastrar ADMIN")
        print("2 - Cadastrar USER")
        choice = input("Escolha o tipo de conta: ").strip()
        if choice == "1":
            role = "admin"
        elif choice == "2":
            role = "user"
        else:
            print("Opção inválida.")
            return None

    username = input("Usuário: ").strip()
    if any(u["user"] == username for u in users):
        print("Usuário já cadastrado.")
        return None

    password = input("Senha: ").strip()
    email = input("Email: ").strip()
    nome = input("Nome completo: ").strip()

    hashed = hashlib.sha256(password.encode()).hexdigest()

    record = {
        "user": username,
        "password": hashed,
        "email": email,
        "name": nome,
        "role": role
    }

    users.append(record)
    saveUsers(users)
    print(f"Usuário '{username}' cadastrado como {role.upper()}.")
    return record




def loginUser():
    users = loadUsers()
    if not users:
        print("Nenhum usuário cadastrado. Cadastre o admin primeiro.")
        return None

    username = input("Usuário: ").strip()
    password = input("Senha: ").strip()
    hashed = hashlib.sha256(password.encode()).hexdigest()

    for u in users:
        if u["user"] == username and u["password"] == hashed:
            print(f"Login realizado com sucesso ({u['role']}).")
            return u

    print("Usuário ou senha incorretos.")
    return None