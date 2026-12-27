import requests
import smtplib
from email.mime.text import MIMEText
import os

API_KEY = os.environ['YOUTUBE_API_KEY']
CHANNEL_ID = os.environ['CHANNEL_ID']
EMAIL_ADDRESS = os.environ['EMAIL_ADDRESS']
EMAIL_PASSWORD = os.environ['EMAIL_PASSWORD']

def get_latest_video():
    url = (
        f'https://www.googleapis.com/youtube/v3/search'
        f'?key={API_KEY}&channelId={CHANNEL_ID}&order=date&part=snippet&maxResults=1'
    )
    response = requests.get(url).json()
    items = response.get('items', [])
    if not items:
        raise ValueError(f"No videos found. API response: {response}")
    return items[0]['id']['videoId']

def send_email(video_id):
    msg = MIMEText(f'New video uploaded: https://www.youtube.com/watch?v={video_id}')
    msg['Subject'] = 'New YouTube Video Alert'
    msg['From'] = EMAIL_ADDRESS
    msg['To'] = EMAIL_ADDRESS

    with smtplib.SMTP('smtp.gmail.com', 587) as server:
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)

if __name__ == '__main__':
    latest_video_id = get_latest_video()

    try:
        with open('latest_video.txt', 'r') as f:
            last_video_id = f.read().strip()
    except FileNotFoundError:
        last_video_id = ''

    if last_video_id == '':
        print('First run: saving current latest video without sending email.')
    elif latest_video_id != last_video_id:
        send_email(latest_video_id)
        print(f'Sent notification for {latest_video_id}')
    else:
        print('No new video.')

    with open('latest_video.txt', 'w') as f:
        f.write(latest_video_id)
