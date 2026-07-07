import json as json_mod
import requests
from .config import Config
from .logger import get_logger


class BaseAPI:

    def __init__(self):

        cfg = Config()
        self.base_url = cfg.base_url
        self.timeout = cfg.timeout


        self.log = get_logger()


        self.s = requests.Session()
        self.s.headers["Content-Type"] = "application/json"


    def _build_url(self, path):

        base = self.base_url.rstrip('/')
        path_fixed = path.lstrip('/')
        return f"{base}/{path_fixed}"


    def _log_request(self, method, url, params=None, json=None, data=None):

        msg = f"{method} {url}"
        if params:
            msg += f"\n  查询参数: {json_mod.dumps(params, ensure_ascii=False)}"
        if json:

            body = json_mod.dumps(json, ensure_ascii=False)
            if len(body) > 2000:
                body = body[:2000] + "...(截断)"
            msg += f"\n  请求体(JSON): {body}"
        if data:
            body = str(data)
            if len(body) > 2000:
                body = body[:2000] + "...(截断)"
            msg += f"\n  请求体(data): {body}"
        self.log.debug(msg)

    def _log_response(self, res):

        msg = f"响应 {res.status_code}  |  耗时 {res.elapsed.total_seconds():.2f}s"
        try:
            body = res.text
            if len(body) > 2000:
                body = body[:2000] + "...(截断)"
            msg += f"\n  响应体: {body}"
        except Exception:
            msg += "\n  响应体: (无法读取)"
        self.log.debug(msg)

        self.log.info(f"{res.status_code}  |  {res.elapsed.total_seconds():.2f}s")


    def _handle_request_error(self, method, url, error):

        from requests.exceptions import (
            ConnectionError, Timeout, TooManyRedirects, RequestException
        )
        err_type = type(error).__name__
        if isinstance(error, Timeout):
            hint = (
                f"请求超时！\n"
                f"  请求方式: {method}\n"
                f"  请求地址: {url}\n"
                f"  超时设置: {self.timeout} 秒\n"
                f"  请检查: 1) 服务器是否响应慢  2) 超时时间是否太短  3) 网络是否稳定"
            )
        elif isinstance(error, ConnectionError):
            hint = (
                f"连接失败，无法访问服务器！\n"
                f"  请求方式: {method}\n"
                f"  请求地址: {url}\n"
                f"  请检查: 1) base_url 配置是否正确  2) 服务器是否在运行  3) 网络是否通"
            )
        elif isinstance(error, TooManyRedirects):
            hint = (
                f"请求被重定向次数过多！\n"
                f"  请求方式: {method}\n"
                f"  请求地址: {url}\n"
                f"  请检查: 接口 URL 是否正确（可能拼错了）"
            )
        else:
            hint = (
                f"请求时发生异常！\n"
                f"  请求方式: {method}\n"
                f"  请求地址: {url}\n"
                f"  异常类型: {err_type}\n"
                f"  异常信息: {error}"
            )
        self.log.error(hint)
        raise AssertionError(hint) from error


    def get(self, path, params=None, headers=None, timeout=None):
        url = self._build_url(path)
        t = timeout if timeout is not None else self.timeout
        self._log_request("GET", url, params=params)

        try:
            res = self.s.get(url, params=params, headers=headers, timeout=t)
        except requests.exceptions.RequestException as e:
            self._handle_request_error("GET", url, e)

        self._log_response(res)
        return res


    def post(self, path, json=None, data=None, params=None, headers=None, timeout=None):
        url = self._build_url(path)
        t = timeout if timeout is not None else self.timeout
        self._log_request("POST", url, params=params, json=json, data=data)

        try:
            res = self.s.post(url, json=json, data=data, params=params,
                              headers=headers, timeout=t)
        except requests.exceptions.RequestException as e:
            self._handle_request_error("POST", url, e)

        self._log_response(res)
        return res


    def put(self, path, json=None, data=None, headers=None, timeout=None):
        url = self._build_url(path)
        t = timeout if timeout is not None else self.timeout
        self._log_request("PUT", url, json=json, data=data)

        try:
            res = self.s.put(url, json=json, data=data, headers=headers, timeout=t)
        except requests.exceptions.RequestException as e:
            self._handle_request_error("PUT", url, e)

        self._log_response(res)
        return res


    def delete(self, path, params=None, json=None, headers=None, timeout=None):
        url = self._build_url(path)
        t = timeout if timeout is not None else self.timeout
        self._log_request("DELETE", url, params=params, json=json)

        try:
            res = self.s.delete(url, params=params, json=json, headers=headers, timeout=t)
        except requests.exceptions.RequestException as e:
            self._handle_request_error("DELETE", url, e)

        self._log_response(res)
        return res


    def close(self):
        self.s.close()