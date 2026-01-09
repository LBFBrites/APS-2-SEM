from cryptography.fernet import Fernet
from datetime import datetime
import os
import keyManager

DATA_DIR = "data_dir"

def encryptMessage(sender, recipients, message, fernet):
    timestamp = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    content = f"De: {sender}\nPara: {', '.join(recipients)}\nData/Hora: {timestamp}\nMensagem: {message}"
    encrypted = fernet.encrypt(content.encode("utf-8"))
    return encrypted

def saveEncryptedFiles(recipients, encryptedData):
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

    for r in recipients:
        filename = f"{r}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.enc"
        with open(os.path.join(DATA_DIR, filename), "wb") as f:
            f.write(encryptedData)
    print(f" Mensagem enviada para: {', '.join(recipients)}")

def listEncryptedFiles():
    if not os.path.exists(DATA_DIR):
        print("Nenhuma mensagem salva.")
        return []
    files = [f for f in os.listdir(DATA_DIR) if f.endswith(".enc")]
    if not files:
        print("Nenhum arquivo encontrado.")
        return []
    print("\n Mensagens criptografadas ")
    for i, file in enumerate(files, 1):
        print(f"{i}. {file}")
    return files

def decryptMessageFile(files, loggedUser):

    fernetKeys = keyManager.getAllKeys()

    try:
        choice = int(input("\nEscolha o ID da mensagem para descriptografar: "))
        if choice < 1 or choice > len(files):
            print("ID inválido.")
            return
    except ValueError:
        print("Entrada inválida.")
        return

    filename = files[choice - 1]
    filepath = os.path.join(DATA_DIR, filename)

    recipientName = filename.split("_")[0]
    if recipientName.lower() != loggedUser["user"].lower():
        print("Você não é destinatário desta mensagem.")
        return

    with open(filepath, "rb") as f:
        encrypted = f.read()

    for fernet in fernetKeys:
        try:
            decrypted = fernet.decrypt(encrypted).decode("utf-8")
            print("\n Mensagem Descriptografada ")
            print(decrypted)
            return
        except Exception:
            continue
    print("Nenhuma chave válida conseguiu descriptografar esta mensagem.")