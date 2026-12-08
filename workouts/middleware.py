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
