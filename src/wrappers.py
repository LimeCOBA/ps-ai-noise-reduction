import orjson
from django.http import HttpResponse


MAX_SIZE = 16 * 1024 * 1024


def api(func):
    def wrapper(request):
        if len(request.body) > MAX_SIZE:
            return HttpResponse(status=413)

        data = orjson.loads(request.body)

        result = func(*data["inputs"])

        return HttpResponse(
            orjson.dumps({"outputs": result}),
            content_type="application/json",
        )

    return wrapper