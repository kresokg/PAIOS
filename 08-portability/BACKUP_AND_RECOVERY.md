# Backup and recovery

**PAIOS v1.1 | Documentation guide**

## Backup policy
Aim for three copies, on at least two storage types, with one offline or off-site where feasible. Protect confidential backups with encryption and access controls; keep recovery keys separately. Git is useful history, not protection for every untracked file or all remote failure modes.

Include PAIOS, project source, STATUS.md, decisions, reusable library and approved knowledge. Exclude regenerable caches; separately plan database-consistent exports and secret recovery. Make backups before upgrades and migrations and at a frequency appropriate to the work you can afford to lose.

## Manual backup
1. Stop or quiesce applications writing data; use supported database export tools.
2. Create a dated archive of selected folders using a trusted archive utility; do not put the archive inside the source folder.
3. Store on a separate approved device/location. Verify archive integrity and inspect a sample file.
4. Record date, scope, location, encryption and next restore test in a private inventory.

## Restore
Restore into a new staging folder, never over the only working copy. Verify file inventory, integrity, repository status, relative links and application smoke tests. Compare to current work, merge needed differences, reconfigure secrets through approved mechanisms, then switch the working location deliberately. If a sync incident caused loss, pause sync before recovery to avoid propagation. Do not delete the damaged copy until recovery is verified.

## Recovery drill
At least periodically restore a small project on a different device and ask an agent to resume from STATUS.md. Record the date, files recovered, tests and remaining gaps. Set your own acceptable recovery point and recovery time goals; no automatic backups are installed by PAIOS.
