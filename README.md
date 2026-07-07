# API 自动化测试框架

基于 **pytest + requests + YAML** 的接口自动化测试框架。测试代码与测试数据分离，支持多语言断言、多环境切换、多账号管理。

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 修改配置（必做）
# 编辑 config/settings.yaml，填入你的接口地址和账号

# 3. 运行示例
python run.py

# 4. 或者用 pytest 直接跑
pytest test_case/ -v
```

## 项目结构

```
├── common/                   # 框架核心
│   ├── base_api.py           # HTTP 请求封装（get/post/put/delete）
│   ├── config.py             # 配置读取
│   ├── assert_utils.py       # 断言工具
│   ├── test_base.py          # 测试基类（自动加载 YAML 数据）
│   ├── locale_utils.py       # 中/英文自动切换
│   └── logger.py             # 日志（控制台 + 按天滚动文件）
├── config/
│   └── settings.yaml         # 环境配置、账号、认证信息
├── test_case/                # 测试用例（写在这里）
│   └── test_example.py       # ← 示例，照着写就行
├── test_data/                # 测试数据（YAML）
│   └── example.yaml          # ← 示例数据
├── conftest.py               # pytest fixtures（自动登录、获取 token）
├── run.py                    # 启动入口
├── pytest.ini                # pytest 配置
└── requirements.txt          # 依赖
```

## 配置说明

编辑 `config/settings.yaml`：

```yaml
# 当前环境（对应下面 environments 里的 key）
active_env: test

# 语言：cn=中文  intl=英文
locale: cn

# 登录账号
login:
  active: "account1"          # 当前使用哪个账号
  accounts:
    account1:
      email: "your_email@example.com"
      password: "your_password"

# 认证配置
auth:
  login_path: "/api/auth/login"         # 你的登录接口路径
  token_field: "data.accessToken"       # 响应中 token 的字段路径

# 环境列表
environments:
  test:
    base_url: "https://your-api.example.com"
    timeout: 30
```

## 写测试用例

### 第一步：在 `test_data/` 下新建 YAML 数据文件

```yaml
# test_data/user_login.yaml

login_success:
    描述: "正常登录"
    请求数据:
        username: "admin"
        password: "123456"
    预期结果:
        HTTP状态码: 200
        业务code: 0
        包含字段: "data"

login_wrong_password:
    描述: "密码错误"
    请求数据:
        username: "admin"
        password: "wrong"
    预期结果:
        HTTP状态码: 200
        业务code: 401
        包含字段: "msg"
        msg的值:
            cn: "密码错误"
            intl: "Wrong password"
```

### 第二步：在 `test_case/` 下新建测试类

```python
# test_case/test_user_login.py

import pytest
from common.assert_utils import AssertUtils
from common.test_base import BaseTestCase

class TestUserLogin(BaseTestCase):
    """用户登录接口测试"""

    # 指定对应的数据文件
    data_file = 'user_login.yaml'
    api_path = '/api/user/login'

    @pytest.mark.smoke
    def test_login_success(self):
        d = self.data['login_success']
        res = self.api.post(self.api_path, json=d['请求数据'])
        au = AssertUtils(res)
        au.is_success()
        au.check_field_exists('data')

    def test_login_wrong_password(self):
        d = self.data['login_wrong_password']
        res = self.api.post(self.api_path, json=d['请求数据'])
        au = AssertUtils(res)
        au.is_fail(d['预期结果']['业务code'], d['预期结果']['msg的值'])
```

**核心规则：**
- 继承 `BaseTestCase`
- 设置 `data_file`（对应 `test_data/` 下的文件名）
- 用 `self.data['场景名']` 读取数据
- 需要登录态用 `self._headers()` 带上 token，不需要登录态直接传参

## 断言方法

| 方法 | 说明 |
|------|------|
| `is_success()` | 状态码 200 + 业务 code=0 + 有 data 字段 |
| `is_fail(code, msg)` | 状态码 200 + code 匹配 + msg 匹配（自动根据 locale 选中/英文） |
| `status_code(code)` | 仅断言 HTTP 状态码 |
| `check_field_exists(field)` | 断言 JSON 中存在某字段 |
| `check_field_value(field, value)` | 断言字段值等于预期（支持 `data.list[0].id` 嵌套路径） |
| `check_field_not_empty(field)` | 断言字段值不为空 |
| `check_list_count(field, n)` | 断言数组字段长度 |
| `check_response_time(max_sec)` | 断言响应时间不超过 N 秒 |

## 运行

```bash
# 跑全部用例
python run.py

# 跑指定文件
pytest test_case/test_user_login.py -v

# 只跑冒烟用例
pytest test_case/ -v -m smoke

# 生成 HTML 报告（自动输出到 reports/）
python run.py --html=reports/report.html --self-contained-html

# 失败重跑
pytest test_case/ -v --reruns 2
```

## 多环境

在 `settings.yaml` 的 `environments` 下添加更多环境，切换 `active_env` 即可：

```yaml
active_env: prod          # 切到生产环境

environments:
  dev:
    base_url: "https://dev-api.example.com"
    timeout: 30
  test:
    base_url: "https://test-api.example.com"
    timeout: 30
  prod:
    base_url: "https://api.example.com"
    timeout: 30
```

## 多语言

框架会根据 `settings.yaml` 中的 `locale` 自动选择中文或英文的预期值来做断言。不需要多语言的场景，`msg的值` 直接写字符串即可，不用写 `cn/intl` 两个键。

## 依赖

- Python ≥ 3.9
- requests
- pytest
- PyYAML
- pytest-html（HTML 报告）
- pytest-rerunfailures（失败重跑）
- allure-pytest（可选，Allure 报告）
