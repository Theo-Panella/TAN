import aio_pika
import asyncio

from env import env_vars
from analyses import analyze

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