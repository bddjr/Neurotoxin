"""Local timing analysis only. The Scratch project always uses the original MP3."""
from pathlib import Path
import subprocess
import sys
import itertools
import numpy as np
from analyze import pcm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'ort'))
import onnxruntime as ort

ALPHABET = '_???|ETAONIHSRDLUMWCFGYPBVK\'XJQZ'


def model(name):
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 5
    return ort.InferenceSession(str(HERE / name), opts, providers=['CPUExecutionProvider'])


def separate():
    # UVR MDX Inst HQ 3 estimates stereo accompaniment. Discard the edge
    # context of each pass and preserve the original sample positions.
    session = model('inst3.onnx')
    audio = pcm(HERE.parents[1] / 'neurotoxin_audio.mp3', 44100, 2).T
    n, hop, margin = 6144, 1024, 12*1024
    size = 255*hop
    step = size-2*margin
    win = np.hanning(n+1)[:-1].astype(np.float32)
    signal = np.pad(audio, ((0,0),(margin+n//2, size+n)))
    output = np.empty(audio.shape[1], np.float32)
    weights = np.zeros(size+n, np.float32)
    for j in range(256):
        weights[j*hop:j*hop+n] += win**2
    for i in range(0, len(output), step):
        block = signal[:, i:i+size+n]
        frames = np.lib.stride_tricks.sliding_window_view(block, n, axis=-1)[:,::hop]
        z = np.fft.rfft(frames * win, axis=-1)[:,:,:3072]
        tensor = np.stack([z.real,z.imag],axis=1).reshape(1,4,256,3072).transpose(0,1,3,2).copy()
        tensor[:,:,:3] = 0
        inst = session.run(None, {'input':tensor.astype(np.float32)})[0][0]
        spec = (inst[::2]+1j*inst[1::2]).mean(axis=0).T
        restored = np.fft.irfft(spec, n=n)*win
        wave = np.zeros(size+n, np.float32)
        for j, frame in enumerate(restored):
            wave[j*hop:j*hop+n] += frame
        sl = slice(n//2+margin, n//2+margin+min(step, len(output)-i))
        output[i:i+step] = block[:,sl].mean(axis=0)-1.022*wave[sl]/weights[sl]
        if i % (step*5)==0:
            print('voice', round(i/44100,2), flush=True)
    result = subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ar','44100','-ac','1',
                                      '-i','pipe:0','-ar','16000','-f','f32le','pipe:1'], input=output.tobytes())
    return np.frombuffer(result, np.float32)


def emissions(x, name):
    # 20 ms output frames with a second of overlapping context on both sides.
    session = model(name)
    audio_input = session.get_inputs()[0].name
    stride, margin = 500, 50
    sig = np.pad(x,(margin*320,(stride+margin+1)*320))
    chunks = []
    for start in range(0,len(x)//320,stride):
        seg = sig[start*320:(start+stride+2*margin)*320+80]
        norm = (seg-seg.mean())/max(seg.std(),1e-5)
        logits = session.run(None,{audio_input:norm[None]})[0][0,margin:margin+stride]
        chunks.append(logits)
        text = ''.join(ALPHABET[i] for i,_ in itertools.groupby(logits.argmax(1)) if i)
        print(start/50, text.replace('|',' '),flush=True)
    return np.vstack(chunks)[:len(x)//320]


if __name__ == '__main__':
    voice = HERE / 'voice16.npy'
    if not voice.exists():
        np.save(voice, separate())
    x = np.load(voice)
    for name, speed, file in [('lv60', 1, 'large'), ('lv60', .81, 'lower'),
                              ('en960', 1, 'vocals_ctc'), ('en960', .81, 'base_lower')]:
        dest = HERE / (file+'.npy')
        if dest.exists():
            continue
        samples = x if speed==1 else np.interp(np.arange(0,len(x),speed),np.arange(len(x)),x).astype(np.float32)
        np.save(dest, emissions(samples, name+'.onnx'))
