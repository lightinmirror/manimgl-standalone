#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <wchar.h>
#include "lab/version.h"

// Only the interpreter and its CRT have to exist before the ZIP importer starts.
static wchar_t root[32768], exe[32768], file[32768];
static int fail(const wchar_t *step) {
    fwprintf(stderr,L"ManimGL: %ls (Windows error %lu)\n",step,GetLastError());
    return 2;
}
static int core(int id, const wchar_t *name) {
    HRSRC r = FindResourceW(NULL, MAKEINTRESOURCEW(id), MAKEINTRESOURCEW(10));
    if (!r) return 0;
    DWORD size = SizeofResource(NULL,r), got = 0;
    void *bytes = LockResource(LoadResource(NULL,r));
    if (!bytes || !size) return 0;
    swprintf_s(file,32768,L"%ls\\%ls",root,name);
    HANDLE h = CreateFileW(file,GENERIC_READ,FILE_SHARE_READ,NULL,OPEN_EXISTING,0,NULL);
    if (h!=INVALID_HANDLE_VALUE) {
        void *buf = malloc(size);
        int ok = buf && GetFileSize(h,NULL)==size && ReadFile(h,buf,size,&got,NULL)
            && got==size && !memcmp(bytes,buf,size);
        free(buf); CloseHandle(h);
        if (ok) return 1;
    }
    wchar_t tmp[32768];
    swprintf_s(tmp,32768,L"%ls.%lu.part",file,GetCurrentProcessId());
    h = CreateFileW(tmp,GENERIC_WRITE,0,NULL,CREATE_ALWAYS,0,NULL);
    if (h==INVALID_HANDLE_VALUE) return 0;
    int ok = WriteFile(h,bytes,size,&got,NULL) && got==size;
    CloseHandle(h);
    if (ok && MoveFileExW(tmp,file,MOVEFILE_REPLACE_EXISTING)) return 1;
    DeleteFileW(tmp);
    return 0;
}
int wmain(int argc,wchar_t **argv) {
    if(argc==2 && !wcscmp(argv[1],L"--version")) {
        puts("ManimGL v1.7.2");
        return 0;
    }
    DWORD n=GetModuleFileNameW(NULL,exe,32768);
    if (!n || n>=32768) return fail(L"EXE path");
    n=GetEnvironmentVariableW(L"LOCALAPPDATA",root,32768);
    if (!n || n>32000) return fail(L"LOCALAPPDATA");
    wcscat_s(root,32768,L"\\ManimGL-" BUILD_ID);
    if (!CreateDirectoryW(root,NULL) && GetLastError()!=ERROR_ALREADY_EXISTS) return fail(root);
    swprintf_s(file,32768,L"%ls\\init.lock",root);
    HANDLE h=INVALID_HANDLE_VALUE;
    for(int i=0;i<600;i++){
        h=CreateFileW(file,GENERIC_WRITE,0,NULL,OPEN_ALWAYS,0,NULL);
        if(h!=INVALID_HANDLE_VALUE) break;
        if(GetLastError()!=ERROR_SHARING_VIOLATION) return fail(file);
        Sleep(100);
    }
    if(h==INVALID_HANDLE_VALUE) return fail(L"startup lock");
    if(!core(101,L"vcruntime140.dll") || !core(102,L"vcruntime140_1.dll") ||
       !core(103,L"python3.dll") || !core(104,L"python312.dll")) return fail(file);
    HMODULE py=LoadLibraryExW(file,NULL,LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR|LOAD_LIBRARY_SEARCH_SYSTEM32);
    CloseHandle(h);
    if(!py) return fail(file);
    void (*setpath)(const wchar_t*)=(void (*)(const wchar_t*))GetProcAddress(py,"Py_SetPath");
    int (*pymain)(int,wchar_t**)=(int (*)(int,wchar_t**))GetProcAddress(py,"Py_Main");
    if(!setpath || !pymain || !SetEnvironmentVariableW(L"MGL_ROOT",root)) return fail(L"CPython");
    setpath(exe);
    wchar_t *flags[]={L"-I",L"-S",L"-B",L"-X",L"utf8",L"-c",L"import mgl_boot"};
    int count=sizeof(flags)/sizeof(flags[0]);
    wchar_t **args=calloc(argc+count+1,sizeof(*args));
    if(!args) return 2;
    args[0]=exe;
    for(int i=0;i<count;i++) args[i+1]=flags[i];
    for(int i=1;i<argc;i++) args[i+count]=argv[i];
    int rc=pymain(argc+count,args);
    free(args);
    return rc;
}
