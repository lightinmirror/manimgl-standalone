// Optional in-process H.264 sink. No FFmpeg subprocess on this path.
#include <windows.h>
#include <mfapi.h>
#include <mfidl.h>
#include <mfreadwrite.h>
#include <wrl/client.h>
#include <new>
using Microsoft::WRL::ComPtr;
#define TRY(call) do { HRESULT hr_=(call); if(FAILED(hr_)) return hr_; } while(0)
struct Sink {
    ComPtr<IMFSinkWriter> writer;
    DWORD stream=0,w=0,h=0,fps=0;
    LONGLONG frame=0;
    bool com=false,mf=false;
    ~Sink(){writer.Reset(); if(mf) MFShutdown(); if(com) CoUninitialize();}
    HRESULT type(IMFMediaType* t, const GUID& sub){
        TRY(t->SetGUID(MF_MT_MAJOR_TYPE,MFMediaType_Video));
        TRY(t->SetGUID(MF_MT_SUBTYPE,sub));
        TRY(t->SetUINT32(MF_MT_INTERLACE_MODE,MFVideoInterlace_Progressive));
        TRY(MFSetAttributeSize(t,MF_MT_FRAME_SIZE,w,h));
        TRY(MFSetAttributeRatio(t,MF_MT_FRAME_RATE,fps,1000));
        return MFSetAttributeRatio(t,MF_MT_PIXEL_ASPECT_RATIO,1,1);
    }
    HRESULT start(const wchar_t* path){
        HRESULT status=CoInitializeEx(nullptr,COINIT_MULTITHREADED);
        if(status!=RPC_E_CHANGED_MODE) { TRY(status); com=true; }
        TRY(MFStartup(MF_VERSION)); mf=true;
        ComPtr<IMFAttributes> attr;
        TRY(MFCreateAttributes(&attr,1));
        TRY(attr->SetUINT32(MF_SINK_WRITER_DISABLE_THROTTLING,TRUE));
        TRY(MFCreateSinkWriterFromURL(path,nullptr,attr.Get(),&writer));
        ComPtr<IMFMediaType> output,input;
        TRY(MFCreateMediaType(&output)); TRY(type(output.Get(),MFVideoFormat_H264));
        TRY(output->SetUINT32(MF_MT_AVG_BITRATE,max(4000000u,w*h*5)));
        TRY(writer->AddStream(output.Get(),&stream));
        TRY(MFCreateMediaType(&input)); TRY(type(input.Get(),MFVideoFormat_RGB32));
        TRY(input->SetUINT32(MF_MT_DEFAULT_STRIDE,w*4));
        TRY(writer->SetInputMediaType(stream,input.Get(),nullptr));
        return writer->BeginWriting();
    }
};
#define API extern "C" __declspec(dllexport) HRESULT
API mgl_open(const wchar_t* path,DWORD w,DWORD h,DWORD fps,Sink** result){
    if(!result || !path || !w || !h || !fps || w>16384 || h>16384) return E_INVALIDARG;
    Sink* s=new(std::nothrow) Sink;
    if(!s)return E_OUTOFMEMORY;
    s->w=w; s->h=h; s->fps=fps;
    HRESULT status=s->start(path);
    if(FAILED(status))delete s; else *result=s;
    return status;
}
API mgl_write(Sink* s,const DWORD* rgba,DWORD bytes){
    if(!s || !rgba || bytes!=s->w*s->h*4) return E_INVALIDARG;
    ComPtr<IMFMediaBuffer> buf;
    TRY(MFCreateMemoryBuffer(bytes,&buf));
    BYTE* data;
    TRY(buf->Lock(&data,nullptr,nullptr));
    DWORD* dst=(DWORD*)data;
    for(DWORD y=0;y<s->h;y++){
        auto row=rgba+(s->h-1-y)*s->w;
        for(DWORD x=0;x<s->w;x++){
            DWORD c=row[x];
            *dst++=(c&0xff00ff00u)|((c>>16)&255u)|((c&255u)<<16);
        }
    }
    TRY(buf->Unlock()); TRY(buf->SetCurrentLength(bytes));
    ComPtr<IMFSample> sample;
    TRY(MFCreateSample(&sample)); TRY(sample->AddBuffer(buf.Get()));
    auto tick=[s](LONGLONG n){return n*10000000000LL/s->fps;};
    TRY(sample->SetSampleTime(tick(s->frame)));
    TRY(sample->SetSampleDuration(tick(s->frame+1)-tick(s->frame)));
    TRY(s->writer->WriteSample(s->stream,sample.Get()));
    s->frame++;
    return S_OK;
}
API mgl_close(Sink* s){
    if(!s)return E_INVALIDARG;
    HRESULT hr=s->writer->Finalize(); delete s; return hr;
}
