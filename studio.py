#!/usr/bin/env python3
"""Offline game capture on an authorized Linux host; no generative AI."""
import argparse, hashlib, json, os, shutil, subprocess, time
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parent
GAMES={
 'supertuxkart':('SuperTuxKart','An automatic kart race. Watch the racers compete for position.'),
 'luanti':('Luanti','Welcome to a scripted voxel construction demonstration.'),
 'xonotic':('Xonotic','This is an offline arena match with built in game bots. We are observing the match.')
}
def run(args,**kw):
 return subprocess.run([str(a) for a in args],check=True,**kw)
def sha(path):
 with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def game_command(game,home,seed,seconds,xonotic_path):
 if game=='supertuxkart':
  return ['supertuxkart','--fullscreen','--screensize=1280x720','--demo-mode=1','--demo-laps=5','--demo-karts=6',f'--seed={seed}'],None
 if game=='xonotic':
  exe=Path(xonotic_path).expanduser().resolve()/'xonotic-linux64-sdl'
  return [str(exe),'+vid_width','1280','+vid_height','720','+vid_fullscreen','1','+cl_maxfps','30','+sv_public','0','+sv_lan','1','+sv_autopause','0','+bot_number','6','+skill','4','+g_dm','1','+g_start_delay','0','+timelimit','10','+map','stormkeep'],exe.parent
 world=home/'.minetest/worlds/studio'
 world.mkdir(parents=True,exist_ok=True)
 shutil.copytree(ROOT/'luanti_mod',world/'worldmods/studio_demo',dirs_exist_ok=True)
 (world/'world.mt').write_text('gameid = minetest\nbackend = sqlite3\ncreative_mode = true\nenable_damage = false\nload_mod_studio_demo = true\n')
 config=home/'minetest.conf'
 config.write_text(f'fullscreen = true\nscreen_w = 1280\nscreen_h = 720\nfps_max = 30\nviewing_range = 60\ncreative_mode = true\nenable_damage = false\nfixed_map_seed = {seed}\nmg_name = flat\n')
 return [shutil.which('luanti') or 'minetest','--go','--world',str(world),'--gameid','minetest','--config',str(config),'--name','Studio'],None
def verify(path,minimum):
 info=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',path],capture_output=True,text=True).stdout)
 streams=info['streams']; video=next(s for s in streams if s['codec_type']=='video')
 duration=float(info['format']['duration'])
 if duration<minimum or not any(s['codec_type']=='audio' for s in streams) or (video['width'],video['height'])!=(1280,720): raise RuntimeError('Media format check failed')
 raw=run(['ffmpeg','-v','error','-i',path,'-vf','fps=1,scale=64:36,format=gray','-f','rawvideo','-'],capture_output=True).stdout
 n=64*36; frames=[raw[i:i+n] for i in range(0,len(raw)-n+1,n)]
 moving=sum(sum(abs(a-b) for a,b in zip(x,y))/n>2 for x,y in zip(frames,frames[1:]))
 if len(frames)<5 or moving<max(2,len(frames)//5): raise RuntimeError('Motion check failed')
 return {'duration':duration,'moving_frame_pairs':moving,'sha256':sha(path),'resolution':'1280x720','audio_stream':True,'review_required':True}
def record(args):
 if os.environ.get('GITHUB_ACTIONS')=='true': raise RuntimeError('Production capture requires an authorized separate Linux host.')
 if not 30<=args.seconds<=600: raise ValueError('seconds must be 30–600')
 for c in ('Xvfb','xdotool','ffmpeg','ffprobe','pactl','pulseaudio','espeak-ng'):
  if not shutil.which(c): raise RuntimeError('Missing '+c+'; run install.sh')
 out=Path(args.output).resolve()/(args.game+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')); out.mkdir(parents=True)
 home=out/'home'; home.mkdir()
 env=os.environ.copy(); env.update(DISPLAY=':89',LIBGL_ALWAYS_SOFTWARE='1',PULSE_SINK='studio_game',SDL_AUDIODRIVER='pulse',XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'))
 if args.game=='luanti':
  actual=Path.home()/'.minetest/games'; target=home/'.minetest/games'; target.parent.mkdir(exist_ok=True); target.symlink_to(actual,target_is_directory=True)
  env['HOME']=str(home); env['PULSE_SERVER']=os.environ.get('PULSE_SERVER',f'unix:/run/user/{os.getuid()}/pulse/native')
 cmd,cwd=game_command(args.game,home,args.seed,args.seconds,args.xonotic_path)
 subprocess.run(['pulseaudio','--start'],check=False)
 sink=run(['pactl','load-module','module-null-sink','sink_name=studio_game','rate=48000','channels=2'],capture_output=True,text=True).stdout.strip()
 processes=[]
 try:
  with open(out/'display.log','w') as dl,open(out/'game.log','w') as gl,open(out/'capture.log','w') as cl:
   display=subprocess.Popen(['Xvfb',':89','-screen','0','1280x720x24','-nolisten','tcp'],stdout=dl,stderr=dl); processes.append(display); time.sleep(2)
   if display.poll() is not None: raise RuntimeError('Display failed')
   game=subprocess.Popen(cmd,cwd=cwd,env=env,stdout=gl,stderr=gl); processes.append(game); time.sleep(args.warmup)
   if game.poll() is not None: raise RuntimeError('Game exited before capture')
   if args.game=='xonotic':
    run(['xdotool','key','grave'],env=env); time.sleep(.5)
    run(['xdotool','type','spectate'],env=env); run(['xdotool','key','Return','grave'],env=env); time.sleep(2); run(['xdotool','click','1'],env=env)
   raw=out/'raw.mp4'
   run(['ffmpeg','-nostdin','-y','-thread_queue_size','512','-f','x11grab','-video_size','1280x720','-framerate','24','-i',':89.0','-thread_queue_size','512','-f','pulse','-i','studio_game.monitor','-t',args.seconds,'-c:v','libx264','-preset','ultrafast','-crf','23','-pix_fmt','yuv420p','-c:a','aac',raw],stdout=cl,stderr=cl,timeout=args.seconds+90)
   if game.poll() is not None: raise RuntimeError('Game exited during capture')
 finally:
  for p in reversed(processes):
   if p.poll() is None:
    p.terminate()
    try: p.wait(timeout=5)
    except subprocess.TimeoutExpired: p.kill(); p.wait()
  subprocess.run(['pactl','unload-module',sink],check=False)
 title,narration=GAMES[args.game]; voice=out/'voice.wav'
 run(['espeak-ng','-v','en-us','-s','150','-w',voice,narration])
 final=out/'gameplay.mp4'
 run(['ffmpeg','-v','error','-y','-i',raw,'-i',voice,'-filter_complex','[0:a]volume=0.65[g];[1:a]volume=1.2,adelay=1500:all=1[n];[g][n]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-movflags','+faststart',final])
 report=verify(final,args.seconds-3); report.update(game=args.game,title=f'{title} | Offline automated gameplay preview',description=f'Original engine capture. {narration}\nProgrammed offline demonstration; synthetic eSpeak narration. Not a human-played match.',seed=args.seed)
 run(['ffmpeg','-v','error','-y','-ss',str(args.seconds//2),'-i',final,'-frames:v','1',out/'thumbnail.jpg'])
 (out/'report.json').write_text(json.dumps(report,indent=2)); print(out)
def upload(args):
 from google.oauth2.credentials import Credentials
 from google.auth.transport.requests import Request
 from googleapiclient.discovery import build
 from googleapiclient.http import MediaFileUpload
 folder=Path(args.folder); report=json.loads((folder/'report.json').read_text()); video=folder/'gameplay.mp4'
 if (folder/'uploaded.json').exists() or (folder/'upload-pending.json').exists(): raise RuntimeError('Upload already attempted; reconcile YouTube Studio before retry')
 if args.approve_sha256!=report['sha256'] or sha(video)!=report['sha256']: raise RuntimeError('Review video first and supply exact SHA-256')
 verify(video,27)
 scopes=['https://www.googleapis.com/auth/youtube.upload','https://www.googleapis.com/auth/youtube.readonly']
 creds=Credentials.from_authorized_user_file(args.token,scopes)
 if not creds.valid: creds.refresh(Request())
 api=build('youtube','v3',credentials=creds,cache_discovery=False)
 channels=api.channels().list(part='id',mine=True).execute().get('items',[])
 if len(channels)!=1 or channels[0]['id']!=args.channel_id: raise RuntimeError('Wrong YouTube channel')
 with (folder/'upload-pending.json').open('x') as f: json.dump({'sha256':report['sha256']},f)
 result=api.videos().insert(part='snippet,status',body={'snippet':{'title':report['title'],'description':report['description'],'categoryId':'20'},'status':{'privacyStatus':'private','selfDeclaredMadeForKids':args.made_for_kids=='yes'}},media_body=MediaFileUpload(str(video),resumable=True)).execute()
 (folder/'uploaded.json').write_text(json.dumps({'video_id':result['id'],'sha256':report['sha256']})); (folder/'upload-pending.json').unlink(); print(result['id'])
def main():
 p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='action',required=True)
 r=sub.add_parser('record'); r.add_argument('game',choices=GAMES); r.add_argument('--seconds',type=int,default=60); r.add_argument('--seed',type=int,default=42); r.add_argument('--warmup',type=int,default=25); r.add_argument('--output',default='out'); r.add_argument('--xonotic-path',default='~/Xonotic'); r.set_defaults(fn=record)
 u=sub.add_parser('upload'); u.add_argument('folder'); u.add_argument('--approve-sha256',required=True); u.add_argument('--token',required=True); u.add_argument('--channel-id',required=True); u.add_argument('--made-for-kids',choices=['yes','no'],required=True); u.set_defaults(fn=upload)
 a=p.parse_args(); a.fn(a)
if __name__=='__main__': main()
