from django.db import models
from django.contrib.auth.models import User


class LogoutToken(models.Model):
    """已登出令牌记录表"""
    jti = models.CharField(max_length=255, unique=True, db_index=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    logout_time = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'accounts_logout_token'
        verbose_name = '已登出令牌'
        verbose_name_plural = '已登出令牌'
        indexes = [
            models.Index(fields=['jti']),
        ]
    
    def __str__(self):
        return f'{self.jti[:20]}... - {self.logout_time}'
