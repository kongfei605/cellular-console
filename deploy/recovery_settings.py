"""Shared recovery policy for the deployment renderer and Linux service."""

from urllib.parse import urlsplit

from host_profile import FIRMWARE

DEFAULTS = dict(
    enabled=False,
    usb_path="",
    vendor="2c7c",
    product="0125",
    device_id="",
    verify_url="",
    firmware=FIRMWARE,
    fault_seconds=90,
    scan_wait=30,
    rediscover_wait=75,
    reset_wait=120,
    verify_seconds=20,
    interval_seconds=5,
    cycle_spacing=900,
    cycle_per_hour=3,
    cycle_per_day=6,
    reset_spacing=21600,
    reset_per_day=2,
    failure_breaker_seconds=3600,
)


def validate_settings(settings, host):
    if not isinstance(settings, dict) or set(settings) - (
        set(DEFAULTS) - {"device_id", "usb_path", "vendor", "product", "firmware"}
    ):
        raise ValueError("unknown recovery configuration")
    cfg = {**DEFAULTS, **settings}
    if type(cfg["enabled"]) is not bool:
        raise ValueError("enabled must be boolean")
    cfg.update(device_id=host["device_id"], usb_path=host["usb_path"], firmware=FIRMWARE)
    if not isinstance(cfg["verify_url"], str):
        raise ValueError("verify_url must be a string")
    target = urlsplit(cfg["verify_url"])
    if cfg["enabled"] or cfg["verify_url"]:
        if (
            target.scheme != "https"
            or not target.hostname
            or target.username
            or target.password
            or target.fragment
        ):
            raise ValueError("explicit credential-free HTTPS verification URL required")
    # Production budgets cannot be shortened by a config typo or a test setting.
    for key in [
        "fault_seconds",
        "scan_wait",
        "rediscover_wait",
        "reset_wait",
        "verify_seconds",
        "cycle_spacing",
        "reset_spacing",
        "failure_breaker_seconds",
    ]:
        if type(cfg[key]) is not int or not DEFAULTS[key] <= cfg[key] <= 86400:
            raise ValueError("unsafe time budget: " + key)
    for key in ["cycle_per_hour", "cycle_per_day", "reset_per_day"]:
        if type(cfg[key]) is not int or not 1 <= cfg[key] <= DEFAULTS[key]:
            raise ValueError("unsafe action limit: " + key)
    if type(cfg["interval_seconds"]) is not int or not 5 <= cfg["interval_seconds"] <= 30:
        raise ValueError("unsafe polling interval")
    return cfg
