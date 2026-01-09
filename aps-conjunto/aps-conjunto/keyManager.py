import json
import os
from cryptography.fernet import Fernet
from datetime import datetime

KEY_FILE = "key.key"
KEY_HISTORY = "keys.json"
SETTINGS_FILE = "settings.json"



def loadJson(file):
    if not os.path.exists(file):
        return {}
    with open(file, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def saveJson(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def loadKeys():
    data = loadJson(KEY_HISTORY)
    if isinstance(data, list):
        return data
    return []

def saveKeys(keys):
    saveJson(KEY_HISTORY, keys)

def getActiveKey():
    settings = loadJson(SETTINGS_FILE)

   
    if "activeKey" in settings:
        keyValue = settings["activeKey"].encode()
        with open(KEY_FILE, "wb") as f:
            f.write(keyValue)
        return keyValue


    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(key)
    saveKeys([{"key": key.decode(), "createdAt": datetime.now().strftime("%d/%m/%Y %H:%M:%S"), "manual": False}])
    saveJson(SETTINGS_FILE, {"activeKey": key.decode()})
    return key

def getAllKeys():

    keys = loadKeys()
    return [Fernet(k["key"]) for k in keys if "key" in k]


def rotateKey():
    print("\n*** REGISTRO / ROTAÇÃO DE CHAVE ***")
    print("Você pode digitar uma chave personalizada (rodando o codigo no comentário)")
    # python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
    print("ou deixar em branco para gerar uma nova automaticamente.")
    print("Exemplo: GZrGnJ8lv7xahC9NncywRvlKp_vE1FJbg0Z5k_6gJHg=\n")

    userInput = input("Digite a nova chave (ou pressione Enter): ").strip()

    if userInput:
        try:
            Fernet(userInput.encode())
            newKey = userInput.encode()
            print("Chave personalizada aceita.")
        except Exception:
            print("Chave inválida! Deve ser uma string base64 Fernet válida.")
            return None
    else:
        newKey = Fernet.generate_key()
        print("Nova chave aleatória gerada.")

    with open(KEY_FILE, "wb") as f:
        f.write(newKey)

    keys = loadKeys()
    keys.append({
        "key": newKey.decode(),
        "createdAt": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "manual": bool(userInput)
    })
    saveKeys(keys)

    saveJson(SETTINGS_FILE, {"activeKey": newKey.decode()})

    print("Chave registrada e ativada com sucesso.")
    return newKey

def showKeys():
    keys = loadKeys()
    if not keys:
        print("Nenhuma chave registrada.")
        return
    print("\n*** HISTÓRICO DE CHAVES ***")
    for i, k in enumerate(keys, 1):
        tipo = "Manual" if k.get("manual") else "Automática"
        print(f"{i}. Criada em: {k['createdAt']} | Tipo: {tipo}")