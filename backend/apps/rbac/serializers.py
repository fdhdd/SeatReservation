from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Permission, Role, RolePermission, UserRole


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ['id', 'code', 'name', 'description', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class RolePermissionSerializer(serializers.ModelSerializer):
    permission_code = serializers.CharField(source='permission.code', read_only=True)
    permission_name = serializers.CharField(source='permission.name', read_only=True)

    class Meta:
        model = RolePermission
        fields = ['id', 'permission', 'permission_code', 'permission_name', 'created_at']
        read_only_fields = ['created_at']


class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_ids = serializers.PrimaryKeyRelatedField(
        queryset=Permission.objects.all(),
        many=True,
        write_only=True,
        source='permissions'
    )

    class Meta:
        model = Role
        fields = ['id', 'code', 'name', 'description', 'permissions', 'permission_ids', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

    def create(self, validated_data):
        permissions = validated_data.pop('permissions', [])
        role = Role.objects.create(**validated_data)
        if permissions:
            role.permissions.set(permissions)
        return role

    def update(self, instance, validated_data):
        permissions = validated_data.pop('permissions', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if permissions is not None:
            instance.permissions.set(permissions)
        return instance


class UserRoleSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    role_code = serializers.CharField(source='role.code', read_only=True)
    role_name = serializers.CharField(source='role.name', read_only=True)
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = UserRole
        fields = [
            'id',
            'user',
            'user_username',
            'user_email',
            'role',
            'role_code',
            'role_name',
            'permissions',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def get_permissions(self, obj):
        """获取用户的所有权限"""
        perms = obj.role.permissions.all()
        return [{'code': p.code, 'name': p.name} for p in perms]


class AdminUserSerializer(serializers.ModelSerializer):
    role_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    role = serializers.SerializerMethodField(read_only=True)
    password = serializers.CharField(write_only=True, required=False, allow_blank=False)

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'is_active',
            'is_staff',
            'date_joined',
            'password',
            'role_id',
            'role',
        ]
        read_only_fields = ['id', 'date_joined', 'role']

    def validate_role_id(self, value):
        if value in (None, ''):
            return None
        if not Role.objects.filter(id=value).exists():
            raise serializers.ValidationError('角色不存在')
        return value

    def get_role(self, obj):
        user_role = UserRole.objects.select_related('role').filter(user=obj).first()
        if not user_role:
            return None
        return {
            'id': user_role.role.id,
            'code': user_role.role.code,
            'name': user_role.role.name,
        }

    def create(self, validated_data):
        role_id = validated_data.pop('role_id', None)
        password = validated_data.pop('password', None)
        user = User.objects.create(**validated_data)

        if password:
            user.set_password(password)
        else:
            user.set_password('123456')
        user.save()

        if role_id:
            role = Role.objects.get(id=role_id)
            UserRole.objects.update_or_create(user=user, defaults={'role': role})

        return user

    def update(self, instance, validated_data):
        role_id = validated_data.pop('role_id', None)
        password = validated_data.pop('password', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if password:
            instance.set_password(password)

        instance.save()

        if role_id is not None:
            if role_id:
                role = Role.objects.get(id=role_id)
                UserRole.objects.update_or_create(user=instance, defaults={'role': role})
            else:
                UserRole.objects.filter(user=instance).delete()

        return instance
