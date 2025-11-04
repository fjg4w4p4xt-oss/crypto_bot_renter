import time, json
from pathlib import Path
import pandas as pd
from data_fetch import fetch_klines
from indicators import add_indicators
from telegram_utils import send_telegram_message
from utils import utc_now, fmt_price

def build_msg(symbol, side, price, sl, tp):
    icon = "🟢" if side == "LONG" else "🔴"
    return f"{symbol} {icon} {side} @ {fmt_price(price)} | SL {fmt_price(sl)} | TP {fmt_price(tp)}"

def main(config_path="config.json"):
    cfg = json.loads(Path(config_path).read_text())
    pairs = cfg["pairs"]
    interval = cfg["binance_interval"]
    step_minutes = int(cfg["interval_minutes"])
    limit = int(cfg.get("history_limit", 300))
    risk = cfg["risk"]
    sigcfg = cfg["signal"]
    log_path = Path(cfg.get("log_path", "crypto_signals_log.csv"))
    tg = cfg["telegram"]

    # Notifica di avvio
    if tg["enabled"]:
        send_telegram_message(tg["bot_token"], tg["chat_id"], "✅ Bot Crypto partito con successo 🚀")
        send_telegram_message(tg["bot_token"], tg["chat_id"], "📡 Connessione stabilita – inizio monitoraggio mercati...")

    last_side = {p: "NEUTRAL" for p in pairs}
    while True:
        ts = utc_now()
        new_signals = 0
        rows_to_log = []

        for symbol in pairs:
            try:
                df = fetch_klines(symbol, interval=interval, limit=limit)
            except Exception:
                continue
            if df.empty:
                continue
            x = add_indicators(df)
            if x.empty:
                continue

            last = x.iloc[-1]
            price = float(last["close"])
            ema9, ema50 = last["ema_9"], last["ema_50"]
            rsi, macd_hist, atr = last["rsi_14"], last["macd_hist"], last["atr_14"]
            side = "NEUTRAL"

            if ema9 > ema50 and sigcfg["rsi_min_long"] <= rsi <= sigcfg["rsi_max_long"] and macd_hist > 0:
                side = "LONG"
            elif ema9 < ema50 and sigcfg["rsi_min_short"] <= rsi <= sigcfg["rsi_max_short"] and macd_hist < 0:
                side = "SHORT"

            if side in ("LONG", "SHORT") and side != last_side[symbol]:
                sl_mult, tp_mult = risk["sl_atr_mult"], risk["tp_atr_mult"]
                sl = price - atr * sl_mult if side == "LONG" else price + atr * sl_mult
                tp = price + atr * tp_mult if side == "LONG" else price - atr * tp_mult
                msg = build_msg(symbol, side, price, sl, tp)
                send_telegram_message(tg["bot_token"], tg["chat_id"], msg)
                last_side[symbol] = side
                new_signals += 1
                rows_to_log.append({
                    "timestamp": ts.isoformat(), "symbol": symbol, "side": side,
                    "price": price, "sl": sl, "tp": tp, "rsi": rsi, "macd_hist": macd_hist, "atr": atr
                })

        if rows_to_log:
            header = not log_path.exists()
            pd.DataFrame(rows_to_log).to_csv(log_path, mode="a", header=header, index=False)

        if new_signals == 0:
            msg_wait = "🕐 Rimanere in attesa, nessun segnale affidabile trovato."
            send_telegram_message(tg["bot_token"], tg["chat_id"], msg_wait)

        time.sleep(step_minutes * 60)

if __name__ == "__main__":
    main()
