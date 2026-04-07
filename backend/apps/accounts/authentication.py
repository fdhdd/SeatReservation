"""
自定义 JWT 认证类，支持令牌黑名单检查
"""
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, AuthenticationFailed
from rest_framework_simplejwt.tokens import Token
from rest_framework.exceptions import AuthenticationFailed as DRFAuthenticationFailed

try:
    from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
except ImportError:
    BlacklistedToken = None
    OutstandingToken = None

from apps.accounts.models import LogoutToken


class CustomJWTAuthentication(JWTAuthentication):
    """
    自定义 JWT 认证类，支持基于 jti（JWT ID）的令牌黑名单检查
    
    使用自定义的 LogoutToken 表追踪所有已登出的令牌
    在每次认证时检查令牌是否已被登出
    """

    def authenticate(self, request):
        # 先执行父类的认证逻辑
        try:
            result = super().authenticate(request)
        except InvalidToken:
            # 令牌本身无效（格式错误、签名错误等）
            raise
        except Exception:
            # 其他认证错误
            raise

        if result is None:
            # 没有提供认证信息
            return None

        user, validated_token = result

        # 检查自定义黑名单：登出令牌表
        jti = validated_token.get('jti')
        if jti:
            # 检查该 jti 是否已被登出
            if LogoutToken.objects.filter(jti=jti).exists():
                raise AuthenticationFailed('令牌已被黑名单化，请重新登录')

        # 同时检查 SimpleJWT 的黑名单（后兼容性）
        if BlacklistedToken is not None and OutstandingToken is not None:
            try:
                outstanding_token = OutstandingToken.objects.get(jti=jti)
                # 查询黑名单表
                if BlacklistedToken.objects.filter(token_id=outstanding_token.id).exists():
                    raise AuthenticationFailed('令牌已被黑名单化，请重新登录')
            except OutstandingToken.DoesNotExist:
                # OutstandingToken 不存在 - 这是正常的，新令牌可能还未被记录
                pass

        return user, validated_token
