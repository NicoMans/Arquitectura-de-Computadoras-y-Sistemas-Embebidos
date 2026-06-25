# librerias del puerto wifi y servidor
import network
import socket

# libreria conexion entre ESP32
import espnow

# librerio manejar pines
import machine
import json

# inicializo pin de LED
led = machine.Pin(8, machine.Pin.OUT)

# constantes
SSID = "Koga"
PASSWORD = "123456789"

# --- RED ----
# Establezco la red
WiFi = network.WLAN(network.AP_IF)
WiFi.config(ssid=SSID, password=PASSWORD, authmode=network.AUTH_WPA_WPA2_PSK)
WiFi.config(max_clients=1)
WiFi.active(True)

# STA para ESPnow
sta = network.WLAN(network.STA_IF)
sta.active(True)

# Declaro el servidor
servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.bind(("", 80))
servidor.listen(5)
print("Servidor listo en http://", WiFi.ifconfig()[0])

# ESP-NOW
e = espnow.ESPNow()
e.active(True)
peer = b"\xe0\x72\xa1\x72\x27\x50"  # direccion mac del receptor
e.add_peer(peer)


# Funciones HTMl:
def generar_html():
    html = """
    <!DOCTYPE html>
    <html lang="es">
    <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>ESP32 Matrix Editor</title>

    <style>
        * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
        font-family: Arial, Helvetica, sans-serif;
        }

        body {
        background: #0f172a;
        color: white;
        min-height: 100vh;
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 20px;
        }

        .container {
        background: #111827;
        border: 1px solid #1f2937;
        border-radius: 24px;
        padding: 32px;
        width: 100%;
        max-width: 520px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.4);
        }

        h1 {
        text-align: center;
        margin-bottom: 10px;
        font-size: 2rem;
        }

        p {
        text-align: center;
        color: #94a3b8;
        margin-bottom: 28px;
        }

        .matrix {
        display: grid;
        grid-template-columns: repeat(8, 1fr);
        gap: 8px;
        margin-bottom: 28px;
        }

        .pixel {
        width: 100%;
        aspect-ratio: 1 / 1;
        border-radius: 10px;
        background: #1e293b;
        border: 1px solid #334155;
        cursor: pointer;
        transition: 0.15s;
        }

        .pixel:hover {
        transform: scale(1.05);
        }

        .pixel.active {
        background: #22c55e;
        box-shadow: 0 0 10px rgba(34,197,94,0.8);
        }

        .buttons {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 12px;
        }

        button {
        border: none;
        padding: 14px;
        border-radius: 14px;
        background: #2563eb;
        color: white;
        cursor: pointer;
        font-size: 1rem;
        transition: 0.2s;
        }

        button:hover {
        background: #1d4ed8;
        transform: translateY(-2px);
        }

        .secondary {
        background: #374151;
        }

        .secondary:hover {
        background: #4b5563;
        }

        .output {
        margin-top: 24px;
        background: #0b1220;
        border-radius: 16px;
        padding: 16px;
        border: 1px solid #1e293b;
        }

        .output h2 {
        font-size: 1rem;
        margin-bottom: 10px;
        color: #cbd5e1;
        }

        textarea {
        width: 100%;
        height: 140px;
        resize: none;
        border: none;
        outline: none;
        border-radius: 12px;
        background: #020617;
        color: #22c55e;
        padding: 12px;
        font-size: 0.9rem;
        }

        @media (max-width: 500px) {
        .container {
            padding: 22px;
        }

        .matrix {
            gap: 6px;
        }
        }
    </style>
    </head>
    <body>

    <div class="container">
        <h1>ESP32 Matrix Editor</h1>
        <p>Dibuja una figura 8x8 y envíala al ESP32</p>

        <div class="matrix" id="matrix"></div>

        <div class="buttons">
        <button onclick="enviar()">Enviar al ESP32</button>
        <button class="secondary" onclick="limpiar()">Limpiar</button>
        <button class="secondary" onclick="cuadrado()">Cuadrado</button>
        <button class="secondary" onclick="circulo()">Círculo</button>
        </div>

        <div class="output">
        <h2>Datos enviados</h2>
        <textarea id="output" readonly></textarea>
        </div>
    </div>

    <script>
        const matrix = document.getElementById("matrix");
        const output = document.getElementById("output");

        let pixels = [];

        // Crear grilla
        for (let y = 0; y < 8; y++) {
        pixels[y] = [];

        for (let x = 0; x < 8; x++) {

            const div = document.createElement("div");

            div.classList.add("pixel");

            div.dataset.x = x;
            div.dataset.y = y;

            pixels[y][x] = 0;

            div.addEventListener("click", () => {

            pixels[y][x] = pixels[y][x] ? 0 : 1;

            div.classList.toggle("active");

            actualizarOutput();
            });

            matrix.appendChild(div);
        }
        }

        function actualizarVista() {

        const divs = document.querySelectorAll(".pixel");

        divs.forEach(div => {

            const x = parseInt(div.dataset.x);
            const y = parseInt(div.dataset.y);

            if (pixels[y][x]) {
            div.classList.add("active");
            }
            else {
            div.classList.remove("active");
            }
        });

        actualizarOutput();
        }

        function actualizarOutput() {

        output.value = JSON.stringify(pixels);
        }

        function limpiar() {

        for (let y = 0; y < 8; y++) {
            for (let x = 0; x < 8; x++) {
            pixels[y][x] = 0;
            }
        }

        actualizarVista();
        }

        function cuadrado() {

        limpiar();

        for (let i = 1; i < 7; i++) {
            pixels[1][i] = 1;
            pixels[6][i] = 1;
            pixels[i][1] = 1;
            pixels[i][6] = 1;
        }

        actualizarVista();
        }

        function circulo() {

        limpiar();

        pixels[1][3] = 1;
        pixels[1][4] = 1;

        pixels[2][2] = 1;
        pixels[2][5] = 1;

        pixels[3][1] = 1;
        pixels[3][6] = 1;

        pixels[4][1] = 1;
        pixels[4][6] = 1;

        pixels[5][2] = 1;
        pixels[5][5] = 1;

        pixels[6][3] = 1;
        pixels[6][4] = 1;

        actualizarVista();
        }

        async function enviar() {

        actualizarOutput();

        try {

            const response = await fetch('/matrix', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                matrix: pixels
            })
            });

            console.log(await response.text());

        } catch (err) {
            console.error(err);
        }
        }

        actualizarOutput();
    </script>

    </body>
    </html>
    """

    return html


# transforma la informacion recibida desde la web a una matriz de bytes
def matriz_bytes(matriz):
    bytes_matriz = []

    for fila in matriz:
        valor = 0
        for bit in fila:
            valor = (valor << 1) | bit
        bytes_matriz.append(valor)

    return bytes_matriz


# estado 0 del LED
led.value(0)

while True:
    conn = None
    # Servidor
    try:
        # usuario y generacion de web
        conn, addr = servidor.accept()
        print("Cliente conectado desde:", addr)
        pedido = conn.recv(4096).decode()
        respuesta = generar_html()
        linea = pedido.split("\r\n")[0]
        print(linea)
        # Detectar rutas
        if "POST /matrix" in pedido:
            headers, body = pedido.split("\r\n\r\n", 1)
            datos = json.loads(body)
            matriz = datos["matrix"]
            print(matriz)
            matrix_send = matriz_bytes(matriz)
            print(matrix_send)
            print(bytes(matrix_send))
            e.send(peer, bytes(matrix_send))
            respuesta = "Matriz recibida"

        conn.send("HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n")
        conn.sendall(respuesta)
        conn.close()
    except OSError as err:
        print("Error de red:", err)
    finally:
        if conn:
            conn.close()
