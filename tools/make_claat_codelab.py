#!/usr/bin/env python3
"""Write codelab/qnx-8-apple-silicon-qemu.md: the Apple Silicon codelab in the metadata format used by
https://github.com/qnx/codelabs (see its markdown/markdown-template.md). The source stays docs/codelab-qnx-on-apple-silicon.md.

    python3 tools/make_claat_codelab.py
"""
import os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BLOB = "https://github.com/Siddhartha20242/siege-qnx/blob/main/"
src = open(os.path.join(ROOT, "docs", "codelab-qnx-on-apple-silicon.md")).read().split("\n")
title = src[0][2:].strip()
first = next(i for i, l in enumerate(src) if l.startswith("## "))
overview = "\n".join(src[1:first]).strip()
rest = "\n".join(src[first:])


def absolutize(text, base):
    def fix(m):
        t = m.group(2)
        if re.match(r"^(https?:|#|mailto:)", t):
            return m.group(0)
        return f"{m.group(1)}({BLOB}{os.path.normpath(os.path.join(base, t))})"
    return re.sub(r"(\[[^\]]*\])\(([^)]+)\)", fix, text)


meta = f"""id: qnx-8-apple-silicon-qemu
title: {title}
summary: Build, cross-compile and boot QNX 8.0 in QEMU on an M-series Mac with no paid software, using an Ubuntu VM and Rosetta.
categories: Getting Started
tags: beginner
platforms: QEMU, Apple Silicon Mac
published: 2026-11-21
featured: false
status: draft
authors: Siddhartha20242
feedback_link: https://github.com/Siddhartha20242/siege-qnx/issues
"""
body = f"{meta}\n# {title}\n\n## Overview\n\n{absolutize(overview, 'docs')}\n\n{absolutize(rest, 'docs')}\n"
out = os.path.join(ROOT, "codelab", "qnx-8-apple-silicon-qemu.md")
open(out, "w").write(body)
print("wrote", os.path.relpath(out, ROOT))
