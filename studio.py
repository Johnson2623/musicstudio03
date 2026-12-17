"""Local batch stem separation and audio profiling. Python 3.11."""
import os, argparse, subprocess, sys, json, csv
from pathlib import Path

def chords(chroma):
    import numpy as np
    names='C C# D Eb E F F# G Ab A Bb B'.split()
    options=[(names[k]+s,[k,(k+t)%12,(k+7)%12]) for k in range(12) for s,t in [('',4),('m',3)]]
    return ['N' if max(v)<.01 else max(options,key=lambda item:sum(v[item[1]]))[0] for v in chroma.T]

def analyze(path, folder, transcribe):
    import numpy as np
    import librosa as lib
    sr=22050
    def load(f):
        return lib.load(f,sr=sr)[0]
    x=load(path)
    backing=None
    segments=[]
    for i in range(0,len(x),8*sr):
        y=x[i:i+8*sr]
        segments.append({'start':i//sr,'rms':round(float(np.sqrt(np.mean(y*y))),4)})
    for s in segments:
        s['energy']='high' if s['rms']>=np.percentile([r['rms'] for r in segments],75) else 'normal'
    report={'track':path.name,'energy_8s':segments, 'chords_2s':[]}
    for stem in folder.glob('*.wav'):
        y=load(stem)
        report[stem.stem+'_rms']=float(np.sqrt(np.mean(y*y)))
        if stem.stem not in ('vocals','drums'):
            backing=y.copy() if backing is None else backing+y
        if stem.stem=='vocals':
            hz=lib.yin(y,fmin=70,fmax=950,sr=sr)
            rms=lib.feature.rms(y=y)[0]
            voiced=hz[rms>max(.005,np.percentile(rms,60))]
            if len(voiced):
                report['vocal_pitch_10_90_percentiles']=[str(lib.hz_to_note(f)) for f in np.percentile(voiced,[10,90])]
            if transcribe:
                from faster_whisper import WhisperModel
                parts,_=WhisperModel(os.getenv('STUDIO_WHISPER','small'),device='cpu',compute_type='int8').transcribe(lib.resample(y,orig_sr=sr,target_sr=16000),beam_size=3)
                lines=list(parts)
                (folder/'lyrics.txt').write_text('\n'.join(p.text.strip() for p in lines),encoding='utf8')
                (folder/'lyrics.lrc').write_text('\n'.join(f'[{int(p.start//60):02}:{p.start%60:05.2f}]{p.text}' for p in lines),encoding='utf8')
    if backing is not None:
        floor=max(.001,report.get('vocals_rms',0)*.14)
        for i in range(0,len(backing),2*sr):
            chunk=backing[i:i+2*sr]
            note='N'
            if len(chunk)>=4096 and np.sqrt(np.mean(chunk**2))>=floor:
                chroma=lib.feature.chroma_stft(y=chunk,sr=sr,n_fft=4096,hop_length=1024,tuning=0).mean(axis=1)
                if np.sort(chroma)[-3]>.15*max(chroma):
                    note=chords(chroma[:,None])[0]
            report['chords_2s'].append(note)
    (folder/'analysis.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('tracks',nargs='+',type=Path)
    p.add_argument('--lyrics',action='store_true')
    args=p.parse_args()
    from tempfile import mkdtemp
    root=Path(mkdtemp(prefix='Studio-',dir='.')).resolve()
    print(root,flush=True)
    for i,f in enumerate(args.tracks):
        dst=root/str(i+1)
        subprocess.run([sys.executable,'-m','demucs','-n','htdemucs_6s','-o',str(dst),str(f.resolve())],check=True)
        analyze(f,dst/'htdemucs_6s'/f.stem,args.lyrics)
