# Postfiatd multisig quorum and key-control assessment

Pinned postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
[source]/[modelled] labels.

## Inventory [source]

| Element | Evidence |
|---|---|
| Non-zero quorum creates/replaces, zero destroys list | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/SetSignerList.cpp#L52-L54 |
| Quorum + signer entries validated | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/SetSignerList.cpp#L107 |
| Quorum must be reachable by total signer weight | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/SetSignerList.cpp#L295 |
| Quorum <=0 or weight < quorum rejected | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/SetSignerList.cpp#L325 |

## Harness [modelled]

Quorum met, below quorum, duplicate signer counted once, regular
key, disabled master, unreachable quorum at setup, shrunk-manifest
abort, manifest-tamper abort, full digests.

## Findings

1. **MEDIUM** [modelled] Disabling master key without working
   signer list/regular key permanently locks account.
2. **LOW** [source] Reachable-quorum validation prevents creating
   an unsatisfiable signer list (SetSignerList.cpp#L325).
3. **LOW** [modelled] Duplicate signer entries must not double
   count weight; deduplication is security-critical.

Remediation: test signer rotation before disabling master, monitor
signer availability, document quorum recovery.

Claim index: inventory→permalinks, cases→evidence/harness.log,
digests→evidence/SHA256SUMS verified in CI before regeneration.
