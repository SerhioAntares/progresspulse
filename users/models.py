from django.db import models

class Profile(models.Model):
    user = models.OneToOneField('auth.User', on_delete=models.CASCADE, verbose_name="Пользователь")

    def __str__(self):
        return self.user.username
