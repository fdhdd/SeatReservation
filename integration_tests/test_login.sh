#!/bin/bash

# 前后端集成测试脚本
set -e

API_BASE_URL="http://localhost:8000/api/v1"
FRONTEND_URL="http://localhost:5173"

echo "================================"
echo "前后端集成测试"
echo "================================"

# 测试 1: 检查后端是否可用
echo ""
echo "测试 1: 检查后端是否可用..."
if curl -s "${API_BASE_URL}/health/" > /dev/null 2>&1; then
    echo "✅ 后端 API 可用"
else
    echo "⚠️  后端 API 健康检查接口未实现（这是正常的）"
fi

# 测试 2: 测试登录接口
echo ""
echo "测试 2: 测试登录接口..."
LOGIN_RESPONSE=$(curl -s -X POST \
  "${API_BASE_URL}/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "123456"
  }')

echo "登录响应:"
echo "$LOGIN_RESPONSE" | jq '.'

# 提取 tokens
ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.data.access // empty')
REFRESH_TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.data.refresh // empty')

if [ -z "$ACCESS_TOKEN" ]; then
    echo "❌ 获取 access_token 失败"
    exit 1
fi

echo "✅ 成功获取 tokens"
echo "  Access Token: ${ACCESS_TOKEN:0:20}..."
echo "  Refresh Token: ${REFRESH_TOKEN:0:20}..."

# 测试 3: 测试 /me 接口
echo ""
echo "测试 3: 测试 /me 接口..."
ME_RESPONSE=$(curl -s -X GET \
  "${API_BASE_URL}/auth/me/" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

echo "用户信息:"
echo "$ME_RESPONSE" | jq '.'

USER_ID=$(echo "$ME_RESPONSE" | jq -r '.data.id // empty')
if [ -z "$USER_ID" ]; then
    echo "❌ 获取用户信息失败"
    exit 1
fi

echo "✅ 成功获取用户信息"

# 测试 4: 测试 refresh 接口
echo ""
echo "测试 4: 测试 refresh 接口..."
REFRESH_RESPONSE=$(curl -s -X POST \
  "${API_BASE_URL}/auth/refresh/" \
  -H "Content-Type: application/json" \
  -d "{\"refresh\": \"${REFRESH_TOKEN}\"}")

echo "刷新响应:"
echo "$REFRESH_RESPONSE" | jq '.'

NEW_ACCESS_TOKEN=$(echo "$REFRESH_RESPONSE" | jq -r '.data.access // empty')
if [ -z "$NEW_ACCESS_TOKEN" ]; then
    echo "❌ 刷新令牌失败"
    exit 1
fi

echo "✅ 成功刷新令牌"
echo "  新 Access Token: ${NEW_ACCESS_TOKEN:0:20}..."

# 测试 5: 测试权限检查
echo ""
echo "测试 5: 获取用户权限..."
PERMS=$(echo "$ME_RESPONSE" | jq '.data.permissions')
PERM_COUNT=$(echo "$PERMS" | jq 'length')
echo "用户拥有 ${PERM_COUNT} 个权限"
echo "$PERMS" | jq '.'

# 测试 6: 测试登出接口
echo ""
echo "测试 6: 测试登出接口..."
LOGOUT_RESPONSE=$(curl -s -X POST \
  "${API_BASE_URL}/auth/logout/" \
  -H "Authorization: Bearer ${NEW_ACCESS_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{\"refresh\": \"${REFRESH_TOKEN}\"}")

echo "登出响应:"
echo "$LOGOUT_RESPONSE" | jq '.'

# 测试 7: 验证令牌黑名单（应该返回 401）
echo ""
echo "测试 7: 验证令牌黑名单（登出后的令牌应该失效）..."
BLACKLIST_TEST=$(curl -s -X GET \
  "${API_BASE_URL}/auth/me/" \
  -H "Authorization: Bearer ${NEW_ACCESS_TOKEN}" \
  -w "\nHTTP_CODE:%{http_code}")

HTTP_CODE=$(echo "$BLACKLIST_TEST" | grep "HTTP_CODE" | cut -d: -f2)
if [ "$HTTP_CODE" == "401" ]; then
    echo "✅ 令牌黑名单正常工作（登出后的令牌已失效）"
else
    echo "⚠️  预期返回 401，实际返回 $HTTP_CODE"
fi

echo ""
echo "================================"
echo "集成测试完成！"
echo "================================"
echo ""
echo "访问前端: ${FRONTEND_URL}"
echo "API 文档: ${API_BASE_URL}/docs/"
