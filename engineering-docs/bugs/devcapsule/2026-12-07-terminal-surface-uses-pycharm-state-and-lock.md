---
status: closed
severity: untriaged
target: 0.3.1
owner: maintenance
opened: 2026-12-07
closed: 2026-12-08
requirements: [R-PRODUCT-001]
---

# A terminal launch mounts PyCharm's state directories and is refused by PyCharm's configuration lock

## Symptom

Reported by the owner on 2026-12-07. With PyCharm running in one capsule of
this checkout, a second launch of the same checkout with the terminal surface
is refused:

```text
$ devcapsule project --path . run --ide xfce4-terminal
...
PycharmRunError: PyCharm config directory appears to be locked:
  /home/costin/.local/share/devcapsule/projects/by-path/fe326e03c822-devcapsule/components/pycharm/config/.lock
```

The launch selected no PyCharm. It also ended in a Python traceback and not
in a command-line error.

Expected: a terminal launch does not read PyCharm's lock and does not mount
PyCharm's directories. The message itself says the lock exists because "One
IDE configuration directory can only be used by one live PyCharm process at
a time", and the terminal is not one.

## Cause

`build_run_config` in `devcapsule-src/devcapsule/launch/pycharm/_launcher.py`
decided whether a surface takes its state from the runtime plan by asking
whether the caller passed any state mounts:

```python
plan_driven_surface = bool(options.interactive_state_mounts)
```

`_run` in `commands/project.py` passes the plan's slot mounts for every
surface but PyCharm. The terminal declares `"state_slots": []` in
`components/xfce_terminal.py`, so its mounts are empty and the launcher took
it for PyCharm: it resolved PyCharm's configuration, plugin, system, log and
cache directories, checked the configuration lock, and would have mounted all
five into the terminal's capsule. Without a running PyCharm the launch
succeeds, with those mounts, which is why the release's tests did not show
it.

## Fix, on `ws-maintenance/rootless-nested-user`

- A surface is plan-driven when it has state mounts, or when the plan's
  component is not `pycharm`.
- `_surface_state_mount_args` returns no mounts for a plan-driven surface
  without slots, and the storage summary takes the plan-driven form for it.
- New unit test
  `test_a_surface_without_state_slots_ignores_the_pycharm_lock_and_mounts_no_pycharm_state`
  in `tests/unit/devcapsule/launch/pycharm/test_launcher.py`. Without the
  fix it fails with the owner's error; with it, the 290 launcher and runtime
  unit tests pass.

The fix is its own commit on the branch of the rootless fix, because the
owner's host test of that fix needed it. The two are independent.

The owner launched the terminal beside the running PyCharm with an
executable that carries the fix, on 2026-12-07, and the launch succeeded.

## Not addressed

- The traceback. `PycharmRunError` reaches the top of the command
  uncaught on this path.
- Whether two capsules of one checkout may otherwise run together: the
  shared home and agent state directories were not examined.

## Verification target and close criteria

1. With PyCharm running in a capsule of a checkout,
   `project run --ide xfce4-terminal` on the same checkout launches.
2. The terminal capsule has no `/ide-config` or `/ide-plugins` mount.
3. A PyCharm launch against a locked configuration directory is still
   refused.

## Closed, 2026-12-08

Closed at the owner's direction, after the owner's launches with the
published `v0.3.1-rc7` executable (`702dc6a2`). The owner had launched
`--ide xfce4-terminal` beside a running PyCharm capsule with the spike build
of the same change on 2026-12-07. A terminal launch of the RC7 bytes beside
PyCharm was not itemized in the owner's report. `severity` was never rated.
