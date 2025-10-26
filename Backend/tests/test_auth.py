def test_register_and_login(client):
    # register
    resp = client.post('/api/auth/register', json={
        'email': 'user@example.com',
        'username': 'user1',
        'password': 'secret123'
    })
    assert resp.status_code in (201, 409)

    # login
    resp = client.post('/api/auth/login', json={
        'username_or_email': 'user@example.com',
        'password': 'secret123'
    })
    assert resp.status_code == 200
    data = resp.get_json()
    assert 'access_token' in data
