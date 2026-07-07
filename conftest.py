import pytest
from common.base_api import BaseAPI
from common.config import Config


@pytest.fixture(scope="class")
def api():

    client = BaseAPI()
    yield client
    client.close()


@pytest.fixture(scope="class")
def login_result(api):

    cfg = Config()
    login_body = {'email': cfg.login_email, 'password': cfg.login_password}
    res = api.post(cfg.login_path, json=login_body)


    if res.status_code != 200:
        pytest.fail(
            f"登录失败（HTTP {res.status_code}），无法获取 token\n"
            f"检查：1) 网络是否通  2) 配置文件里的 base_url 对不对\n"
            f"响应内容：{res.text[:500]}"
        )


    try:
        body = res.json()
    except Exception:
        pytest.fail(
            f"登录响应不是 JSON 格式，无法获取 token\n"
            f"响应内容：{res.text[:500]}"
        )

    if body.get('code') != 0:
        pytest.fail(
            f"登录失败（业务 code={body.get('code')}），无法获取 token\n"
            f"请检查：1) 账号密码是否正确  2) 账号是否被禁用\n"
            f"响应内容：{res.text[:500]}"
        )

    return res


@pytest.fixture(scope="class")
def token(login_result):

    cfg = Config()
    try:
        # 按配置的 token_field 路径提取 token（如 "data.accessToken"）
        data = login_result.json()
        for key in cfg.token_field.split('.'):
            data = data[key]
        return data
    except (KeyError, TypeError) as e:
        pytest.fail(
            f"从登录响应中提取 token 失败（{e}）\n"
            f"请在 settings.yaml 中检查 auth.token_field 配置是否正确\n"
            f"当前配置：{cfg.token_field}\n"
            f"响应内容：{login_result.text[:500]}"
        )


@pytest.fixture(scope="session")
def locale():
    return Config().locale
