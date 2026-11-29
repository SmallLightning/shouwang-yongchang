// Windows process loopback. The target is the Dora PID just created by run.ps1.
#define NOMINMAX
#define NTDDI_VERSION 0x0A00000A
#include <windows.h>
#include <audioclient.h>
#include <audioclientactivationparams.h>
#include <mmdeviceapi.h>
#include <wrl.h>
#include <cstdio>
#include <vector>
#include <algorithm>
using namespace Microsoft::WRL;
static void check(HRESULT v){if(FAILED(v))throw v;}
class Ready final : public RuntimeClass<RuntimeClassFlags<ClassicCom>,IActivateAudioInterfaceCompletionHandler,FtmBase>{
public:
 HANDLE event=CreateEvent(nullptr,FALSE,FALSE,nullptr);
 HRESULT status=E_PENDING;
 ComPtr<IAudioClient> client;
 ~Ready(){CloseHandle(event);}
 STDMETHOD(ActivateCompleted)(IActivateAudioInterfaceAsyncOperation* op) override {
  ComPtr<IUnknown> value;HRESULT activated=E_FAIL;
  status=op->GetActivateResult(&activated,&value);
  if(SUCCEEDED(status))status=activated;
  if(SUCCEEDED(status)) status=value.As(&client);
  SetEvent(event);return S_OK;
 }
};
int wmain(int argc,wchar_t** argv){
 if(argc!=4)return 2;
 FILE* pcm=nullptr;FILE* meta=nullptr;
 auto game=OpenProcess(SYNCHRONIZE,FALSE,_wtoi(argv[1]));
 if(!game)return 3;
 try{
  check(CoInitializeEx(nullptr,COINIT_MULTITHREADED));
  AUDIOCLIENT_ACTIVATION_PARAMS settings{};
  settings.ActivationType=AUDIOCLIENT_ACTIVATION_TYPE_PROCESS_LOOPBACK;
  settings.ProcessLoopbackParams.TargetProcessId=_wtoi(argv[1]);
  settings.ProcessLoopbackParams.ProcessLoopbackMode=PROCESS_LOOPBACK_MODE_INCLUDE_TARGET_PROCESS_TREE;
  PROPVARIANT variant{};variant.vt=VT_BLOB;variant.blob.cbSize=sizeof(settings);variant.blob.pBlobData=(BYTE*)&settings;
  auto ready=Make<Ready>();ComPtr<IActivateAudioInterfaceAsyncOperation> op;
  check(ActivateAudioInterfaceAsync(VIRTUAL_AUDIO_DEVICE_PROCESS_LOOPBACK,__uuidof(IAudioClient),&variant,ready.Get(),&op));
  if(WaitForSingleObject(ready->event,6000)!=WAIT_OBJECT_0)return 4;
  check(ready->status);auto client=ready->client;
  WAVEFORMATEX fmt{WAVE_FORMAT_PCM,2,48000,192000,4,16,0};
  check(client->Initialize(AUDCLNT_SHAREMODE_SHARED,AUDCLNT_STREAMFLAGS_LOOPBACK,200000,0,&fmt,nullptr));
  ComPtr<IAudioCaptureClient> capture;check(client->GetService(IID_PPV_ARGS(&capture)));
  _wfopen_s(&pcm,argv[2],L"wb");_wfopen_s(&meta,argv[3],L"w");if(!pcm||!meta)return 5;
  LARGE_INTEGER freq,count;QueryPerformanceFrequency(&freq);QueryPerformanceCounter(&count);
  FILETIME utc;GetSystemTimePreciseAsFileTime(&utc);ULARGE_INTEGER stamp;stamp.LowPart=utc.dwLowDateTime;stamp.HighPart=utc.dwHighDateTime;
  auto origin=(UINT64)((long double)count.QuadPart*10000000/freq.QuadPart);
  fprintf(meta,"filetime_100ns,%llu\n",stamp.QuadPart);fflush(meta);
  check(client->Start());UINT64 written=0;std::vector<BYTE> zeros(48000*4);
  while(WaitForSingleObject(game,5)==WAIT_TIMEOUT){
   UINT32 size;check(capture->GetNextPacketSize(&size));
   while(size){
    BYTE* data;UINT32 frames;DWORD flags;UINT64 pos,qpc;
    check(capture->GetBuffer(&data,&frames,&flags,&pos,&qpc));
    UINT64 at=qpc>origin?(qpc-origin)*48000/10000000:0;
    if(flags&AUDCLNT_BUFFERFLAGS_TIMESTAMP_ERROR)at=written;
    while(at>written){size_t n=(size_t)std::min<UINT64>(48000,at-written);fwrite(zeros.data(),4,n,pcm);written+=n;}
    auto skip=(UINT32)std::min<UINT64>(frames,written-at);
    if(skip<frames){fwrite((flags&AUDCLNT_BUFFERFLAGS_SILENT)?zeros.data():data+4*skip,4,frames-skip,pcm);written+=frames-skip;}
    check(capture->ReleaseBuffer(frames));check(capture->GetNextPacketSize(&size));
   }
  }
  client->Stop();fprintf(meta,"frames,%llu\n",written);fclose(meta);fclose(pcm);CloseHandle(game);return 0;
 }catch(HRESULT hr){fwprintf(stderr,L"Process loopback HRESULT %08X\n",(unsigned)hr);return 1;}
}