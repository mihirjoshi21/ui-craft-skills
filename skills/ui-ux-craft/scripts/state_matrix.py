#!/usr/bin/env python3
"""Ten-state coverage matrix for every screen that loads or sends data.

  state_matrix.py src/ lib/
  state_matrix.py lib/ --require loading,error,empty   # exit 1 if any is missing
It looks for evidence of each state in the source. "?" means no evidence found:
open the file and confirm, because the state may live in a shared wrapper.
"""
import argparse
import json
import os
import re
import sys

import ui_lint

ASYNC = r"useQuery|useSWR|useMutation|useInfiniteQuery|\bfetch\(|axios\.|FutureBuilder|StreamBuilder|BlocBuilder|BlocConsumer|AsyncValue|ref\.watch|URLSession|\.task\s*\{|\bawait \w|collectAsState|viewModelScope"
UI = r"return\s*\(?\s*<[A-Za-z]|<template|<html|Widget build\(|var body:\s*some View|@Composable|\{#if|class=\""
STATES = [
    ("empty", r"\bisEmpty\b|\.length\s*===?\s*0|!\w+\.length|empty[\s_-]?state|EmptyState|no \w+ yet|ContentUnavailable"),
    ("loading", r"isLoading|isPending|loading|skeleton|shimmer|spinner|ProgressIndicator|ProgressView|connectionState|Suspense|aria-busy"),
    ("error", r"isError|hasError|\berror\b|onError|\.failure|catch\s*[({]|role=[\"']alert"),
    ("offline", r"offline|navigator\.onLine|connectivity|NWPathMonitor|ConnectivityManager|NetInfo|no internet"),
    ("slow", r"timeout|AbortSignal|isSlow|taking longer|still (loading|working)|effectiveType|uploadProgress|onProgress|percent"),
    ("no-results", r"no (results|matches|\w+ found)|NoResults|nothing (matches|found)|clear (all )?filters"),
    ("denied", r"permission|unauthori[sz]ed|forbidden|\b403\b|accessDenied|no access|isDenied"),
    ("expired", r"session (has )?expired|sessionExpired|\b401\b|refreshToken|signInAgain|token.?expired|reauth"),
    ("validation", r"aria-invalid|validator:|isInvalid|fieldErrors|errors\.\w+|errorText|user-invalid|setError\(|isError\s*="),
    ("success", r"onSuccess|isSuccess|toast|SnackBar|success|confirmation|\bSaved\b|receipt"),
]
FORM = r"<input|<textarea|<form|TextFormField|TextField|TextInput|SecureField"


def scan(paths):
    rows = []
    for p in ui_lint.collect(paths):
        if os.path.splitext(p)[1] in (".css", ".scss", ".less"):
            continue
        try:
            with open(p, encoding="utf-8") as h:
                t = h.read()
        except (UnicodeDecodeError, OSError):
            continue
        if not (re.search(ASYNC, t) and re.search(UI, t)):
            continue
        row = {name: bool(re.search(rx, t, re.I)) for name, rx in STATES}
        if not re.search(FORM, t):
            row["validation"] = None
        if not re.search(r"search|filter|query=", t, re.I):
            row["no-results"] = None
        rows.append((p, row))
    return rows


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("paths", nargs="+")
    a.add_argument("--require", default="", help="states that must have evidence on every screen")
    a.add_argument("--json", action="store_true")
    a = a.parse_args()
    names = [n for n, _ in STATES]
    need = [x.strip() for x in a.require.split(",") if x.strip()]
    if set(need) - set(names):
        print("error: unknown state. Use: " + ", ".join(names), file=sys.stderr)
        return 2
    rows = scan(a.paths)
    if a.json:
        print(json.dumps([dict(path=p, states=r) for p, r in rows], indent=2))
    elif not rows:
        print("No screens that load or send data were found.")
    else:
        print("yes = evidence found, ? = none found, - = not applicable\n")
        print("| screen | " + " | ".join(names) + " |\n|" + "---|" * (len(names) + 1))
        for p, r in rows:
            print("| %s | %s |" % (p, " | ".join("-" if r[n] is None else "yes" if r[n] else "?" for n in names)))
    miss = [(p, [n for n in need if r[n] is False]) for p, r in rows]
    miss = [(p, m) for p, m in miss if m]
    for p, m in miss:
        print("missing %s: %s" % (", ".join(m), p), file=sys.stderr)
    return 1 if miss else 0


if __name__ == "__main__":
    sys.exit(main())
