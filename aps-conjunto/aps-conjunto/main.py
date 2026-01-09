import login
import messages
import keyManager
from cryptography.fernet import Fernet
from colorama import Fore, Style, init
from pyfiglet import Figlet
import os

init(autoreset=True)

def banner():
    fig = Figlet(font="slant")
    print(Fore.CYAN + fig.renderText("APS Cripto") + Style.RESET_ALL)

def menuAdmin(user, fernet):
    while True:
        banner()
        print(Fore.YELLOW + f"*** MENU ADMIN ({user['user']}) ***" + Style.RESET_ALL)
        print("1 - Enviar mensagem")
        print("2 - Listar mensagens")
        print("3 - Descriptografar mensagem")
        print("4 - Cadastrar novo usuário")
        print("5 - Gerar nova chave / Registrar manual")
        print("6 - Ver histórico de chaves")
        print("0 - Sair")

        opt = input("Escolha: ").strip()

        if opt == "1":
            recipients = input("Destinatários (separe por vírgula): ").split(",")
            recipients = [r.strip() for r in recipients if r.strip()]
            msg = input("Mensagem (máx 128 chars): ")[:128]
            encrypted = messages.encryptMessage(user["user"], recipients, msg, fernet)
            messages.saveEncryptedFiles(recipients, encrypted)

        elif opt == "2":
            messages.listEncryptedFiles()

        elif opt == "3":
            files = messages.listEncryptedFiles()
            if files:
                messages.decryptMessageFile(files, user)

        elif opt == "4":
            login.registerUser(adminUser=user)

        elif opt == "5":
            keyManager.rotateKey()
            fernet = Fernet(keyManager.getActiveKey())

        elif opt == "6":
            keyManager.showKeys()

        elif opt == "0":
            print("Saindo do menu admin...")
            break
        else:
            print("Opção inválida.")

def menuUser(user, fernet):
    while True:
        banner()
        print(Fore.GREEN + f"=== MENU USUÁRIO ({user['user']}) ===" + Style.RESET_ALL)
        print("1 - Enviar mensagem")
        print("2 - Listar mensagens")
        print("3 - Descriptografar mensagem")
        print("0 - Sair")

        opt = input("Escolha: ").strip()

        if opt == "1":
            recipients = input("Destinatários (separe por vírgula): ").split(",")
            recipients = [r.strip() for r in recipients if r.strip()]
            msg = input("Mensagem (máx 128 chars): ")[:128]
            encrypted = messages.encryptMessage(user["user"], recipients, msg, fernet)
            messages.saveEncryptedFiles(recipients, encrypted)

        elif opt == "2":
            messages.listEncryptedFiles()

        elif opt == "3":
            files = messages.listEncryptedFiles()
            if files:
                messages.decryptMessageFile(files, user)

        elif opt == "0":
            print("Saindo...")
            break

        else:
            print("Opção inválida.")

def main():
    while True:
        os.system("cls" if os.name == "nt" else "clear")
        banner()
        print(Fore.CYAN + "*** SISTEMA DE CRIPTOGRAFIA APS ***" + Style.RESET_ALL)
        print("1 - Fazer login")
        print("2 - Cadastrar (somente admin)")
        print("0 - Sair")

        choice = input("Escolha: ").strip()

        if choice == "1":
            user = login.loginUser()
            if not user:
                continue

            fernet = Fernet(keyManager.getActiveKey())
            if user["role"] == "admin":
                menuAdmin(user, fernet)
            else:
                menuUser(user, fernet)

        elif choice == "2":
            users = login.loadUsers()
            if not users:
                login.registerUser()
            else:
                print("\n--- LOGIN DE ADMIN REQUERIDO ---")
                adminUser = login.loginUser()
                if adminUser and adminUser["role"] == "admin":
                    login.registerUser(adminUser)
                else:
                    print("Apenas administradores podem cadastrar usuários.")

        elif choice == "0":
            print("Saindo do sistema...")
            break

        else:
            print("Opção inválida.")

if __name__ == "__main__":
    main()