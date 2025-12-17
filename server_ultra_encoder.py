import network
import uasyncio as asyncio
import ujson
from machine import Pin, time_pulse_us
from time import sleep
from utime import localtime


SSID = "WIFI_IOT_CFP601"
PASSWORD = "iot@senai601"

# Ultrassônico
TRIG_PIN = 33
ECHO_PIN = 32
DISTANCIA_LIMITE = 10  # cm
VELOCIDADE_SOM_CM_US = 0.0343

TIPOS_PECA = ["Grande", "Media", "Pequena"]

# Encoder
PIN_CLK = 25
PIN_DT = 26
POSICAO_ALVO = 10



vetor_contadores = [0, 0, 0]  # Grande, Média, Pequena
contagem_encoder = 0


def conectar_wifi(ssid, senha):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if not wlan.isconnected():
        print("Conectando ao Wi-Fi...")
        wlan.connect(ssid, senha)

        while not wlan.isconnected():
            sleep(0.5)

    ip = wlan.ifconfig()[0]
    print("Wi-Fi conectado:", ip)
    return ip




def medir_distancia(trig, echo):
    trig.off()
    sleep(0.002)

    trig.on()
    sleep(0.00001)
    trig.off()

    duracao = time_pulse_us(echo, 1, 30000)

    if duracao < 0:
        return -1

    distancia = (duracao * VELOCIDADE_SOM_CM_US) / 2
    return distancia


async def tarefa_ultrassonico():
    global vetor_contadores

    trig = Pin(TRIG_PIN, Pin.OUT)
    echo = Pin(ECHO_PIN, Pin.IN)

    estado_anterior = False

    while True:
        distancia = medir_distancia(trig, echo)

        if distancia > 0:

            # Detecta chegada de peça
            if distancia <= DISTANCIA_LIMITE and not estado_anterior:
                estado_anterior = True

                vetor_contadores[0] = vetor_contadores[0] + 1
                vetor_contadores[1] = vetor_contadores[1] + 2
                vetor_contadores[2] = vetor_contadores[2] + 3

                print("Grande:", vetor_contadores[0], "Média:", vetor_contadores[1], "Pequena:", vetor_contadores[2])
                

            # Detecta saída da peça
            elif distancia > DISTANCIA_LIMITE:
                estado_anterior = False

        await asyncio.sleep(0.2)




async def tarefa_encoder():
    global contagem_encoder

    clk = Pin(PIN_CLK, Pin.IN, Pin.PULL_UP)
    dt = Pin(PIN_DT, Pin.IN, Pin.PULL_UP)

    posicao = 0
    clk_anterior = clk.value()
    alvo_atingido = False

    while True:
        clk_atual = clk.value()

        if clk_atual != clk_anterior:

            if dt.value() != clk_atual:
                posicao = posicao + 1
            else:
                posicao = posicao - 1

            if posicao == POSICAO_ALVO and not alvo_atingido:
                contagem_encoder = contagem_encoder + 1
                alvo_atingido = True

                print("Encoder atingiu posição alvo  Contagem:", contagem_encoder)
                

            elif posicao != POSICAO_ALVO:
                alvo_atingido = False

        clk_anterior = clk_atual
        await asyncio.sleep(0.001)



async def serve_client(reader, writer):
    request = await reader.read(1024)

    if not request:
        writer.close()
        return

    request_str = request.decode()
    method = request_str.split(" ")[0]
    path = request_str.split(" ")[1]

    
    if path == "/status" and method == "OPTIONS":
        writer.write(
            "HTTP/1.1 204 No Content\r\n"
            "Access-Control-Allow-Origin: *\r\n"
            "Access-Control-Allow-Methods: GET, OPTIONS\r\n"
            "Access-Control-Allow-Headers: Content-Type\r\n"
            "\r\n"
        )
        await writer.drain()
        writer.close()
        return

    
    if path == "/status":

        tempo = localtime()
        data = f"{tempo[2]:02d}/{tempo[1]:02d}/{tempo[0]}"
        hora = f"{tempo[3]:02d}:{tempo[4]:02d}:{tempo[5]:02d}"

        ultrasonic = []

        for i in range(3):
            ultrasonic.append({
                "tipo": TIPOS_PECA[i],
                "quantidade": vetor_contadores[i],
                "data": data,
                "hora": hora
            })

        status = {
            "ultrasonic": ultrasonic,
            "encoder": {
                "contagem": contagem_encoder,
                "data": data,
                "hora": hora
            }
        }

        payload = ujson.dumps(status)

        writer.write(
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: application/json\r\n"
            "Access-Control-Allow-Origin: *\r\n"
            "\r\n"
        )
        writer.write(payload)
        await writer.drain()
        writer.close()
        return

    writer.close()



async def main():
    conectar_wifi(SSID, PASSWORD)

    asyncio.create_task(tarefa_ultrassonico())
    asyncio.create_task(tarefa_encoder())

    print("Servidor HTTP iniciado na porta 80")
    await asyncio.start_server(serve_client, "0.0.0.0", 80)

    while True:
        await asyncio.sleep(1)


asyncio.run(main())

