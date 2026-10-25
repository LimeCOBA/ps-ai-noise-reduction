import os
import django

# 1. Указываем настройки Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "myproject.settings")

# 2. Загружаем приложения и настройки
django.setup()

# 3. Теперь можно импортировать модели и работать с ORM
# from myapp.models import MyModel  # раскомментируй, когда понадобится

import gradio as gr

with gr.Blocks() as app:
    gr.Button("Начать")
    gr.Image(label="Оригинал")
    gr.Image(label="После core")
    gr.Image(label="Тест полосы")

# Запускаем Gradio (это будет отдельный процесс)
if __name__ == "__main__":
    app.launch(server_name="127.0.0.1", server_port=7860)