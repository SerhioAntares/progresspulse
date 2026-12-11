from django.shortcuts import render

from workouts.services import is_redis_available


class RealIPMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Приоритет: X-Real-IP, потом X-Forwarded-For (первый адрес)
        x_real_ip = request.headers.get("x-real-ip")
        x_forwarded_for = request.headers.get("x-forwarded-for")

        if x_real_ip:
            request.META["REMOTE_ADDR"] = x_real_ip
        elif x_forwarded_for:
            # X-Forwarded-For может содержать список IP через запятую.
            # Первый — реальный клиент, остальные — прокси.
            ip = x_forwarded_for.split(",")[0].strip()
            request.META["REMOTE_ADDR"] = ip

        return self.get_response(request)


class RedisStatusMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Проверяем Redis для всех запросов (и GET, и POST)
        redis_available, _ = is_redis_available()
        request.redis_available = redis_available

        if not redis_available:
            # Список критичных путей (логин, регистрация, сброс пароля)
            critical_paths = ["/accounts/login/", "/register/", "/accounts/password_reset/"]
            if any(request.path.startswith(path) for path in critical_paths):
                return render(request, "redis_down.html", status=503)

        return self.get_response(request)
