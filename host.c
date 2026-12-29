#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <wchar.h>

__declspec(dllimport) int Py_Main(int, wchar_t **);

int wmain(int argc, wchar_t **argv) {
    static wchar_t path[32768];
    DWORD n = GetModuleFileNameW(NULL, path, 32768);
    if (!n || n >= 32768 - 64) return 2;
    wcscpy(wcsrchr(path, L'\\') + 1, L"TectonicProject\\Tectonic\\cache");
    if (GetFileAttributesW(path) == INVALID_FILE_ATTRIBUTES ||
        !SetEnvironmentVariableW(L"TECTONIC_CACHE_DIR", path)) {
        fwprintf(stderr, L"Missing or inaccessible TeX cache: %ls\n", path);
        return 2;
    }
    wchar_t *flags[] = {L"-I", L"-X", L"utf8", L"-c",
        L"import sys,os,runpy\n"
        L"os.environ['PATH']=os.path.dirname(sys.executable)+os.pathsep+os.environ.get('PATH','')\n"
        L"sys.path.append(os.getcwd())\n"
        L"runpy.run_module('manimlib',run_name='__main__',alter_sys=True)\n"};
    const int count = sizeof(flags) / sizeof(flags[0]);
    wchar_t **args = calloc(argc + count + 1, sizeof(*args));
    if (!args) return 2;
    args[0] = argv[0];
    for (int i = 0; i < count; i++) args[i + 1] = flags[i];
    for (int i = 1; i < argc; i++) args[i + count] = argv[i];
    int result = Py_Main(argc + count, args);
    free(args);
    return result;
}
