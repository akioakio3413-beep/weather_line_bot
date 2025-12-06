from flask import Flask, request
import os
import requests
from linebot import LineBotApi, WebhookHandler
from linebot.models import MessageEvent, TextMessage, TextSendMessage
from linebot.exceptions import InvalidSignatureError

app = Flask(__name__)

# 環境変数から取得
LINE_TOKEN = os.environ['LINE_TOKEN']
LINE_SECRET = os.environ['LINE_SECRET']
OPENWEATHER_KEY = os.environ['WEATHER_API_KEY']

line_bot_api = LineBotApi(LINE_TOKEN)
handler = WebhookHandler(LINE_SECRET)

@app.route("/callback", methods=['POST'])
def callback():
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        return 'Invalid signature', 400
    return 'OK'

# メッセージ受信時の処理
@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    text = event.message.text.strip()
    # キーワードが「○○天気」かチェック
    if text.endswith("天気"):
        city = text.replace("天気", "")  # ○○部分を取り出す
        weather_text = get_weather(city)
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=weather_text)
        )
    else:
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text="「○○天気」と入力してください。例：彦根天気")
        )

# OpenWeatherMapから天気を取得
def get_weather(city):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_KEY}&units=metric&lang=ja"
    res = requests.get(url).json()
    if res.get("cod") != 200:
        return f"{city}の天気情報は取得できませんでした。"
    weather = res['weather'][0]['description']
    temp = res['main']['temp']
    return f"{city}の天気: {weather}, 気温: {temp}℃"

if __name__ == "__main__":
    app.run(port=5000)
