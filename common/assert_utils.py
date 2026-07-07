class AssertUtils:

    def __init__(self, res):

        self.res = res
        try:
            self.data = res.json()
        except Exception:
            self.data = None



    def status_code(self, expected):


        if isinstance(expected, str):
            try:
                expected = int(expected)
            except ValueError:
                raise AssertionError(
                    f"状态码期望值无法转成数字：'{expected}'\n"
                    f"实际状态码：{self.res.status_code}\n"
                    f"响应内容：{self.res.text[:500]}"
                )


        if isinstance(expected, (list, tuple)):
            ok = self.res.status_code in expected
            hint = " 或 ".join(str(e) for e in expected)
        else:
            ok = self.res.status_code == expected
            hint = str(expected)

        assert ok, f"状态码不对：期望 {hint}，实际 {self.res.status_code}\n响应内容：{self.res.text[:500]}"



    def json_has_key(self, key):

        assert self.data is not None, "响应不是 JSON 格式"
        assert key in self.data, f"JSON 中找不到字段 '{key}'\n响应内容：{self.res.text[:500]}"

    def json_value(self, key, expected):

        assert self.data is not None, "响应不是 JSON 格式"


        if '.' not in key and '[' not in key:
            assert key in self.data, f"JSON 中找不到字段 '{key}'\n响应内容：{self.res.text[:500]}"
            actual = self.data[key]
        else:

            parts = []
            for seg in key.split('.'):
                if '[' in seg:
                    field, rest = seg.split('[', 1)
                    parts.append(field)
                    while '[' in rest:
                        idx_str, rest = rest.split(']', 1)
                        parts.append(int(idx_str))
                        if rest.startswith('['):
                            rest = rest[1:]
                else:
                    parts.append(seg)

            current = self.data
            for p in parts:
                if isinstance(p, int):
                    assert isinstance(current, list), f"路径 '{key}' 中期望数组，实际类型 {type(current).__name__}\n响应内容：{self.res.text[:500]}"
                    assert 0 <= p < len(current), f"路径 '{key}' 中索引 [{p}] 越界（数组长度 {len(current)}）\n响应内容：{self.res.text[:500]}"
                    current = current[p]
                else:
                    assert isinstance(current, dict), f"路径 '{key}' 中期望对象，实际类型 {type(current).__name__}\n响应内容：{self.res.text[:500]}"
                    assert p in current, f"路径 '{key}' 中找不到字段 '{p}'\n响应内容：{self.res.text[:500]}"
                    current = current[p]
            actual = current

        assert actual == expected, f"字段 '{key}' 的值不对：期望 {expected}，实际 {actual}\n响应内容：{self.res.text[:500]}"

    def json_count(self, key, expected_len):







        assert self.data is not None, "响应不是 JSON 格式"
        assert key in self.data, f"JSON 中找不到字段 '{key}'\n响应内容：{self.res.text[:500]}"

        arr = self.data[key]
        assert isinstance(arr, list), f"字段 '{key}' 不是数组，而是 {type(arr).__name__}\n响应内容：{self.res.text[:500]}"

        actual_len = len(arr)
        assert actual_len == expected_len, f"数组 '{key}' 长度不对：期望 {expected_len}，实际 {actual_len}\n响应内容：{self.res.text[:500]}"



    def response_time(self, max_seconds):

        if isinstance(max_seconds, str):
            try:
                max_seconds = float(max_seconds)
            except ValueError:
                raise AssertionError(
                    f"响应时间期望值无法转成数字：'{max_seconds}'\n"
                    f"实际耗时：{self.res.elapsed.total_seconds():.2f} 秒\n"
                    f"响应内容：{self.res.text[:500]}"
                )
        elapsed = self.res.elapsed.total_seconds()
        assert elapsed <= max_seconds, f"响应太慢：耗时 {elapsed:.2f} 秒，最大允许 {max_seconds} 秒"



    def text_contains(self, text):








        assert text in self.res.text, f"响应中找不到文字 '{text}'\n响应内容：{self.res.text[:500]}"



    def is_success(self):

        self.status_code(200)
        self.json_value('code', 0)
        self.json_has_key('data')

    def is_fail(self, code, msg=None):

        self.status_code(200)
        self.json_value('code', code)
        self.json_has_key('msg')
        if msg is not None:
            self.json_value('msg', msg)