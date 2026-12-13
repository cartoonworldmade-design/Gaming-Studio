# Gaming-Studio

Three-game development prototype: SuperTuxKart, Luanti (Minetest Game), Xonotic. No generative AI or paid AI APIs. Original engines, offline game bots or scripted Lua movement, and eSpeak NG English narration. Not human-played gameplay.

## Run on an authorized Linux host
Ubuntu 24.04, normal user with sudo, software OpenGL or compatible GPU. No verified free cardless always-on provider is included. Run one game at a time.
```sh
bash install.sh
.venv/bin/python studio.py record supertuxkart --seconds 60
.venv/bin/python studio.py record luanti --seconds 60
.venv/bin/python studio.py record xonotic --seconds 60
```
Targets 720p/24fps. SuperTuxKart demo race; Luanti scripted construction (not survival); Xonotic offline bot spectator. Voice is an introduction, not live event commentary. Inspect game logs and review video/audio before publication. Verify rights to assets and music.

## Private YouTube test
Enable YouTube Data API v3 and create a desktop OAuth client. Run `python authorize.py client_secret.json youtube_token.json` with the requirements installed on a computer with a browser. Keep credentials outside GitHub. Copy the approved video's SHA-256 from report.json:
```sh
.venv/bin/python studio.py upload out/FOLDER --approve-sha256 HASH --token /secure/youtube_token.json --channel-id CHANNEL_ID --made-for-kids no
```
Choose accurate audience designation. Upload is private only and requires exact channel identity and reviewed video hash. Uncertain upload outcomes block retry. No live schedule, shorts, event commentary, thumbnail upload or automatic public posting yet.

## GitHub CI
GitHub Actions is used for software development tests only, not continuous unrelated video production. See https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features. No account-based quota circumvention. Production recording requires an authorized host. Actual game execution, installation, video capture, hosting and YouTube upload are unverified.
