import argparse, os
from google_auth_oauthlib.flow import InstalledAppFlow
p=argparse.ArgumentParser(); p.add_argument('client_json'); p.add_argument('output'); a=p.parse_args()
flow=InstalledAppFlow.from_client_secrets_file(a.client_json,['https://www.googleapis.com/auth/youtube.upload','https://www.googleapis.com/auth/youtube.readonly'])
creds=flow.run_local_server(port=0)
fd=os.open(a.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
with os.fdopen(fd,'w') as f: f.write(creds.to_json())
