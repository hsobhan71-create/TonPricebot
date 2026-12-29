import os
import requests

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]


def get_ton_prices():
  cg_url = "https://api.coingecko.com/api/v3/simple/price?ids=the-open-network&vs_currencies=usd"
  cg_res = requests.get(cg_url, timeout=15)
  cg_res.raise_for_status()
  ton_usd = float(cg_res.json()["the-open-network"]["usd"])

  nob_url = "https://api.nobitex.ir/market/stats?srcCurrency=usdt&dstCurrency=rls"
  nob_res = requests.get(nob_url, timeout=15)
  nob_res.raise_for_status()
  usdt_toman = float(nob_res.json()["stats"]["usdt-rls"]["latest"]) / 10

  ton_toman = int(round(ton_usd * usdt_toman))
  return ton_usd, ton_toman


def main():
  ton_usd, ton_toman = get_ton_prices()
  formatted_toman = f"{ton_toman:,}"

  text = (
      "💎 <b>قیمت لحظه‌ای تون‌کوین (TON)</b>\n\n"
      f"💵 دلار: <code>${ton_usd:.2f}</code>\n"
      f"🇮🇷 تومان: <code>{formatted_toman} تومان</code>\n\n"
      f"📢 {CHANNEL_ID}"
  )

  url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
  resp = requests.post(
      url,
      data={"chat_id": CHANNEL_ID, "text": text, "parse_mode": "HTML"},
      timeout=15,
  )
  resp.raise_for_status()


if __name__ == "__main__":
  main()
