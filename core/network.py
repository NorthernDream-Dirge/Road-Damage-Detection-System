"""core.network: WebRTC 实时检测所需的 STUN 服务器获取工具。"""

import logging
import urllib.request

logger = logging.getLogger(__name__)

STUN_LIST_URL = (
    "https://raw.githubusercontent.com/pradt2/always-online-stun/master/valid_hosts.txt"
)
FALLBACK_STUN_SERVER = "stun.l.google.com:19302"


def get_stun_server(timeout: float = 3.0) -> str:
    """获取可用 STUN 服务器地址，失败时自动回退至公共备用节点。"""
    try:
        with urllib.request.urlopen(STUN_LIST_URL, timeout=timeout) as response:
            hosts = response.read().decode("utf-8").splitlines()
            hosts = [h.strip() for h in hosts if h.strip()]
            if hosts:
                return hosts[0]
    except Exception as exc:
        logger.warning("获取在线 STUN 列表失败，使用备用节点: %s", exc)
    return FALLBACK_STUN_SERVER
