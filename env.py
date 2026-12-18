import os
from dotenv import load_dotenv, set_key

class env_vars():
    load_dotenv()

    if not all ({os.getenv("USUARIO_RABBITMQ"), os.getenv("PASSWD_RABBITMQ"), os.getenv("ADDR_RABBITMQ"), os.getenv("PATH_FICHA_JSON")}):
        ask_user = str(input("Informe o usuario do rabbitmq: "))
        ask_passwd = str(input("Informe a senha do usuario do rabbitmq: "))
        ask_addr = str(input("Informe o endereço do rabbitmq: "))
        ask_json_path = str(input("Informe o caminho para ficha de IPs: "))
        set_key(".env", "USUARIO_RABBITMQ", ask_user)
        set_key(".env", "PASSWD_RABBITMQ", ask_passwd)
        set_key(".env", "ADDR_RABBITMQ", ask_addr)
        set_key(".env", "PATH_FICHA_JSON", ask_json_path)
    
    user_rabbitmq   = os.getenv("USUARIO_RABBITMQ")
    passwd_rabbitmq = os.getenv("PASSWD_RABBITMQ")
    addr_rabbitmq   = os.getenv("ADDR_RABBITMQ")
    path_for_ficha  = os.getenv("PATH_FICHA_JSON")