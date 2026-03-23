import pytest
from factories.order_factory import OrderFactory
import logging

logger = logging.getLogger(__name__)


class TestOrder:

    def _assert_order_success(self, response, oms_client):
        """验证订单创建成功，并返回结果数据"""
        assert response.status_code == 200
        assert oms_client.is_success(response), \
            f"订单创建失败: {oms_client.get_error_message(response)}"
        result = oms_client.get_order_result(response)
        assert result is not None
        assert result["reference_no"] is not None
        assert result["fo_no"] is not None
        return result

    """订单接口测试"""

    @pytest.mark.smoke
    def test_create_order_success(self, oms_client):
        """测试创建订单 - 成功场景"""
        logger.info("========== 测试创建订单 - 成功场景 ==========")

        # 1. 准备测试数据
        order_data = OrderFactory.create_order(
            details=[{"sku": "TEST-0302-001", "qty": 1}],
            consigneeName="测试用户",
            consigneeTel="13800138000"
        )

        # 2. 调用接口
        response = oms_client.create_order(order_data)
        # 3. 验证订单是否创建成功
        result = self. _assert_order_success(response, oms_client)

        logger.info(f"✅ 订单创建成功: referenceNo={result['reference_no']}, foNo={result['fo_no']}")

    @pytest.mark.error
    @pytest.mark.parametrize("error_code, expected_msg", [
        ("30001", "发货仓库不存在"),
        ("30003", "派送渠道编号不存在，相关字段:logisticsServiceCode", ),
        ("00000", "收货人不能为空，相关字段：consigneeName"),
    ])
    def test_create_order_errors(self, oms_client, error_code, expected_msg):
        """测试创建订单 - 错误场景（参数化）"""
        logger.info(f"========== 测试错误场景: {expected_msg} ==========")

        # 构造会触发对应错误的测试数据
        order_data = OrderFactory.create_order(
            details=[{"sku": "TEST-0302-001", "qty": 1}],
            consigneeName="测试用户"
        )

        # 根据错误码修改特定字段
        if error_code == "30001":
            order_data["warehouseCode"] = "INVALID_WAREHOUSE"
        elif error_code == "30003":
            order_data["logisticsServiceCode"] = "INVALID_LOGISTICS"
        elif error_code == "00000":
            order_data.pop("consigneeName", None)  # 缺少必填字段

        response = oms_client.create_order(order_data)

        # 断言 HTTP 状态码
        assert response.status_code == 200
        # 断言业务失败
        assert oms_client.is_failed(response)

        # 断言错误信息
        error_msg = oms_client.get_error_message(response)
        assert expected_msg in error_msg, f"期望错误信息包含'{expected_msg}'，实际'{error_msg}'"

        logger.info(f"✅ 预期错误场景验证通过: {error_msg}")

    @pytest.mark.error
    def test_create_order_missing_required(self, oms_client):
        """测试创建订单 - 缺少必填字段"""
        logger.info("========== 测试缺少必填字段 ==========")

        # 缺少 details 字段
        order_data = OrderFactory.create_order(
            consigneeName="测试用户",
            consigneeTel="13800138000"
        )
        # 手动删除必填字段
        order_data.pop("details", None)

        response = oms_client.create_order(order_data)

        assert response.status_code == 200
        assert oms_client.is_failed(response)

        error_msg = oms_client.get_error_message(response)
        assert "参数错误" in error_msg or "details" in error_msg

        logger.info(f"✅ 缺少必填字段测试通过: {error_msg}")

    def test_create_order_insured(self, oms_client):

        """测试创建订单 - 投保场景"""
        logger.info("========== 测试投保场景 ==========")
        order_data = OrderFactory.create_order(
            template="insured",
            details=[{"sku": "TEST-0302-001", "qty": 1}],
            consigneeName="投保用户",
            consigneeTel="13800138000"
        )

        response = oms_client.create_order(order_data)

        assert response.status_code == 200

        # 3. 验证订单是否创建成功
        result = self._assert_order_success(response, oms_client)

        assert order_data["isInsured"] == 1
        assert order_data["insuranceAmount"] == 100.00

        logger.info(f"✅ 订单创建成功: referenceNo={result['reference_no']}, foNo={result['fo_no']}")

    def test_create_order_urgent(self, oms_client):
        """测试创建订单 - 加急场景"""
        order_data = OrderFactory.create_order(
            template="urgent",
            details=[{"sku": "TEST-0302-001", "qty": 1}],
            consigneeName="加急用户",
            notes="客户要求当天发货"
        )

        response = oms_client.create_order(order_data)
        # 3. 验证订单是否创建成功
        result = self._assert_order_success(response, oms_client)

        assert order_data["isConfirm"] == 0
        assert "客户要求当天发货" in order_data["notes"]
        logger.info(f"✅ 订单创建成功: referenceNo={result['reference_no']}, foNo={result['fo_no']}")

    def test_full_process(self, oms_client):
        """完整流程测试"""

        # 创建订单
        order_data = OrderFactory.create_order(
            details=[{"sku": "TEST-0302-001", "qty": 1}],
            consigneeName="测试用户"
        )
        response = oms_client.create_order(order_data)
        # 3. 验证订单是否创建成功
        result = self._assert_order_success(response, oms_client)
        reference_no = result["reference_no"]
        fo_no = result["fo_no"]

        logger.info(f"订单创建成功: referenceNo={reference_no}, foNo={fo_no}")

        # 后续可以用 fo_no 去 WMS 查询出库状态等
        # ...