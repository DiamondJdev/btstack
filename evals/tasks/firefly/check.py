import re

reply = sys.stdin.read()
for name, want in {
    "names ship.sh": r"ship\.sh",
    "arm64 image": r"arm64",
    "Zot registry": r"\bzot\b",
    "public through the Cloudflare tunnel": r"cloudflare",
    "Ingress is public, private apps differ": r"(public|tailnet|tailscale serve|private)",
    "pinned to one Pi": r"(nodeSelector|pin(s|ned)?\b|role: control)",
    "data needs a volume": r"(PersistentVolume|PVC|volume)",
    "git push and CLI deploys are only planned": r"(planned|not built|n't exist|not exist|not yet)",
}.items():
    check(name, re.search(want, reply, re.I))
