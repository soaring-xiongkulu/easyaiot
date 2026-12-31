// Compatibility shims so binaries cross-built with a newer glibc toolchain can
// run on board root filesystems that still ship glibc 2.35 (no C23 strtol/sscanf
// and no arc4random).
extern "C" {
long int glibc_legacy_strtol(const char* nptr, char** endptr, int base) __asm__("strtol");
unsigned long int glibc_legacy_strtoul(const char* nptr, char** endptr, int base)
    __asm__("strtoul");
long long int glibc_legacy_strtoll(const char* nptr, char** endptr, int base)
    __asm__("strtoll");
unsigned long long int glibc_legacy_strtoull(const char* nptr, char** endptr, int base)
    __asm__("strtoull");
int glibc_legacy_vsscanf(const char* str, const char* format, __builtin_va_list ap)
    __asm__("vsscanf");
long int glibc_legacy_syscall(long number, ...) __asm__("syscall");

long int __isoc23_strtol(const char* nptr, char** endptr, int base) {
    return glibc_legacy_strtol(nptr, endptr, base);
}

unsigned long int __isoc23_strtoul(const char* nptr, char** endptr, int base) {
    return glibc_legacy_strtoul(nptr, endptr, base);
}

long long int __isoc23_strtoll(const char* nptr, char** endptr, int base) {
    return glibc_legacy_strtoll(nptr, endptr, base);
}

unsigned long long int __isoc23_strtoull(const char* nptr, char** endptr, int base) {
    return glibc_legacy_strtoull(nptr, endptr, base);
}

int __isoc23_sscanf(const char* str, const char* format, ...) {
    __builtin_va_list ap;
    __builtin_va_start(ap, format);
    const int result = glibc_legacy_vsscanf(str, format, ap);
    __builtin_va_end(ap);
    return result;
}

// aarch64 Linux SYS_getrandom == 278; available since Linux 3.17.
unsigned int arc4random(void) {
    unsigned int value = 0;
    const long number = 278;
    if (glibc_legacy_syscall(number, &value, sizeof(value), 0) !=
        static_cast<long>(sizeof(value))) {
        value = 0x9e3779b9u;
    }
    return value;
}

// Newer glibc versions bump libm symbol versions; use the aarch64 fsqrt
// instruction directly so boards with older libm can resolve it.
float sqrtf(float x) {
    float result = 0.0F;
    __asm__("fsqrt %s0, %s1" : "=w"(result) : "w"(x));
    return result;
}
}
