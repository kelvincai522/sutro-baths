"""Create a user-facing ZIP without the build workstation's paths or compiled modules."""
from pathlib import Path
import hashlib,sys,shutil,zipfile,tempfile,json,subprocess
import OpenEXR
import numpy as np
import soundfile as sf
BASE=Path(__file__).resolve().parent
root=BASE.parent
src=BASE/'Sutro-Finishing'
release=BASE/'Sutro-Baths-finishing.zip'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def negative(f,sample):
    take=json.loads((root/'digital'/'G'/f'{f:04}.json').read_text())
    p=root/'frames'/take['src']/f'{f:04}.exr'
    with OpenEXR.File(str(p)) as scene:
        assert len(scene.parts)==1
        assert int(scene.header()['Frame'])==f
        assert int(scene.header()['cycles.ViewLayer.samples'])==take['samples']
        rgb=scene.channels()['RGB'].pixels
        assert rgb.shape==(2160,3840,3)
        scene.header()['File']='Sutro-Baths.blend'
        scene.write(str(sample))
        with OpenEXR.File(str(sample)) as check:
            assert check.header()['File']=='Sutro-Baths.blend'
            assert np.array_equal(check.channels()['RGB'].pixels,rgb)
    print('Linear camera data verified',sample.name,sample.stat().st_size,flush=True)
def checkaudio():
    r={}
    for p in (src/'audio').glob('*.wav'):
        with sf.SoundFile(str(p)) as ff:
            assert ff.samplerate==48000 and ff.channels==2 and ff.subtype=='PCM_24' and ff.frames==60*48000
            r[p.stem]=ff.read(dtype='int32').astype('int64')//256
        assert digest(p)==digest(root/'sound'/'tracks'/'edit'/p.name)
    assert len(r)==3
    main=r['Sutro-Baths-stereo']
    parts=r['Water-and-gallery']+r['An-afternoon-at-Sutro-Baths']
    print('Audio sum, absolute peak difference',abs(main-parts).max(),flush=True)
    assert abs(main-parts).max()<5
    assert (src/'audio/Sutro-Baths.vtt').read_text().count(' --> ')==18
def press(proof=False):
    for f in (src/'audio').glob('*.wav'):
        original=root/'sound'/'tracks'/'edit'/f.name
        assert original.is_file()
        shutil.copyfile(original,f)
    checkaudio()
    sample=src/'example'/'0526.exr'
    if not proof:negative(526,sample)
    else:sample=BASE/'sample-0075.exr';negative(75,sample)
    members=[p for p in src.rglob('*') if p.is_file() and p.suffix in ('.py','.md','.txt','.npz','.exr','.wav','.vtt') and not p.name.startswith('.')]
    if proof:members.append(sample)
    members=sorted(members)
    shore=src/'shore'/'Coast.wav'
    assert digest(shore)==digest(root/'sound'/'surf'/'prints'/'The western shore.wav')
    with sf.SoundFile(str(shore)) as ff:
        assert (ff.samplerate,ff.channels,ff.frames)==(48000,2,576000)
    assert shore.with_suffix('.vtt').read_text().count(' --> ')==5
    assert len(members)==19,(len(members),[str(p) for p in members])
    temp=release.with_name('demo.zip' if proof else '.partial.zip')
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as archive:
        for m in members:
            tag=m.relative_to(BASE).as_posix()
            if m.suffix in ('.md','.py','.txt','.vtt'):
                s=m.read_text()
                assert all(str(root) not in s for root in (BASE.resolve(), Path.home()))
                if m.suffix=='.py':compile(s,m.name,'exec')
            if m.suffix=='.exr':
                assert all(str(root).encode() not in m.read_bytes() for root in (BASE.resolve(), Path.home()))
            archive.write(m,tag,compress_type=zipfile.ZIP_STORED if m.suffix in ('.npz','.exr') else zipfile.ZIP_DEFLATED)
    with tempfile.TemporaryDirectory(dir=BASE) as dest:
        with zipfile.ZipFile(temp) as archive:
            assert archive.testzip() is None
            archive.extractall(dest)
            for m in members:
                assert digest(m)==digest(Path(dest)/m.relative_to(BASE))
    if not proof: temp.replace(release)
    p=temp if proof else release
    print(p.name,p.stat().st_size,digest(p))
    if not proof:
        (root/'logs/finishing.sha256').write_text(digest(p)+'  atelier/'+p.name+'\n')
if __name__=='__main__':press('proof' in sys.argv)
