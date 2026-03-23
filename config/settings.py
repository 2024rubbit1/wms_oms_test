import os
from dotenv import load_dotenv

# 加载 .env 文件（本地开发）
load_dotenv()

# ========== 环境切换：TEST_ENV =  test / prod ==========
ENV = os.environ.get("TEST_ENV", "test").lower()


# ========== 基础配置（所有环境共享） ==========
class BaseConfig:
    REQUEST_TIMEOUT = 30
    RETRY_TIMES = 3
    LOG_LEVEL = "INFO"
    ENV = ENV  # 添加这一行


# ========== 各环境配置 ==========


class TestConfig(BaseConfig):
    OMS_BASE_URL = os.environ.get("OMS_BASE_URL_TEST")
    WMS_BASE_URL = os.environ.get("WMS_BASE_URL_TEST")

    OMS_AUTH = os.environ.get("OMS_AUTH_TEST")
    WMS_USER = os.environ.get("WMS_USER_TEST")
    WMS_PWD = os.environ.get("WMS_PWD_TEST")

    LOG_LEVEL = "INFO"
    # ========== 订单创建环境参数 ==========
    LOGISTICS_CODE = "XOD"                  # 测试环境物流
    SALE_CHANNEL = "AMAZON"                 # 测试环境渠道

class ProdConfig(BaseConfig):
    OMS_BASE_URL = os.environ.get("OMS_BASE_URL_PROD")
    WMS_BASE_URL = os.environ.get("WMS_BASE_URL_PROD")

    OMS_AUTH = os.environ.get("OMS_AUTH_PROD")
    WMS_USER = os.environ.get("WMS_USER_PROD")
    WMS_PWD = os.environ.get("WMS_PWD_PROD")

    LOG_LEVEL = "WARNING"
    # ========== 订单创建环境参数 ==========
    LOGISTICS_CODE = "XOD_PROD"  # 生产环境物流
    SALE_CHANNEL = "AMAZON_PROD"  # 生产环境渠道


# ========== 根据 ENV 自动选择配置 ==========
if ENV == "test":
    Config = TestConfig
elif ENV == "prod":
    Config = ProdConfig
else:
    raise ValueError(f"未知环境: {ENV}")

# ========== 验证必要配置（避免漏配） ==========
if not Config.OMS_AUTH:
    raise ValueError("OMS_AUTH 未配置，请检查环境变量")
if not Config.WMS_USER or not Config.WMS_PWD:
    raise ValueError("WMS_USER 或 WMS_PWD 未配置")