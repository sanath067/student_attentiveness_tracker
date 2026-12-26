"""Download the face detection models (about 55 MB) into predictor/"""
import hashlib
import os
import urllib.request

MODELS = {
    'face_detection_yunet_2023mar.onnx': (
        'https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx',
        '8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4'),
    'lbfmodel.yaml': (
        'https://raw.githubusercontent.com/kurnianggoro/GSOC2017/master/data/lbfmodel.yaml',
        '70dd8b1657c42d1595d6bd13d97d932877b3bed54a95d3c4733a0f740d1fd66b'),
}

os.makedirs('predictor', exist_ok=True)
for name, (url, sha256) in MODELS.items():
    target = os.path.join('predictor', name)
    if os.path.exists(target):
        print(f'{name} is already downloaded.')
        continue
    print(f'Downloading {name}...')
    with urllib.request.urlopen(url) as response:
        content = response.read()
    if hashlib.sha256(content).hexdigest() != sha256:
        raise SystemExit(f'{name} was not downloaded correctly. Please try again.')
    with open(target, 'wb') as file:
        file.write(content)
print('The models are ready.')
