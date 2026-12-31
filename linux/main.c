#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <unistd.h>
#include <wchar.h>
__asm__(".pushsection .rodata\npy_start: .incbin "
        "\"libpython.so\"\npy_end:\n.popsection");
extern const unsigned char py_start[], py_end[];
static const char boot[] =
#include "boot.inc"
    ;
int main(int argc, char **argv) {
  int fd = memfd_create("ManimGL-CPython", MFD_CLOEXEC);
  if (fd < 0) {
    perror("memfd_create");
    return 1;
  }
  size_t size = (size_t)(py_end - py_start);
  if (write(fd, py_start, size) != (ssize_t)size) {
    perror("libpython");
    return 1;
  }
  char file[64];
  snprintf(file, sizeof file, "/proc/self/fd/%d", fd);
  void *lib = dlopen(file, RTLD_NOW | RTLD_GLOBAL);
  if (!lib) {
    fprintf(stderr, "%s\n", dlerror());
    return 1;
  }
  void (*setpath)(const wchar_t *) = dlsym(lib, "Py_SetPath");
  int (*run)(int, char **) = dlsym(lib, "Py_BytesMain");
  if (!setpath || !run)
    return 2;
  setpath(L"/proc/self/exe");
  char **args = calloc(argc + 5, sizeof *args);
  if (!args)
    return 2;
  args[0] = argv[0];
  args[1] = "-IBS";
  args[2] = "-c";
  args[3] = (char *)boot;
  for (int i = 1; i < argc; i++)
    args[i + 3] = argv[i];
  return run(argc + 3, args);
}
