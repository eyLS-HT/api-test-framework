import os
import yaml


class Config:

    def __init__(self, env=None):


        this_file = os.path.abspath(__file__)
        common_dir = os.path.dirname(this_file)
        project_dir = os.path.dirname(common_dir)
        yaml_path = os.path.join(project_dir, 'config', 'settings.yaml')


        with open(yaml_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)


        if env is None:
            env = data['active_env']

        env_data = data['environments'][env]

        self.base_url = env_data['base_url']
        self.timeout = env_data.get('timeout', 30)
        self.env = env
        self.locale = data.get('locale', 'cn')
        active_login = data['login']['active']
        account = data['login']['accounts'][active_login]
        self.login_email = account['email']
        self.login_password = account['password']

        # 认证配置（登录接口路径、token 提取路径）
        auth = data.get('auth', {})
        self.login_path = auth.get('login_path', '/api/auth/login')
        self.token_field = auth.get('token_field', 'data.accessToken')