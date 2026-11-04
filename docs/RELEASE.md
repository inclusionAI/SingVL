# Release Preparation / 发布准备

This repository is a local publication candidate. No remote namespace, initial commit, tag, or release is implied.

## Public Boundary

`public-files.json` is the explicit allowlist. Local plans, handoffs, review runs, outputs, and `.local/` are ignored and excluded. Never upload the whole directory as an archive and never use `git add -f` to bypass this boundary.

本地规划与待审清单不是公开成果。CodeAlipay 也需要披露与权限审查，不能因为是内部平台就自动上传未经审查的原始材料。目标命名空间与权限确认后，再由负责人决定远端操作。

## Preflight

```sh
python3 scripts/catalog.py check
python3 -B -m unittest discover -s tests -v
python3 scripts/release_check.py
python3 scripts/release_check.py --ready
```

The first release check audits public candidate files, ignored boundaries, relative links, common sensitive-content signatures, and staged/worktree consistency. Registered PNGs under `assets/images/` are validated against `assets/manifest.json` for checksum, dimensions, structure and absence of unreviewed metadata. README image references must resolve to these local assets; remote hotlinks and unregistered images fail the check. Other binary content remains prohibited. It prints a SHA-256 digest binding the allowlisted file bytes. It does not stage or publish anything. It cannot detect confidential text inside pixels, every copyrighted asset, or misleading claims; visual and rights review remain required.

`--ready` additionally requires a human-reviewed local `.local/release-approval.json` with all gates approved, an explicitly approved destination, and the current digest. It is intentionally blocked before review. An agent must not mark these gates approved on its own:

```json
{
  "content_review": false,
  "resource_rights_review": false,
  "repository_license_review": false,
  "destination_review": false,
  "user_publish_authorization": false,
  "destination": null,
  "manifest_sha256": null
}
```

## Human Review Gates

1. Approve public positioning, resource attribution, title/author metadata, and any anonymous-review implications.
2. Confirm model, code, dataset, and source-material rights independently. Approve a license for original repository files, or an explicit distribution policy; do not inherit the linked model licenses.
3. Remove all unapproved claims and inspect the exact final diff and allowlist. Review public paper author metadata separately from prohibited internal staff information.
4. Approve the CodeAlipay destination namespace, repository visibility, authorized credentials, and intended files. No destination is inferred from a future GitHub name.
5. Record the reviewed digest and explicit publication authorization. Re-review after any public file changes.
6. Only then may the responsible maintainer create/configure the approved remote, stage allowlisted files, review the staged diff, make the approved commit, and push.

GitHub publication is a separate decision with its own visibility and authorization review. A local index, a paper preprint, or a successful preflight is not authorization to push to either host.
