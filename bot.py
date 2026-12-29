import os
import requests

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]
# نرخ پشتیبان اختیاری (تومان به ازای هر USDT) در صورت قطعی همه APIهای ایرانی
FALLBACK_USDT_TOMAN = float(os.environ.get("FALLBACK_USDT_TOMAN", "0"))


def get_ton_usd():
  url = "https://api.coingecko.com/api/v3/simple/price?ids=the-open-network&vs_currencies=usd"
  res = requests.get(url, timeout=15)
  res.raise_for_status()
  return float(res.json()["the-open-network"]["usd"])


def get_usdt_toman():
  # ۱. تلاش برای گرفتن نرخ از نوبیتکس
  sources = [
      "https://api.nobitex.ir/market/stats?srcCurrency=usdt&dstCurrency=rls",
      "https://apiv2.nobitex.ir/market/stats?srcCurrency=usdt&dstCurrency=rls",
  ]
  for url in sources:
    try:
      res = requests.get(url, timeout=10)
      res.raise_for_status()
      data = res.json()
      latest = float(data["stats"]["usdt-rls"]["latest"])
      # اگر عدد بزرگ‌تر از ۱ میلیون بود احتمالاً ریال است
      return latest / 10 if latest > 1_000_000 else latest
    except Exception:
      continue

  # ۲. تلاش برای گرفتن نرخ تتر به تومان از والکس (در صورت در دسترس بودن)
  try:
    res = requests.get(
        "https://api.wallex.ir/v1/markets/USDTTMN", timeout=10
    )
    res.raise_for_status()
    price = res.json()["result"]["stats"]["lastPrice"]
    return float(price)
  except Exception:
    pass

  # ۳. نرخ پشتیبان از Secrets (اگر تنظیم شده باشد)
  if FALLBACK_USDT_TOMAN > 0:
    return FALLBACK_USDT_TOMAN

  raise RuntimeError(
      "هیچ منبع معتبر برای قیمت تتر به تومان در محیط GitHub Actions در دسترس"
      " نبود."
  )


def main():
  ton_usd = get_ton_usd()
  try:
    usdt_toman = get_usdt_toman()
    ton_toman = int(round(ton_usd * usdt_toman))
    toman_line = f"🇮🇷 تومان: <code>{ton_toman:,} تومان</code>\n"
  except Exception as e:
    print(f"Warning (toman): {e}")
    toman_line = ""

  text = (
      "💎 <b>قیمت لحظه‌ای تون‌کوین (TON)</b>\n\n"
      f"💵 دلار: <code>${ton_usd:.2f}</code>\n"
      f"{toman_line}\n"
      f"📢 {CHANNEL_ID}"
  )

  url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
  resp = requests.post(
      url,
      data={"chat_id": CHANNEL_ID, "text": text, "parse_mode": "HTML"},
      timeout=15,
  )
  if not resp.ok:
      print("TELEGRAM_ERROR:", resp.text)
  resp.raise_for_status()


if __name__ == "__main__":
  main()
