#!/usr/bin/env python3
"""Regenerate OCCA's runFunction.cpp_codegen with non-variadic casts.

On Apple arm64, calling a variadic function pointer pushes all arguments to
the stack, while a non-variadic one passes the first 8 in registers. JIT
kernels expect register passing, so we must cast f to a non-variadic
signature for each arity before calling.
"""
import sys

MAX_ARGS = 128

def emit(n):
    if n == 0:
        sig = "void(*)()"
        body = "    ((%s)f)();" % sig
    else:
        sig = "void(*)(" + ", ".join(["void*"] * n) + ")"
        args = ", ".join("args[%d]" % i for i in range(n))
        body = "    ((%s)f)(%s);" % (sig, args)
    return "  case %d:\n%s\n    break;\n" % (n, body)

def main():
    out = ["// -------------[ DO NOT EDIT ]-------------\n",
           "//  THIS IS AN AUTOMATICALLY GENERATED FILE\n",
           "//  EDIT: scripts/codegen/regen_runfunction.py\n",
           "// =========================================\n\n",
           "switch (argc) {\n"]
    for i in range(MAX_ARGS + 1):
        out.append(emit(i))
    out.append('  default:\n    OCCA_FORCE_ERROR("TOO MANY KERNEL ARGUMENTS REQUESTED");\n')
    out.append("}\n")
    sys.stdout.write("".join(out))

if __name__ == "__main__":
    main()
