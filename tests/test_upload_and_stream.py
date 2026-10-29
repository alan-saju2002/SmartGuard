import os
import urllib.request
import urllib.parse
import http.cookiejar

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

# Login
login_data = urllib.parse.urlencode({'email': 'admin@smartguard.com', 'password': 'admin123'}).encode()
opener.open('http://127.0.0.1:5000/login', login_data)
print("1. Logged in successfully.")

# Upload sample video
video_path = 'tests/sample_motion_test.mp4'
if os.path.exists(video_path):
    boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
    body = (
        f'--{boundary}\r\n'
        f'Content-Disposition: form-data; name="name"\r\n\r\n'
        f'Test Recorded Motion Video\r\n'
        f'--{boundary}\r\n'
        f'Content-Disposition: form-data; name="video_file"; filename="sample_motion_test.mp4"\r\n'
        f'Content-Type: video/mp4\r\n\r\n'
    ).encode() + open(video_path, 'rb').read() + f'\r\n--{boundary}--\r\n'.encode()

    req = urllib.request.Request(
        'http://127.0.0.1:5000/cameras/upload-video',
        data=body,
        headers={'Content-Type': f'multipart/form-data; boundary={boundary}'}
    )
    resp = opener.open(req)
    print("2. Video uploaded! Redirect URL:", resp.geturl())

    # Fetch live stream frame
    stream_resp = opener.open('http://127.0.0.1:5000/video')
    first_chunk = stream_resp.read(2048)
    print("3. Stream Chunk Received! Length:", len(first_chunk))
    print("Stream active and returning video frames!")
