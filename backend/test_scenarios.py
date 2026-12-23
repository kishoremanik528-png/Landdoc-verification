from app import create_app

app = create_app()
client = app.test_client()
officer_id = app.config.get('DEFAULT_OFFICER_ID', '')
officer_password = (
    app.config.get('DEFAULT_OFFICER_PASSWORD')
    or app.config.get('DEMO_OFFICER_PASSWORD')
)

if not officer_password:
    raise SystemExit(
        'Set DEFAULT_OFFICER_PASSWORD or DEMO_OFFICER_PASSWORD in backend/.env to run scenario checks.'
    )

login = client.post(
    '/api/auth/officer/login',
    json={'officer_id': officer_id, 'password': officer_password},
)
if login.status_code != 200:
    raise SystemExit(f'Officer authentication failed with status {login.status_code}.')

headers = {'Authorization': f"Bearer {login.get_json()['token']}"}

for i in range(1, 6):
    key = f'scenario_{i}'
    r = client.post(f'/api/demo/scenarios/{key}/run', headers=headers)
    if r.status_code != 201:
        raise SystemExit(f'{key} failed with status {r.status_code}.')
    d = r.get_json() or {}
    risk_level = d.get('risk_level', 'N/A')
    risk_score = d.get('risk_score', 'N/A')
    title = d.get('title', '')[:60]
    print(f'{key}: status={r.status_code} risk={risk_level} score={risk_score} | {title}')
