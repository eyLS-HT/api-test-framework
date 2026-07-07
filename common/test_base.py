import os
import yaml
import pytest
from common.locale_utils import resolve_locale


class BaseTestCase:

    data_file: str = None

    @pytest.fixture(autouse=True)
    def setup(self, api, token, locale):
        self.api = api
        self.token = token
        self.locale = locale

        if self.data_file:
            data_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                'test_data', self.data_file
            )
            with open(data_path, 'r', encoding='utf-8') as f:
                self.data = resolve_locale(yaml.safe_load(f), self.locale)

    def _headers(self):

        return {'Authorization': f'Bearer {self.token}'}