import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
import pandas as pd
from google.colab import userdata

# --- Конфигурация --- (Координаты теперь встроены)
# Список локаций, извлеченный из meteo.csv
LOCATIONS = [
    {'name': '1', 'latitude': 67.875, 'longitude': 74.875, 'timezone': 'Europe/Moscow'},
    {'name': '2', 'latitude': 66.625, 'longitude': 72.875, 'timezone': 'Europe/Moscow'},
    {'name': '3', 'latitude': 66.5, 'longitude': 76.5, 'timezone': 'Europe/Moscow'},
    {'name': '4', 'latitude': 66.0, 'longitude': 74.625, 'timezone': 'Europe/Moscow'},
    {'name': '5', 'latitude': 65.5, 'longitude': 73.5, 'timezone': 'Europe/Moscow'},
    {'name': '6', 'latitude': 64.625, 'longitude': 72.375, 'timezone': 'Europe/Moscow'},
    {'name': '7', 'latitude': 64.25, 'longitude': 71.125, 'timezone': 'Europe/Moscow'},
    {'name': '8', 'latitude': 64.0, 'longitude': 69.625, 'timezone': 'Europe/Moscow'},
    {'name': '9', 'latitude': 63.875, 'longitude': 67.75, 'timezone': 'Europe/Moscow'},
    {'name': '10', 'latitude': 63.25, 'longitude': 67.0, 'timezone': 'Europe/Moscow'},
    {'name': '11', 'latitude': 62.5, 'longitude': 65.875, 'timezone': 'Europe/Moscow'},
    {'name': '12', 'latitude': 61.875, 'longitude': 64.875, 'timezone': 'Europe/Moscow'},
    {'name': '13', 'latitude': 66.125, 'longitude': 76.625, 'timezone': 'Europe/Moscow'},
    {'name': '14', 'latitude': 65.875, 'longitude': 74.5, 'timezone': 'Europe/Moscow'},
    {'name': '15', 'latitude': 65.5, 'longitude': 72.5, 'timezone': 'Europe/Moscow'},
    {'name': '16', 'latitude': 64.75, 'longitude': 71.0, 'timezone': 'Europe/Moscow'},
    {'name': '17', 'latitude': 64.25, 'longitude': 69.0, 'timezone': 'Europe/Moscow'},
    {'name': '18', 'latitude': 63.75, 'longitude': 66.625, 'timezone': 'Europe/Moscow'},
    {'name': '19', 'latitude': 63.0, 'longitude': 65.125, 'timezone': 'Europe/Moscow'},
    {'name': '20', 'latitude': 62.75, 'longitude': 64.375, 'timezone': 'Europe/Moscow'},
    {'name': '21', 'latitude': 62.875, 'longitude': 61.625, 'timezone': 'Europe/Moscow'},
    {'name': '22', 'latitude': 63.1875, 'longitude': 59.75, 'timezone': 'Europe/Moscow'},
    {'name': '23', 'latitude': 62.25, 'longitude': 63.5, 'timezone': 'Europe/Moscow'},
    {'name': '24', 'latitude': 61.375, 'longitude': 63.25, 'timezone': 'Europe/Moscow'},
    {'name': '25', 'latitude': 61.375, 'longitude': 63.375, 'timezone': 'Europe/Moscow'},
    {'name': '26', 'latitude': 61.0, 'longitude': 62.0, 'timezone': 'Europe/Moscow'},
    {'name': '27', 'latitude': 61.0625, 'longitude': 62.0, 'timezone': 'Europe/Moscow'},
    {'name': '28', 'latitude': 60.6875, 'longitude': 60.4375, 'timezone': 'Europe/Moscow'},
    {'name': '29', 'latitude': 60.625, 'longitude': 60.375, 'timezone': 'Europe/Moscow'},
    {'name': '30', 'latitude': 59.8125, 'longitude': 60.25, 'timezone': 'Europe/Moscow'},
    {'name': '31', 'latitude': 59.75, 'longitude': 60.0, 'timezone': 'Europe/Moscow'},
    {'name': '32', 'latitude': 58.625, 'longitude': 59.9375, 'timezone': 'Europe/Moscow'},
    {'name': '33', 'latitude': 59.0625, 'longitude': 60.625, 'timezone': 'Europe/Moscow'},
    {'name': '34', 'latitude': 65.875, 'longitude': 74.5, 'timezone': 'Europe/Moscow'},
    {'name': '35', 'latitude': 61.5, 'longitude': 63.375, 'timezone': 'Europe/Moscow'}
]

# Настройки OpenMeteo
FORECAST_DAYS = 16 # Прогноз на 16 дней вперед
OUTPUT_CSV_FILENAME = "/content/meteo.csv" # Новое имя файла для всех локаций

# Настройки для отправки почты
SENDER_EMAIL = "VIZibert@yandex.ru"
RECEIVER_EMAIL = "VI.Zibert@ttg.gazprom.ru"
EMAIL_APP_PASSWORD = userdata.get('EMAIL_APP_PASSWORD') # Пароль приложения, хранится в Colab Secrets
SMTP_SERVER = "smtp.yandex.ru"
SMTP_PORT = 465 # Для SSL

# --- Функции для получения и обработки прогноза погоды ---
def get_hourly_weather_forecast(latitude, longitude, forecast_days, timezone):
    base_url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,pressure_msl,relative_humidity_2m,wind_speed_10m,wind_direction_10m,shortwave_radiation",
        "timezone": timezone,
        "forecast_days": forecast_days
    }

    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status() # Вызывает исключение для ошибок HTTP (4xx или 5xx)
        data = response.json()
        return data
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе к OpenMeteo API для ({latitude}, {longitude}): {e}")
        return None

def format_hourly_forecast_to_dataframe(weather_data, location_name):
    if not weather_data or 'hourly' not in weather_data:
        return None

    hourly_data = weather_data['hourly']

    df = pd.DataFrame({
        'location_name': location_name,
        'time': hourly_data['time'],
        'temperature_2m_c': hourly_data['temperature_2m'],
        'pressure_msl_hpa': hourly_data['pressure_msl'],
        'relative_humidity_2m_percent': hourly_data['relative_humidity_2m'],
        'wind_speed_10m_kmh': hourly_data['wind_speed_10m'],
        'wind_direction_10m_degrees': hourly_data['wind_direction_10m'],
        'shortwave_radiation_wm2': hourly_data['shortwave_radiation']
    })
    return df

def send_email_with_attachment(sender_email, receiver_email, password, smtp_server, smtp_port, subject, body, attachment_path):
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = subject

    msg.attach(MIMEText(body, 'plain'))

    # Прикрепляем файл
    try:
        with open(attachment_path, "rb") as attachment:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f"attachment; filename= {attachment_path.split('/')[-1]}")
        msg.attach(part)
    except FileNotFoundError:
        print(f"Ошибка: Файл вложения не найден: {attachment_path}")
        return False

    try:
        with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
            server.login(sender_email, password)
            server.sendmail(sender_email, receiver_email, msg.as_string())
        print("Email с прогнозом успешно отправлен!")
        return True
    except Exception as e:
        print(f"Ошибка при отправке почты: {e}")
        return False

# --- Основная логика ---
if __name__ == "__main__":
    print(f"Запуск программы получения почасового прогноза на {FORECAST_DAYS} дней для {len(LOCATIONS)} локаций...")

    all_forecasts_df = pd.DataFrame()

    for location in LOCATIONS:
        loc_name = location['name']
        loc_latitude = location['latitude']
        loc_longitude = location['longitude']
        loc_timezone = location['timezone']

        print(f"Получение прогноза для {loc_name} (широта: {loc_latitude}, долгота: {loc_longitude})...")
        weather_data = get_hourly_weather_forecast(loc_latitude, loc_longitude, FORECAST_DAYS, loc_timezone)

        if weather_data:
            location_df = format_hourly_forecast_to_dataframe(weather_data, loc_name)
            if location_df is not None:
                all_forecasts_df = pd.concat([all_forecasts_df, location_df], ignore_index=True)
            else:
                print(f"Не удалось отформатировать данные прогноза для {loc_name}.")
        else:
            print(f"Не удалось получить данные о погоде для {loc_name}.")

    if not all_forecasts_df.empty:
        try:
            # Заменяем 'T' на ',' в столбце 'time'
            all_forecasts_df['time'] = all_forecasts_df['time'].str.replace('T', ',')
            # Сохраняем объединенный DataFrame в CSV
            all_forecasts_df.to_csv(OUTPUT_CSV_FILENAME, index=False, encoding='utf-8-sig')
            print(f"Почасовой прогноз для всех локаций успешно сохранен в файл: {OUTPUT_CSV_FILENAME}")
            # Для просмотра первых строк в Colab (необязательно)
            print("\nПервые 5 строк CSV из объединенного файла:")
            print(pd.read_csv(OUTPUT_CSV_FILENAME).head().to_markdown(index=False, numalign="left", stralign="left"))

            # Отправляем файл по почте
            email_subject = f"Ежедневный прогноз погоды за {datetime.now().strftime('%Y-%m-%d')}"
            email_body = "Во вложении находится почасовой прогноз погоды на 16 дней."
            send_email_with_attachment(SENDER_EMAIL, RECEIVER_EMAIL, EMAIL_APP_PASSWORD, SMTP_SERVER, SMTP_PORT, email_subject, email_body, OUTPUT_CSV_FILENAME)

        except IOError as e:
            print(f"Ошибка при записи файла: {e}")
    else:
        print("Не удалось получить данные для ни одной из локаций, CSV файл не будет создан.")

    print("Программа завершена.")
