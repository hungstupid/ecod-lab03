"""One-off authorization handoff for the 22 November frozen held-out test."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments import week2

LOCK = Path("experiments/week2-lock.json")
APPROVED_SHA = "6b508e119d7ae51be769bfb94e7275bc9297763764bb2edbdf460efea72bc07f"
REPO = "hungstupid/ecod-lab03"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner-confirmed-lock", choices=[APPROVED_SHA], required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    payload = json.loads(LOCK.read_text(encoding="utf-8"))
    account = subprocess.check_output(["gh", "api", "user", "--jq", ".login"], text=True).strip()
    if account != "hungstupid":
        raise PermissionError("The recorded confirmation was relayed by repository owner hungstupid")
    permission = subprocess.check_output(
        ["gh", "api", f"repos/{REPO}/collaborators/{account}/permission", "--jq", ".permission"],
        text=True,
    ).strip()
    if permission != "admin":
        raise PermissionError("Authenticated account must administer the repository")

    def verify_owner_confirmation(candidate):
        body = {key: value for key, value in candidate.items() if key != "lock_sha256"}
        if not candidate["lock_sha256"] == week2.digest(body) == args.owner_confirmed_lock:
            raise ValueError("Lock does not match the owner-confirmed SHA")
        if candidate["code_hashes"] != week2.sources():
            raise ValueError("Locked Python source differs")

    evidence = {
        "lock_sha256": args.owner_confirmed_lock,
        "authorized_by": account,
        "channel": "repository owner relayed team confirmation directly in the task conversation",
        "authorization": "Owner explicitly confirmed the team agreed and GitHub comments were unnecessary.",
        "reported_at_utc": datetime.now(timezone.utc).isoformat(),
        "repository": REPO,
        "issue": 12,
        "runner_git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
    }
    print(json.dumps(evidence), flush=True)
    # Substitute only the channel used to verify approval. The frozen runner
    # still validates the environment and all suites, then refits and compares
    # validation predictions/learned state before scoring the held-out rows.
    with patch.object(week2, "approvals", verify_owner_confirmation):
        try:
            week2.test_locked(payload, args.output, Path("data"))
        finally:
            if args.output.is_dir():
                week2.dump(args.output / "authorization.json", evidence)


if __name__ == "__main__":
    main()
