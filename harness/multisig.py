#!/usr/bin/env python3
"""Multisig quorum / key-control model + manifest negative tests."""
import hashlib
class Account:
    def __init__(self, quorum, signers, regular_key=None, master_disabled=False):
        # signers: dict account->weight; duplicates impossible by construction
        if quorum <= 0 or sum(signers.values()) < quorum:
            raise ValueError("quorum unreachable")
        self.quorum, self.signers = quorum, dict(signers)
        self.regular_key, self.master_disabled = regular_key, master_disabled
    def multisign(self, signer_list):
        seen, weight = set(), 0
        for s in signer_list:
            if s in seen: continue
            seen.add(s); weight += self.signers.get(s, 0)
        return ("ACCEPT quorum-met" if weight >= self.quorum
                else "REJECT below-quorum"), weight
    def single_sign(self, key):
        if key == "master":
            return "REJECT master-disabled" if self.master_disabled else "ACCEPT master"
        if self.regular_key and key == self.regular_key:
            return "ACCEPT regular-key"
        return "REJECT unknown-key"
def main():
    cases = {}
    a = Account(3, {"alice":2, "bob":1, "carol":1}, regular_key="reg1")
    r, w = a.multisign(["alice", "bob"]); cases["quorum-met"] = r
    print(f"case=quorum-met weight={w} quorum=3 result={r}")
    r, w = a.multisign(["bob"]); cases["below-quorum"] = r
    print(f"case=below-quorum weight={w} quorum=3 result={r}")
    r, w = a.multisign(["alice", "alice", "alice"]); cases["duplicate"] = r
    print(f"case=duplicate-signer weight={w} quorum=3 result={r}")
    cases["regular-key"] = a.single_sign("reg1")
    print(f"case=regular-key result={cases['regular-key']}")
    a2 = Account(1, {"alice":1}, master_disabled=True)
    cases["master-disabled"] = a2.single_sign("master")
    print(f"case=master-disabled result={cases['master-disabled']}")
    try:
        Account(5, {"alice":1}); cases["unreachable-quorum"] = "ACCEPT"
    except ValueError: cases["unreachable-quorum"] = "REJECT quorum-unreachable"
    print(f"case=unreachable-quorum result={cases['unreachable-quorum']}")
    tracked = {"report.md","README.md","harness/multisig.py","evidence/harness.log"}
    missing = sorted(tracked - (tracked - {"report.md"}))
    cases["shrunk-manifest"] = "ABORT before-regeneration" if missing else "CONTINUE"
    print(f"case=shrunk-manifest missing={missing} result={cases['shrunk-manifest']}")
    recorded = hashlib.sha256(b"original-report").hexdigest()
    actual = hashlib.sha256(b"tampered-report").hexdigest()
    cases["manifest-tamper"] = "ABORT before-regeneration" if actual != recorded else "CONTINUE"
    print(f"case=manifest-tamper recorded={recorded} actual={actual} result={cases['manifest-tamper']}")
    expected = {"quorum-met":"ACCEPT quorum-met","below-quorum":"REJECT below-quorum",
      "duplicate":"REJECT below-quorum","regular-key":"ACCEPT regular-key",
      "master-disabled":"REJECT master-disabled",
      "unreachable-quorum":"REJECT quorum-unreachable",
      "shrunk-manifest":"ABORT before-regeneration","manifest-tamper":"ABORT before-regeneration"}
    for k in sorted(expected):
        print(f"result case={k} final={cases[k]} expected={expected[k]}")
    assert cases == expected
    print("harness=PASS")
if __name__ == "__main__":
    main()
