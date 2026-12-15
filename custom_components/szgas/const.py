"""Constants for the Suzhou Gas integration."""

DOMAIN = "szgas"

BASE_URL = "http://szgasgroup.com"

CONF_CUSTID = "custid"
CONF_SCAN_INTERVAL = "scan_interval"
DEFAULT_SCAN_INTERVAL = 86400  # 数据每日凌晨上报一次，默认 24h 轮询

PATH_CUST_INFO = "/api/WxOperation/getCustInfo"
PATH_NB_INFO = "/api/WxOperation/getNbInfo"

# valveStatus 原始值 -> 显示
VALVE_STATUS = {
    "01": "开阀",
    "02": "关阀",
}

USER_AGENT = (
    "Mozilla/5.0 (Linux; Android 17) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/116.0.0.0 Mobile Safari/537.36 "
    "XWEB/1160289 MMWEBSDK/20260902 MicroMessenger/8.0.49"
)
REFERER = "http://szgasgroup.com/szrqwx-vue/"
