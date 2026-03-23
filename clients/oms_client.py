import os
import requests
import logging
from config.settings import Config

logger = logging.getLogger(__name__)


class OMSClient:
    def __init__(self):
        self.base_url = Config.OMS_BASE_URL
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": Config.OMS_AUTH,
            "Content-Type": "application/json"
        })

    def create_order(self, order_data):
        """创建订单"""
        url = f"{self.base_url}/oms/v1/order/create"
        logger.info(f"创建订单: {order_data.get('orderNo')}")
        logger.debug(f"请求参数: {order_data}")
        response = self.session.post(url, json=order_data)
        logger.info(f"响应状态码: {response.status_code}")
        return response

    @staticmethod
    def is_success(response):
        """判断订单创建是否成功"""
        data = response.json()
        # 成功时 code=200，失败时 code=500 或其他
        return data.get("code") == 200

    @staticmethod
    def is_failed(response):
        return not OMSClient.is_success(response)

    @staticmethod
    def get_error_message(response):
        """获取错误信息"""
        data = response.json()
        # 优先取 msg，如果没有则取 errcode
        return data.get("msg", data.get("errcode", "未知错误"))

    @staticmethod
    def get_order_result(response):
        """获取订单创建结果（成功时返回 referenceNo 和 foNo）"""
        if not OMSClient.is_success(response):
            return None
        data = response.json().get("data", {})
        return {
            "reference_no": data.get("referenceNo"),
            "fo_no": data.get("foNo")
        }

    def _request(self, method, url, **kwargs):
        """封装通用请求方法，统一处理异常和响应"""
        full_url = f"{Config.OMS_BASE_URL}{url}"
        try:
            response = self.session.request(method, full_url, timeout=10, **kwargs)
            response.raise_for_status()  # 自动抛出4xx/5xx错误
            # 校验响应是否为JSON格式
            try:
                resp_json = response.json()
            except ValueError:
                self.logger.error(f"响应非JSON格式: {response.text}")
                raise
            # # 提取业务异常（如code != 200时）
            # if resp_json.get("code") != 200:
            #     self.logger.error(f"业务异常: {resp_json}")
            #     raise AssertionError(f"接口返回错误: {resp_json.get('message')}")
            # self.logger.info(f"Request success: {method} {full_url}, response: {response.text[:200]}")
            return response.json()
        except (Timeout, ConnectionError) as e:
            self.logger.error(f"网络异常: {str(e)}")
            raise