from django.http import StreamingHttpResponse
import struct
import time

def stream_view(request):
    def stream():
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect(("127.0.0.1", 9000))
            while True:
                length, _ = struct.unpack('!II', s.recv(8))
                data = s.recv(length)
                yield data
                time.sleep(1.0 / 15)
    return StreamingHttpResponse(stream(), content_type='image/jpeg')