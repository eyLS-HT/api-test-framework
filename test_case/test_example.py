"""
示例测试用例 — 演示如何基于本框架编写接口测试

这个文件展示了：
  1. 测试类如何继承 BaseTestCase
  2. 如何关联 test_data 目录下的 YAML 数据文件
  3. 正常场景和异常场景的断言写法
  4. 如何打 marker 标记用例级别

使用步骤：
  1. 在 test_data/ 下新建一个 YAML 文件（参考 example.yaml）
  2. 在 test_case/ 下新建 test_xxx.py，参考本文件的写法
  3. 运行：python run.py  或  pytest test_case/test_example.py
"""

import pytest
from common.assert_utils import AssertUtils
from common.test_base import BaseTestCase


class TestExample(BaseTestCase):
    """示例接口测试 — 演示正常和异常场景"""

    # 指定 test_data 目录下对应的数据文件名
    data_file = 'example.yaml'

    # 被测试的接口路径（请替换为你的实际接口）
    api_path = '/api/example/endpoint'

    # ========== 正常场景 ==========

    @pytest.mark.smoke   # 冒烟测试：每次提测必跑
    @pytest.mark.p0      # 优先级 P0：核心功能
    def test_example_success(self):
        """正常请求 — 预期返回成功"""
        # 从 data_file 中读取 'example_success' 这一组测试数据
        d = self.data['example_success']

        # 发送请求（self.api 和 self._headers() 由 BaseTestCase 自动注入）
        res = self.api.get(self.api_path, params=d['请求数据'], headers=self._headers())

        # 断言
        au = AssertUtils(res)
        au.is_success()                                    # 状态码 200 + 业务 code == 0
        au.check_field_exists('data')                      # 返回体里有 data 字段
        au.check_field_not_empty('data')                   # data 字段不能为空

    # ========== 异常场景 ==========

    @pytest.mark.p1   # 优先级 P1：重要功能
    def test_example_missing_param(self):
        """缺少必填参数 — 预期返回错误提示"""
        d = self.data['example_missing_param']

        res = self.api.get(self.api_path, params=d['请求数据'], headers=self._headers())

        au = AssertUtils(res)
        # is_fail(业务错误码, 预期错误信息) — 会根据 locale 自动匹配中/英文
        au.is_fail(d['预期结果']['业务code'], d['预期结果']['msg的值'])

    @pytest.mark.p2   # 优先级 P2：边缘场景
    def test_example_notoken(self):
        """未登录调用 — 预期返回 401"""
        d = self.data['example_notoken']

        # 不带 token 请求（不传 headers）
        res = self.api.get(self.api_path, params=d['请求数据'])

        au = AssertUtils(res)
        au.is_fail(d['预期结果']['业务code'], d['预期结果']['msg的值'])
