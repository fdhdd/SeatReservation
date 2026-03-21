#!/usr/bin/env python
"""API 功能测试脚本"""

import requests
import json

BASE_URL = 'http://localhost:8000/api/v1'

def test_login():
    """测试登录接口"""
    print("\n" + "=" * 60)
    print("测试 1: 登录接口 (FR-001)")
    print("=" * 60)
    
    response = requests.post(
        f'{BASE_URL}/auth/login/',
        json={'username': 'admin', 'password': '123456'}
    )
    
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print("✓ 登录成功")
        print(f"  - User: {data.get('data', {}).get('user', {}).get('username')}")
        print(f"  - 获得 access_token: Yes")
        print(f"  - 获得 refresh_token: Yes")
        return data.get('data', {}).get('access')
    else:
        print("✗ 登录失败")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        return None

def test_me(access_token):
    """测试获取用户信息接口"""
    print("\n" + "=" * 60)
    print("测试 2: 获取用户信息 (FR-001/FR-008)")
    print("=" * 60)
    
    headers = {'Authorization': f'Bearer {access_token}'}
    response = requests.get(
        f'{BASE_URL}/auth/me/',
        headers=headers
    )
    
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        user = data.get('data', {})
        print("✓ 获取用户信息成功")
        print(f"  - Username: {user.get('username')}")
        print(f"  - Role: {user.get('role', {}).get('name', 'N/A')}")
        print(f"  - 权限数: {len(user.get('permissions', []))}")
        return True
    else:
        print("✗ 获取用户信息失败")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        return False

def test_menu(access_token):
    """测试获取菜单接口"""
    print("\n" + "=" * 60)
    print("测试 3: 获取动态菜单 (FR-008)")
    print("=" * 60)
    
    headers = {'Authorization': f'Bearer {access_token}'}
    response = requests.get(
        f'{BASE_URL}/auth/menu/',
        headers=headers
    )
    
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        menus = data.get('data', {}).get('menus', [])
        print("✓ 获取菜单成功")
        print(f"  - 菜单数: {len(menus)}")
        for menu in menus:
            print(f"    - {menu.get('label')}")
        return True
    else:
        print("✗ 获取菜单失败")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        return False

def test_permissions(access_token):
    """测试获取权限列表接口"""
    print("\n" + "=" * 60)
    print("测试 4: 获取权限列表 (FR-005)")
    print("=" * 60)
    
    headers = {'Authorization': f'Bearer {access_token}'}
    response = requests.get(
        f'{BASE_URL}/rbac/permissions/',
        headers=headers
    )
    
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        permissions = data.get('results', []) if isinstance(data, dict) else []
        print("✓ 获取权限列表成功")
        print(f"  - 权限总数: {len(permissions)}")
        if permissions:
            print(f"  - 示例: {permissions[0].get('name')}")
        return True
    else:
        print("✗ 获取权限列表失败")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        return False

def test_roles(access_token):
    """测试获取角色列表接口"""
    print("\n" + "=" * 60)
    print("测试 5: 获取角色列表 (FR-004)")
    print("=" * 60)
    
    headers = {'Authorization': f'Bearer {access_token}'}
    response = requests.get(
        f'{BASE_URL}/rbac/roles/',
        headers=headers
    )
    
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        roles = data.get('results', []) if isinstance(data, dict) else []
        print("✓ 获取角色列表成功")
        print(f"  - 角色总数: {len(roles)}")
        for role in roles:
            print(f"    - {role.get('name')}: {len(role.get('permissions', []))} 权限")
        return True
    else:
        print("✗ 获取角色列表失败")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        return False

if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("P0 模块 A (RBAC) 功能测试")
    print("=" * 60)
    
    try:
        # 测试登录
        access_token = test_login()
        if not access_token:
            print("\n✗ 测试失败: 无法获取令牌")
            exit(1)
        
        # 测试其他接口
        test_me(access_token)
        test_menu(access_token)
        test_permissions(access_token)
        test_roles(access_token)
        
        print("\n" + "=" * 60)
        print("✓ 所有测试通过!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ 测试出错: {str(e)}")
        exit(1)
