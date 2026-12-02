"""Publish an approved replacement into a running R3 candidate, by asset ID and hash."""
import argparse,hashlib,os,shutil,tempfile,wave
from pathlib import Path
from inventory import R,digest
IDS={'MUS_THEME_WANG','MUS_THEME_BATTLE'}
def publish(root,asset,source,sha):
    if asset not in IDS:raise ValueError('Only the two replaceable draft themes are accepted')
    sha=sha.lower()
    if len(sha)!=64 or any(c not in '0123456789abcdef' for c in sha):raise ValueError('SHA-256 required')
    storage=root/'hot_audio';storage.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=storage,delete=False,suffix='.pending') as tmp: path=Path(tmp.name)
    try:
        shutil.copyfile(source,path)
        if digest(path)!=sha:raise ValueError('Source hash mismatch')
        with wave.open(str(path)) as wav:
            if (wav.getframerate(),wav.getsampwidth(),wav.getnchannels(),wav.getcomptype())!=(48000,2,2,'NONE'):raise ValueError('Expected stereo 48k/16-bit PCM')
        dest=storage/(sha+'.wav')
        if not dest.exists():os.replace(path,dest)
        elif digest(dest)!=sha:raise ValueError('Existing content-addressed WAV failed verification')
        # Each theme has its own pointer so independent updates cannot overwrite each other.
        with tempfile.NamedTemporaryFile(dir=storage,delete=False,mode='w',encoding='ascii') as pointer:pointer.write(sha+'\n')
        os.replace(pointer.name,storage/(asset+'.sha256'))
    finally:path.unlink(missing_ok=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('id',choices=sorted(IDS));p.add_argument('wav',type=Path);p.add_argument('expected_sha256')
    args=p.parse_args();publish(R,args.id,args.wav,args.expected_sha256);print('Published',args.id)