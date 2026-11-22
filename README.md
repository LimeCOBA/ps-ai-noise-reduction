# PS AI Noise Reduction

VideoClient передаёт кадры по TCP. Django собирает изображение, вызывает `core.process_frame` и публикует результат. Панель Gradio воспроизводит обработанный поток WebM/VP8 с адреса `/api/live.webm` верхнего уровня сайта.

## Запуск

Из корня репозитория установите зависимости:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Запустите Django ASGI, API и TCP-приёмник одной командой:

```powershell
cd src\PSAINoiseReduction
..\..\.venv\Scripts\python.exe manage.py runserver
```

В другом терминале запустите VideoClient:

```powershell
cd src\VideoClient
..\..\.venv\Scripts\python.exe main.py
```

Откройте панель по адресу `http://127.0.0.1:8000/panel/`. API состояния доступно по `/api/status/`, последний кадр в формате BMP — `/api/frame/`.

Запуск тестов backend:

```powershell
..\..\.venv\Scripts\python.exe manage.py test api_app
```

## Настройки и передача кадров

Настройки VideoClient находятся в `src/VideoClient/config.py`: целевой хост/порт, размер, частота, источник кадров и формат. По умолчанию это тестовая картинка 352×288 при 15 кадрах/с с семью вертикальными цветными полосами.

Каждый кадр передаётся как длина JSON-заголовка (4 байта, big-endian), метаданные UTF-8 и пиксели RGB24. Размеры и длина пиксельного блока указываются/проверяются по метаданным. Для несжатого RGB24 поток занимает около 4,56 МБ/с при настройках по умолчанию; формат не вносит потерь в сигнал.

Выберите источник через `FRAME_SOURCE` в `src/VideoClient/config.py`.

| Значение | Что передаётся |
|---|---|
| `color_bars` | Семь вертикальных полос. Источник по умолчанию. |
| `image` | Изображение из `IMAGE_PATH` в `main.py`. По умолчанию это `image.jpg` рядом со скриптом. |
| `black` | Чёрный кадр. |
| `capture` | Заглушка захвата с камеры, пока возвращает чёрный кадр. |

В режиме `image` передатчик один раз открывает файл, растягивает его до `WIDTH × HEIGHT` и переводит в RGB. Затем отправляет тот же растр с заданной частотой. Каждый кадр получает собственные номер и время захвата. После замены файла перезапустите VideoClient.

Заголовок содержит `version`, `type`, `function`, `source`, `width`, `height`, `pixel_format`, `fps`, `sequence`, `captured_at` и `payload_bytes`. В RGB24 пиксели идут по строкам сверху вниз, по три байта R, G, B без заголовка файла и выравнивания строк. API собирает из них Pillow Image. Сейчас ядро возвращает изображение без изменений. Для снимка API кодирует результат в BMP, а для воспроизведения в браузере — в WebM/VP8.
