from io import BytesIO
from PIL import Image


def make_image_bytes():
    img = Image.new('RGB', (32, 32), color=(255, 0, 0))
    bio = BytesIO()
    img.save(bio, format='PNG')
    bio.seek(0)
    return bio.getvalue()


def auth_header(client):
    client.post('/api/auth/register', json={'email':'a@a.com','username':'a','password':'secret123'})
    tok = client.post('/api/auth/login', json={'username_or_email':'a@a.com','password':'secret123'}).get_json()['access_token']
    return {'Authorization': f'Bearer {tok}'}


def test_upload_and_stream(client):
    headers = auth_header(client)
    img_bytes = make_image_bytes()
    resp = client.post('/api/upload', headers=headers, data={'file': (BytesIO(img_bytes), 'test.png')})
    assert resp.status_code == 201
    file_id = resp.get_json()['fileId']

    resp = client.get(f'/api/uploads/{file_id}')
    assert resp.status_code == 200
    assert resp.headers['Content-Type']


def test_predict_with_file_bytes(client):
    img_bytes = make_image_bytes()
    resp = client.post('/api/predict', data={'file': (BytesIO(img_bytes), 'x.png')})
    assert resp.status_code == 200
    body = resp.get_json()
    assert 'labels' in body and 'confidences' in body
