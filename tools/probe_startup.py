"""Bounded startup observation of only the TransWorld Surf child launched here."""
from pathlib import Path
import argparse,ctypes,hashlib,json,os,re,shutil,subprocess,sys,time
from ctypes import wintypes
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'temp-recomp/tools'))
import windows_memory

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--seconds',type=int,default=15);p.add_argument('--cpu-sample',action='store_true',help='One bounded owned-process diagnostic sample;not FPS');p.add_argument('--gpu-capture',action='store_true',help='One existing F3 GPU capture in the owned window;not FPS');p.add_argument('--arm-frame-capture',action='store_true');p.add_argument('--frame-capture-name',default='gpu-capture');p.add_argument('--trace-commands',action='store_true',help='Bounded existing command diagnostics;not FPS');p.add_argument('--clean',action='store_true',help='No verbose/profiler/trace/GPU capture during frame-rate sampling');p.add_argument('--queued-gpu-markers',action='store_true',help='Select existing native queued GPU marker policy for a qualified comparison');p.add_argument('--native-record',action='store_true',help='Arm one native target-frame archive;caller creates its request after level loading');p.add_argument('--native-record-name',default='native-frame',help='Unused diagnostic child directory under runtime-probe');p.add_argument('--activate-owned-window',action='store_true',help='Show this owned diagnostic child normally at launch');p.add_argument('--pad-replay-name',help='Explicit existing bounded test-controller replay under runtime-probe;normal launches remain unchanged');p.add_argument('--memory-poll',choices=('reference','required'),help='Explicit owned CPU wait comparison only;normal launches retain the runtime default');p.add_argument('--frame-rate',choices=('30','60'),help='Owned Surf original/fastmode frame-rate selection');p.add_argument('--vertex-fetch',choices=('0','1'),help='Owned native GPU vertex conversion comparison');p.add_argument('--packed-vertex-rows',choices=('0','1'),help='Owned complete packed-row comparison');p.add_argument('--direct-indexed-layout',choices=('0','1'),help='Owned checked stack-layout comparison');p.add_argument('--descriptor-reuse',choices=('0','1'),help='Owned native SRV/sampler descriptor reuse comparison');p.add_argument('--compact-pixel-key',choices=('0','1'),help='Owned compact native pixel-shader lookup comparison');p.add_argument('--immutable-palette-hash',choices=('0','1'),help='Owned immutable palette signature comparison');p.add_argument('--poll-wait-fast',choices=('0','1'),help='Owned complete single-object wait allocation/clock comparison');p.add_argument('--native-image-reuse',choices=('0','1'),help='Owned native GPU image reuse comparison');p.add_argument('--palette-image-reuse',choices=('0','1'),help='Owned native paletted GPU image reuse comparison');p.add_argument('--texture-reuse-census',action='store_true',help='Existing source counters only;separate from clean timing');p.add_argument('--promote-bound-image',choices=('0','1'),help='Owned continuously bound GPU image promotion comparison');p.add_argument('--image-owner-fast',choices=('0','1'),help='Owned native image type/cache owner comparison');p.add_argument('--typed-vertex-conversion',choices=('0','1'),help='Hoist native CPU conversion format selection per attribute');p.add_argument('--borrow-conversion-indices',choices=('0','1'),help='Borrow stable prepared indices during synchronous CPU conversion');p.add_argument('--direct-small-handles',choices=('0','1'),help='Bounded primary slots for low kernel handles');p.add_argument('--array-packet-stack',choices=('0','1'),help='Bounded stack snapshot for source array packets');p.add_argument('--idle-queue-wait',choices=('0','1'),help='Compare structurally verified idle queue scheduling');p.add_argument('--completed-upload-reuse',choices=('0','1'),help='Owned completed upload storage reuse comparison');p.add_argument('--native-normal-float-loads',choices=('0','1'),help='Owned native normal float widening comparison');a=p.parse_args();assert a.palette_image_reuse!='1' or a.native_image_reuse=='1';assert a.packed_vertex_rows!='1' or a.vertex_fetch=='1';assert re.fullmatch(r'[a-z0-9-]{1,60}',a.native_record_name);assert re.fullmatch(r'[a-z0-9-]{1,60}',a.frame_capture_name);assert not a.arm_frame_capture or not(a.clean or a.gpu_capture);assert 5<=a.seconds<=180 and not(a.clean and(a.cpu_sample or a.gpu_capture or a.trace_commands or a.native_record or a.texture_reuse_census))
 work=ROOT/'build/retail/runtime-probe';assert not work.is_symlink() and not work.is_junction();work.mkdir(parents=True,exist_ok=True)
 exe=ROOT/'build/retail/Release/transworldsurf_retail.exe'
 image=ROOT/'ISO/TransWorld Surf (USA).iso'
 legacy_image=ROOT/image.name
 if not image.is_file() and legacy_image.is_file():
  image=legacy_image
 assert exe.is_file() and image.is_file()
 sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();binary=sha(exe);original=(image.stat().st_size,image.stat().st_mtime_ns)
 env={k:v for k,v in os.environ.items()if not k.startswith(('TEMP_RECOMP_','XBE_','URBZ_','TRACY_','TRANSWORLD_SURF_'))}
 env.update(TEMP_RECOMP_ASSETS=str(image),TEMP_RECOMP_SHADER_CACHE_DIR=str(ROOT/'build/retail/shader-cache'),TEMP_RECOMP_VERBOSE_LOG='1')
 replay=None
 if a.pad_replay_name:
  assert re.fullmatch(r'[a-z0-9-]{1,40}\.txt',a.pad_replay_name),'Invalid owned replay filename'
  path=work/a.pad_replay_name
  assert path.resolve().parent==work.resolve()and path.is_file()and not path.is_symlink()and not path.is_junction()and path.stat().st_size<=8192
  replay=dict(path=str(path.resolve()),sha256=sha(path),bytes=path.stat().st_size)
  env['TEMP_RECOMP_PAD_SCRIPT']=replay['path']
 if a.clean:env.pop('TEMP_RECOMP_VERBOSE_LOG',None)
 if a.queued_gpu_markers:env['TEMP_RECOMP_QUEUED_GPU_WORK_MARKERS']='1'
 if a.memory_poll:env['TEMP_RECOMP_NATIVE_MEMORY_POLL']=a.memory_poll
 if a.frame_rate:env['TRANSWORLD_SURF_FPS']=a.frame_rate
 if a.vertex_fetch is not None:env['TEMP_RECOMP_NATIVE_VERTEX_FETCH']=a.vertex_fetch
 if a.packed_vertex_rows is not None:env['TEMP_RECOMP_PACKED_VERTEX_ROWS']=a.packed_vertex_rows
 if a.direct_indexed_layout is not None:env['TEMP_RECOMP_DIRECT_INDEXED_LAYOUT']=a.direct_indexed_layout
 if a.compact_pixel_key is not None:env['TEMP_RECOMP_COMPACT_PIXEL_KEY']=a.compact_pixel_key
 if a.immutable_palette_hash is not None:env['TEMP_RECOMP_IMMUTABLE_PALETTE_HASH']=a.immutable_palette_hash
 if a.poll_wait_fast is not None:env['TEMP_RECOMP_POLL_WAIT_FAST']=a.poll_wait_fast
 if a.image_owner_fast is not None:env['TEMP_RECOMP_IMAGE_OWNER_FAST']=a.image_owner_fast
 if a.typed_vertex_conversion is not None:env['TEMP_RECOMP_TYPED_VERTEX_CONVERSION']=a.typed_vertex_conversion
 if a.borrow_conversion_indices is not None:env['TEMP_RECOMP_BORROW_CONVERSION_INDICES']=a.borrow_conversion_indices
 if a.direct_small_handles is not None:env['TEMP_RECOMP_DIRECT_SMALL_HANDLES']=a.direct_small_handles
 if a.array_packet_stack is not None:env['TEMP_RECOMP_ARRAY_PACKET_STACK']=a.array_packet_stack
 if a.idle_queue_wait is not None:env['TEMP_RECOMP_IDLE_QUEUE_WAIT']=a.idle_queue_wait
 if a.completed_upload_reuse is not None:env['TEMP_RECOMP_COMPLETED_UPLOAD_REUSE']=a.completed_upload_reuse
 if a.native_normal_float_loads is not None:env['TEMP_RECOMP_NATIVE_NORMAL_FLOAT_LOADS']=a.native_normal_float_loads
 if a.native_image_reuse is not None:env['TEMP_RECOMP_NATIVE_IMAGE_REUSE']=a.native_image_reuse
 if a.promote_bound_image is not None:env['TEMP_RECOMP_PROMOTE_BOUND_IMAGE']=a.promote_bound_image
 if a.palette_image_reuse is not None:env['TEMP_RECOMP_NATIVE_PALETTE_IMAGE_REUSE']=a.palette_image_reuse
 if a.texture_reuse_census:env['TEMP_RECOMP_TRACE_TEXTURE_REUSE']='1'
 if a.descriptor_reuse is not None:
  env['TEMP_RECOMP_SRV_REUSE']=a.descriptor_reuse;env['TEMP_RECOMP_SAMPLER_TABLE_REUSE']=a.descriptor_reuse
 if a.gpu_capture:env['XBE_CAPTURE_DIR']=str(work/'gpu-capture')
 if a.arm_frame_capture:
  capture=work/a.frame_capture_name;assert capture.resolve().parent==work.resolve()and not capture.exists()and not capture.is_symlink()and not capture.is_junction();capture.mkdir();env['XBE_CAPTURE_DIR']=str(capture);env['TEMP_RECOMP_CAPTURE_NATIVE_VALUES']='1'
 if a.trace_commands:env['TEMP_RECOMP_TRACE_COMMANDS']='1'
 if a.native_record:
  directory=work/a.native_record_name;assert directory.resolve().parent==work.resolve() and not directory.is_symlink() and not directory.is_junction() and not directory.exists();directory.mkdir();env['TEMP_RECOMP_NATIVE_RECORD_DIR']=str(directory);env['TEMP_RECOMP_NATIVE_RECORD_SAVE']='1'
 ctypes.windll.kernel32.SetErrorMode(0x0001|0x0002|0x8000)
 startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=1 if a.activate_owned_window else 4
 user=ctypes.WinDLL('user32',use_last_error=True);user.PostMessageW.argtypes=[wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM]
 start=time.perf_counter();forced=False;samples=[];shots=[];cpu_samples=[];gpu_requests=[];requested=False
 with(work/'console.log').open('w')as output:
  process=subprocess.Popen([str(exe),'--instance','7'],cwd=exe.parent,env=env,stdout=output,stderr=subprocess.STDOUT,startupinfo=startup)
  (work/'live.json').write_text(json.dumps(dict(pid=process.pid,started_wall=time.time(),deadline_wall=time.time()+a.seconds,exe_sha256=binary,test_pad_replay=replay,test_vertex_policy=dict(native_fetch=a.vertex_fetch,packed_rows=a.packed_vertex_rows,direct_layout=a.direct_indexed_layout),test_descriptor_reuse=a.descriptor_reuse,test_pixel_key=a.compact_pixel_key,test_palette_hash=a.immutable_palette_hash,test_poll_wait_fast=a.poll_wait_fast,test_image_policy=dict(native_reuse=a.native_image_reuse,palette_reuse=a.palette_image_reuse,census=a.texture_reuse_census),test_bound_image_promotion=a.promote_bound_image,test_image_owner_fast=a.image_owner_fast,test_typed_vertex_conversion=a.typed_vertex_conversion,test_borrow_conversion_indices=a.borrow_conversion_indices,test_direct_small_handles=a.direct_small_handles,test_array_packet_stack=a.array_packet_stack,test_idle_queue_wait=a.idle_queue_wait,test_completed_upload_reuse=a.completed_upload_reuse,test_native_normal_float_loads=a.native_normal_float_loads))+'\n');print('Owned TransWorld Surf startup PID',process.pid,flush=True)
  try:
   captured=False
   while process.poll()is None and time.perf_counter()-start<a.seconds:
    if not captured and time.perf_counter()-start>=4:
     captured=True
     try:samples.append(windows_memory.process_counters(int(process._handle)))
     except Exception as e:samples.append(dict(error=str(e)))
     try:shots.append(windows_memory.capture_owned_window(process.pid,work/'startup.bmp'))
     except Exception as e:shots.append(dict(error=str(e)))
     if a.gpu_capture:
      for hwnd in windows_memory.owned_windows(process.pid):
       posted=bool(user.PostMessageW(hwnd,0x100,0x72,0))
       user.PostMessageW(hwnd,0x101,0x72,1<<31)
       gpu_requests.append(dict(hwnd=hwnd,posted=posted,elapsed_seconds=time.perf_counter()-start))
     if a.cpu_sample:
      import windows_cpu_sampler
      target=work/'cpu-sample.json'
      for prior in (target,target.with_suffix('.raw.zip')):
       assert prior.resolve().parent==work.resolve() and not prior.is_symlink()
       prior.unlink(missing_ok=True)
      report=windows_cpu_sampler.capture(process.pid,3,0,8,expected_exe=exe,expected_sha256=binary,priority_thread_names=('source presentation','vertical blank','render','GPU completion'))
      windows_cpu_sampler.write_report(target,report)
      cpu_samples.append(dict(path=str(target),errors=report['errors'],scope='Owned process only,brief suspension per sample;diagnostic,not FPS.'))
    time.sleep(.2)
  finally:
   if process.poll()is None:
    requested=True
    for hwnd in windows_memory.owned_windows(process.pid):user.PostMessageW(hwnd,0x10,0,0)
    try:process.wait(timeout=12)
    except subprocess.TimeoutExpired:forced=True;process.terminate();process.wait(timeout=10)
 log=exe.parent/'logs/transworldsurf-retail-7.log'
 if log.exists():shutil.copyfile(log,work/'runtime.log')
 text=log.read_text(errors='replace')if log.exists()else''
 result=dict(pid=process.pid,exe_sha256=binary,exit_code=process.returncode,elapsed_seconds=time.perf_counter()-start,requested_seconds=a.seconds,requested_close=requested,forced_close=forced,memory_samples=samples,captures=shots,cpu_samples=cpu_samples,gpu_capture_requests=gpu_requests,test_pad_replay=replay,test_pad_replay_unchanged=replay is None or sha(Path(replay['path']))==replay['sha256'],binary_unchanged=sha(exe)==binary,original_image_stat_unchanged=original==(image.stat().st_size,image.stat().st_mtime_ns),test_vertex_policy=dict(native_fetch=a.vertex_fetch,packed_rows=a.packed_vertex_rows,direct_layout=a.direct_indexed_layout),test_descriptor_reuse=a.descriptor_reuse,test_pixel_key=a.compact_pixel_key,test_palette_hash=a.immutable_palette_hash,test_poll_wait_fast=a.poll_wait_fast,test_image_policy=dict(native_reuse=a.native_image_reuse,palette_reuse=a.palette_image_reuse,census=a.texture_reuse_census),test_bound_image_promotion=a.promote_bound_image,test_image_owner_fast=a.image_owner_fast,test_typed_vertex_conversion=a.typed_vertex_conversion,test_borrow_conversion_indices=a.borrow_conversion_indices,test_direct_small_handles=a.direct_small_handles,test_array_packet_stack=a.array_packet_stack,test_idle_queue_wait=a.idle_queue_wait,test_completed_upload_reuse=a.completed_upload_reuse,test_native_normal_float_loads=a.native_normal_float_loads,scope='Only the owned child was observed/closed;ISO stat preservation and read-only disc access,not a full ISO hash or boot/gameplay proof.',errors=[s for s in text.splitlines()if any(x in s.lower()for x in ('error','exception','trap','unknown','unimplemented','missing','fault'))])
 (work/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
