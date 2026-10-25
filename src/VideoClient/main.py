import socket
import struct
import time
from PIL import Image

HOST = "127.0.0.1"
PORT = 9000
WIDTH = 352
HEIGHT = 288
FPS = 15
SLEEP = 1.0 / FPS

COLORS = [
    (255, 255, 255), (255, 255, 0),
    (0, 255, 255), (0, 255, 0),
    (255, 0, 255), (255, 0, 0),
    (0, 0, 255), (0, 0, 0),
]

def send_frame(conn, image: Image.Image):
    data = image.tobytes()
    length = len(data)
    conn.sendall(struct.pack('!II', length, 1))
    conn.sendall(data)

def capture_frame():
    img = Image.new('RGB', (WIDTH, HEIGHT), color=(0, 0, 0))
    return img

def generate_frame():
    img = Image.new('RGB', (WIDTH, HEIGHT), color=(0, 0, 0))
    return img

def generate_test():
    img = Image.new('RGB', (WIDTH, HEIGHT), color=(0, 0, 0))
    for i in range(0, WIDTH, 8):
        color = COLORS[i % len(COLORS)]
        for y in range(HEIGHT):
            img.putpixel((i, y), color)
    return img

def main():
    with socket.create_connection((HOST, PORT), timeout=5) as conn:
        while True:
            frame = generate_test()
            send_frame(conn, frame)
            time.sleep(SLEEP)

if __name__ == "__main__":
    main()