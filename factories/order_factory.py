import json
import os
import uuid
from datetime import datetime


class OrderFactory:
    """订单数据工厂"""

    _templates = None

    @classmethod
    def _load_templates(cls):
        """加载模板（懒加载）"""
        if cls._templates is None:
            template_file = os.path.join(
                os.path.dirname(__file__),
                "../data/order_templates.json"
            )
            with open(template_file, "r", encoding="utf-8") as f:
                cls._templates = json.load(f)
        return cls._templates

    @classmethod
    def create_order(cls, **overrides):
        """
        创建订单数据

        Args:
            **overrides: 覆盖默认值的字段

        Returns:
            dict: 完整的订单数据

        Example:
            order_data = OrderFactory.create_order(
                consigneeName="张三",
                details=[{"sku": "SKU001", "qty": 2}],
                template="urgent"
            )
        """
        templates = cls._load_templates()

        # 1. 从 default 模板开始
        order_data = templates["default"].copy()

        # 2. 如果指定了其他模板，合并进去
        template_name = overrides.pop("template", None)
        if template_name and template_name in templates:
            template = templates[template_name]
            order_data.update(template)

        # 3. 生成动态字段
        order_data["orderNo"] = overrides.get("orderNo", cls._generate_order_no())
        order_data["referenceNo"] = overrides.get("referenceNo", cls._generate_reference_no())
        order_data["saleTime"] = overrides.get("saleTime", datetime.now().strftime("%Y-%m-%d"))

        # 4. 应用用户覆盖的字段
        for key, value in overrides.items():
            if value is not None:
                order_data[key] = value

        # 5. 特殊处理：如果传了 details，确保格式正确
        if "details" in overrides and overrides["details"]:
            order_data["details"] = cls._format_details(overrides["details"])

        return order_data

    @classmethod
    def _generate_order_no(cls):
        """生成订单号"""
        return f"TS-CL{str(uuid.uuid4()).replace('-', '')[:32]}"

    @classmethod
    def _generate_reference_no(cls):
        """生成参考号"""
        return f"TS-CL{str(uuid.uuid4()).replace('-', '')[:32]}"

    @classmethod
    def _format_details(cls, details):
        """格式化 details 字段"""
        if isinstance(details, list):
            return details
        return [{"sku": details.get("sku"), "qty": details.get("qty")}]