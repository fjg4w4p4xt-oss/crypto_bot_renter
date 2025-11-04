from datetime import datetime, timezone
def utc_now(): return datetime.now(timezone.utc)
def fmt_price(px): return f"{px:.4f}" if px < 1000 else f"{px:.2f}"
