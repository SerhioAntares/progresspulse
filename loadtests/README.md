## Запуск нагрузочного теста

pip install locust
locust -f locustfile.py --host=https://your-domain --headless -u 100 -r 5 -t 5m
