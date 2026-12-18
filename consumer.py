import os
import aio_pika
import asyncio
import logging
import json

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
    
    user_rabbitmq   = os.getenv("USUARIO_RABBITMQ")
    passwd_rabbitmq = os.getenv("PASSWD_RABBITMQ")
    addr_rabbitmq   = os.getenv("ADDR_RABBITMQ")
    path_for_ficha  = os.getenv("PATH_FICHA_JSON")

class analyze():
    with open(env_vars.path_for_ficha,"r") as arquivo_da_ficha:
        data = arquivo_da_ficha.read()
        ficha = json.loads(data)
    
    def cria_ficha(objetos, item_mensagem):
        ficha = analyze.ficha
        try:
            if nome_ficha := objetos.get("ip") or objetos.get("rhost"):
                if (ficha.get(objetos.get("ip")) or ficha.get(objetos.get("rhost"))):
                        lista_de_patterns = ficha[nome_ficha]["patterns_encontrados"]
                        if lista_de_patterns.get(item_mensagem.get("nome_pattern")):
                            ficha[nome_ficha]["patterns_encontrados"][item_mensagem.get("nome_pattern")]["Ocorrencias"] += 1
                            return
                        else:
                            ficha[nome_ficha]["patterns_encontrados"][item_mensagem.get("nome_pattern")] = {"Servidor_acessado": objetos.get("host"), "Usuario_usado": objetos.get("user"), "Ocorrencias": 1}
                            return
                               
                ficha[nome_ficha] = {"patterns_encontrados": {item_mensagem.get("nome_pattern"): {"Servidor_acessado": objetos.get("host"), "Usuario_usado": objetos.get("user"), "Ocorrencias": 1}}}

        except Exception as error:
            print(error)

    def catch_each_log(batch_log):
        batch_decoded = batch_log.decode("utf8")
        batch_json_loaded = json.loads(batch_decoded)
        for item_message in batch_json_loaded:
            analyze.cria_ficha(item_message["campos"], item_message)
        with open(env_vars.path_for_ficha,"w") as arquivo_da_ficha: 
                json.dump(analyze.ficha, arquivo_da_ficha, indent=4, ensure_ascii=False)

class consumer():
    @staticmethod
    async def process_message(message: aio_pika.abc.AbstractIncomingMessage,) -> None:
        async with message.process():
            analyze.catch_each_log(message.body)
            await asyncio.sleep(1)

    @staticmethod
    async def main() -> None:
        connection = await aio_pika.connect_robust(f"amqp://{env_vars.user_rabbitmq}:{env_vars.passwd_rabbitmq}@{env_vars.addr_rabbitmq}/",)
        queue_name = "openssh"

        try:
            channel = await connection.channel()

            # Will take no more than 10 messages in advance
            await channel.set_qos(prefetch_count=100)

            # A fila já existe no broker como durable; os argumentos precisam ser iguais
            queue = await channel.declare_queue(queue_name, durable=True)

            await queue.consume(consumer.process_message)

            # Wait until terminate
            await asyncio.Future()
        finally:
            await connection.close()

if __name__ == "__main__":
    asyncio.run(consumer.main())