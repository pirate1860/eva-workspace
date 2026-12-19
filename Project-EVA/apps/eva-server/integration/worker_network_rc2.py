"""Linux worker network denial using libseccomp; not a complete sandbox."""
import ctypes,ctypes.util,errno,sys
def deny_network():
    if sys.platform!="linux":raise RuntimeError("Linux required")
    path=ctypes.util.find_library("seccomp")
    if not path:raise RuntimeError("libseccomp unavailable")
    lib=ctypes.CDLL(path,use_errno=True)
    lib.seccomp_init.argtypes=[ctypes.c_uint32];lib.seccomp_init.restype=ctypes.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes=[ctypes.c_char_p];lib.seccomp_syscall_resolve_name.restype=ctypes.c_int
    lib.seccomp_rule_add.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint]
    lib.seccomp_rule_add.restype=ctypes.c_int
    lib.seccomp_load.argtypes=[ctypes.c_void_p];lib.seccomp_load.restype=ctypes.c_int
    lib.seccomp_release.argtypes=[ctypes.c_void_p]
    ctx=lib.seccomp_init(0x7fff0000)
    if not ctx:raise RuntimeError("seccomp init failed")
    try:
        for name in ("socket","socketpair","connect","bind","listen","accept","accept4","sendto","sendmsg","sendmmsg","recvfrom","recvmsg","recvmmsg","socketcall","io_uring_setup","io_uring_enter","io_uring_register"):
            nr=lib.seccomp_syscall_resolve_name(name.encode("ascii"))
            if nr<0:continue
            if lib.seccomp_rule_add(ctx,0x00050000|errno.EPERM,nr,0)!=0:raise RuntimeError("seccomp rule failed: "+name)
        if lib.seccomp_load(ctx)!=0:raise RuntimeError("seccomp load failed")
    finally:lib.seccomp_release(ctx)
