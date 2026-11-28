"""Observe a newly launched normal play session for the reported flat white surface.

No scripted input, keyboard injection, memory writes or focus requests. Native
recording captures the next command frame, so its proximity to the detected
window image must be checked before claiming reproduction. The observer never
closes the player's game. A smoke test closes only its own short-lived child.
"""
from pathlib import Path
import argparse,ctypes,datetime,hashlib,io,json,os,subprocess,sys,time,traceback
from collections import deque
from ctypes import wintypes
import numpy as np
from PIL import Image

def white_fraction(picture):
    # Downsample before array work; large solid surfaces survive point sampling.
    # A five-level window tolerates slight channel differences in presentation.
    if picture.width>640:picture=picture.resize((640,max(1,round(picture.height*640/picture.width))),Image.Resampling.NEAREST)
    pixels=np.asarray(picture.convert('RGB'),dtype=np.int16)
    red,green,blue=pixels[:,:,0],pixels[:,:,1],pixels[:,:,2]
    minimum=np.minimum(np.minimum(red,green),blue)
    maximum=np.maximum(np.maximum(red,green),blue)
    equal=(maximum-minimum<=5)&(minimum>=190)
    grey=((red+green+blue)//3).astype(np.uint8)
    counts=np.convolve(np.bincount(grey[equal],minlength=256),np.ones(5,dtype=np.int64),'same')
    colour=int(counts.argmax())
    water=(pixels[:,:,1]>pixels[:,:,0]+10)&(pixels[:,:,2]>pixels[:,:,0]+5)&(pixels[:,:,1]>40)&(pixels[:,:,0]<180)
    return float(counts[colour])/pixels.shape[0]/pixels.shape[1],colour,float(water.mean())

class RecentFrames:
    """Bounded context images, not lossless renderer evidence."""
    def __init__(self):self.rows=deque();self.bytes=0
    def add(self,at,picture,score):
        if picture.width>640:picture=picture.resize((640,max(1,round(picture.height*640/picture.width))),Image.Resampling.BILINEAR)
        stream=io.BytesIO();picture.convert('RGB').save(stream,format='JPEG',quality=90,subsampling=0);data=stream.getvalue()
        self.rows.append((at,data,score));self.bytes+=len(data)
        while self.rows and (at-self.rows[0][0]>10 or self.bytes>24*(1<<20)):
            self.bytes-=len(self.rows.popleft()[1])
    def save(self,directory):
        directory.mkdir();rows=[]
        for n,(at,data,score)in enumerate(self.rows):
            name=f'{n:04d}-{at:09.3f}.jpg';(directory/name).write_bytes(data);rows.append(dict(file=name,elapsed_seconds=at,white_fraction=score))
        report=dict(frames=rows,compressed_bytes=self.bytes,scope='Last10seconds of observed window images,640pixels wide,JPEG context. Capture sampling can miss short flashes;not lossless pixels,gameFPS or renderer state.')
        (directory/'index.json').write_text(json.dumps(report,indent=2)+'\n');return len(rows)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-images',nargs='+',type=Path)
    parser.add_argument('--smoke-test',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--smoke-close',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--smoke-maximized',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--draw-state-history',action='store_true',help=argparse.SUPPRESS)
    args=parser.parse_args()
    if args.check_images:
        for path in args.check_images:
            with Image.open(path) as picture:fraction,colour,water=white_fraction(picture)
            print(json.dumps(dict(path=str(path),solid_gray_fraction=fraction,gray_value=colour,water_fraction=water,candidate=fraction>=.08 and water>=.01)))
        return
    root=Path(__file__).resolve().parents[1];sdk=root.parent/'temp-recomp'
    sys.path.insert(0,str(sdk/'tools'));import windows_memory
    exe=root/'build/retail/Release/transworldsurf_retail.exe'
    disc=root/'ISO/TransWorld Surf (USA).iso'
    legacy_disc=root/disc.name
    if not disc.is_file() and legacy_disc.is_file():
        disc=legacy_disc
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    receipt=json.loads((root/'build/retail/build-receipt.json').read_bytes())
    expected=sha(exe)
    if receipt['executable']['sha256']!=expected:raise RuntimeError('The current game build receipt does not match the executable.')
    # Refuse an existing play session; this tool only owns the child it creates.
    class Entry(ctypes.Structure):
        _fields_=[('size',wintypes.DWORD),('usage',wintypes.DWORD),('pid',wintypes.DWORD),('heap',ctypes.c_size_t),('module',wintypes.DWORD),('threads',wintypes.DWORD),('parent',wintypes.DWORD),('priority',wintypes.LONG),('flags',wintypes.DWORD),('name',wintypes.WCHAR*260)]
    k=ctypes.WinDLL('kernel32',use_last_error=True);u=ctypes.WinDLL('user32',use_last_error=True)
    k.CreateToolhelp32Snapshot.argtypes=[wintypes.DWORD,wintypes.DWORD];k.CreateToolhelp32Snapshot.restype=wintypes.HANDLE
    k.Process32FirstW.argtypes=k.Process32NextW.argtypes=[wintypes.HANDLE,ctypes.POINTER(Entry)];k.CloseHandle.argtypes=[wintypes.HANDLE]
    snapshot=k.CreateToolhelp32Snapshot(2,0)
    if snapshot==wintypes.HANDLE(-1).value:raise ctypes.WinError(ctypes.get_last_error())
    try:
        entry=Entry();entry.size=ctypes.sizeof(entry);more=k.Process32FirstW(snapshot,ctypes.byref(entry))
        while more:
            if entry.name.casefold()==exe.name.casefold():raise RuntimeError('Close the existing TransWorld Surf window, then run this capture launcher.')
            more=k.Process32NextW(snapshot,ctypes.byref(entry))
    finally:k.CloseHandle(snapshot)
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d-%H%M%S-%f')
    base=root/'build/retail/runtime-probe';base.mkdir(exist_ok=True)
    directory=base/('white-water-watch-'+stamp)
    assert directory.resolve().parent==base.resolve() and not directory.exists()
    directory.mkdir();native=directory/'native';native.mkdir();draw_history=directory/'draw-history';draw_history.mkdir()
    env={key:value for key,value in os.environ.items()if not key.startswith(('TEMP_RECOMP_','XBE_','URBZ_','TRACY_'))}
    env.update(TEMP_RECOMP_ASSETS=str(disc),TEMP_RECOMP_SHADER_CACHE_DIR=str(root/'build/retail/shader-cache'),TEMP_RECOMP_QUEUED_GPU_WORK_MARKERS='1',TEMP_RECOMP_NATIVE_RECORD_DIR=str(native),TEMP_RECOMP_NATIVE_RECORD_SAVE='1')
    if args.draw_state_history:env['TEMP_RECOMP_DRAW_STATE_HISTORY_DIR']=str(draw_history)
    env.setdefault('TRANSWORLD_SURF_FPS','60')
    startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=3 if args.smoke_close or args.smoke_maximized else 1
    original_disc=(disc.stat().st_size,disc.stat().st_mtime_ns)
    started=time.time();status='watching';detected=None;observations=0;capture_errors=0;history=RecentFrames();failure=None
    k.QueryFullProcessImageNameW.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.LPWSTR,ctypes.POINTER(wintypes.DWORD)]
    k.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(wintypes.FILETIME)]*4
    u.PostMessageW.argtypes=[wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM]
    with (directory/'console.log').open('w',encoding='utf-8')as output:
        child=subprocess.Popen([str(exe)],cwd=exe.parent,env=env,stdout=output,stderr=subprocess.STDOUT,startupinfo=startup)
        def owned():
            if child.poll()is not None:return False
            handle=wintypes.HANDLE(int(child._handle));name=ctypes.create_unicode_buffer(32768);length=wintypes.DWORD(len(name))
            if not k.QueryFullProcessImageNameW(handle,0,name,ctypes.byref(length)):
                if child.poll()is not None:return False
                raise ctypes.WinError(ctypes.get_last_error())
            assert Path(name.value).resolve()==exe.resolve(),'Owned executable identity changed'
            times=[wintypes.FILETIME()for _ in range(4)]
            if not k.GetProcessTimes(handle,*[ctypes.byref(t)for t in times]):
                if child.poll()is not None:return False
                raise ctypes.WinError(ctypes.get_last_error())
            created=((times[0].dwHighDateTime<<32)|times[0].dwLowDateTime)/10000000-11644473600
            assert abs(created-started)<2,'Owned process creation changed'
            return True
        print('Play normally in the game window. Capture is automatic; no special button is needed.',flush=True)
        print('This observer watches for 20 minutes and leaves your game open.',flush=True)
        print('It also saves the last 10 seconds of observed images when you close the game.',flush=True)
        print('Capture folder:',directory,flush=True)
        (directory/'session.json').write_text(json.dumps(dict(pid=child.pid,exe_sha256=expected,started_wall=started,observer_deadline=started+1200,scripted_input=False,focus_requests=False,draw_history_enabled=args.draw_state_history),indent=2)+'\n')
        try:
            while owned()and time.time()-started<1200:
                age=time.time()-started
                if age<(4 if args.smoke_test or args.smoke_close else .5):time.sleep(.05);continue
                try:
                    picture,shot=windows_memory.capture_owned_window_preview(child.pid,max_width=640,max_pixels=4096*4096)
                    fraction,colour,water=white_fraction(picture)
                except (OSError,RuntimeError,ValueError):
                    capture_errors+=1;time.sleep(.03);continue
                observations+=1
                candidate=(age>=8 and fraction>=.08 and water>=.01 and not args.smoke_close)or args.smoke_test
                # Request first. Image encoding and logging must not delay arming.
                if candidate:
                    if not owned():status='game_exited_after_candidate';break
                    assert sha(exe)==expected
                    if args.draw_state_history:(draw_history/'capture.request').write_bytes(b'')
                    (native/'capture.request').write_bytes(b'')
                    trigger_perf=time.perf_counter()
                history.add(age,picture,fraction)
                with(directory/'observations.jsonl').open('a',encoding='utf-8')as log:
                    log.write(json.dumps(dict(elapsed_seconds=age,width=shot['width'],height=shot['height'],preview_width=shot['preview_width'],preview_height=shot['preview_height'],cpu_readback_bytes=shot['cpu_readback_bytes'],capture_ms=(shot['capture_end_perf']-shot['capture_start_perf'])*1000,white_fraction=fraction,gray_value=colour,water_fraction=water))+'\n')
                if args.smoke_close and observations>=3:
                    for window in windows_memory.owned_windows(child.pid):u.PostMessageW(window,0x10,0,0)
                    child.wait(timeout=15);continue
                if candidate:
                    detected=dict(elapsed_seconds=age,white_fraction=fraction,gray_value=colour,water_fraction=water,capture_ms=(shot['capture_end_perf']-shot['capture_start_perf'])*1000,analysis_and_request_ms=(trigger_perf-shot['capture_end_perf'])*1000,reason='smoke_test'if args.smoke_test else'solid_gray_candidate')
                    picture.save(directory/'detected.png')
                    print('Candidate seen; saving renderer data. Please keep the game open for a moment.',flush=True)
                    until=min(started+1200,time.time()+30)
                    while owned()and not(native/'result.json').exists()and time.time()<until:time.sleep(.05)
                    if (native/'result.json').exists():
                        report=json.loads((native/'result.json').read_bytes());status='candidate_saved'if report.get('complete')else'native_capture_failed'
                    else:status='native_capture_incomplete'
                    if owned():windows_memory.capture_owned_window(child.pid,directory/'after.bmp',max_pixels=4096*4096)
                    break
                time.sleep(.005)
            if status=='watching':status='game_exited_without_candidate'if child.poll()is not None else'observer_deadline_without_candidate'
        except Exception:
            status='observer_failed';failure=traceback.format_exc();(directory/'watch-error.txt').write_text(failure);raise
        finally:
            # A normal play session belongs to the player after launch.
            if args.smoke_test and owned():
                for window in windows_memory.owned_windows(child.pid):u.PostMessageW(window,0x10,0,0)
                child.wait(timeout=15)
            frames_saved=history.save(directory/'history')
            result=dict(status=status,pid=child.pid,exe_sha256=expected,binary_unchanged=sha(exe)==expected,original_disc_stat_unchanged=original_disc==(disc.stat().st_size,disc.stat().st_mtime_ns),observations=observations,history_frames_saved=frames_saved,capture_errors=capture_errors,detected=detected,error=failure,draw_history_enabled=args.draw_state_history,draw_history_directory=str(draw_history),draw_history_complete=json.loads((draw_history/'result.json').read_bytes()).get('complete',False)if(draw_history/'result.json').exists()else False,game_exit_code=child.poll(),game_left_running=child.poll()is None,scope='Owned normal-play window only. No inputs or focus requests;normal observer never closes game. Bounded JPEG window history is context;next native command frame still needs artifact verification. Sampling can miss brief flashes. Not gameFPS or proof of reproduction.')
            (directory/'watch-result.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Capture status:',status,flush=True)
    print('Saved in:',directory,flush=True)
    if status=='candidate_saved':print('The candidate and nearby renderer frame are ready to inspect.',flush=True)

if __name__=='__main__':
    try:main()
    except Exception as error:
        print('Capture stopped:',error,flush=True)
        raise
