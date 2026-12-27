# Preserve the supported 12-player baseline

Use the real extracted assets root and active PC menu. Close the game. Native RPF read OFF for the extracted workflow. The CLI validates archive structure, character registrations, count consistency and the known frontend fingerprint, not live gameplay. Back up saves separately.

PowerShell:

```powershell
$root = "$env:USERPROFILE\Desktop\TableTennis"
$flash = "$root\assets\resource\flash\flash.rpf"
python roster_baseline.py backup "$root" --flash "$flash" --output "$env:USERPROFILE\Desktop\Pong12-Good"
```

This creates a new directory, five exact copies with SHA-256 manifest, no installation. If Flash is elsewhere, use the actual mounted path instead. Preserve the backup, not a later experimental set.

To verify and stage a clean restore:

```powershell
python roster_baseline.py restore "$env:USERPROFILE\Desktop\Pong12-Good" --output "$env:USERPROFILE\Desktop\Pong12-Restore"
```

Close the game. Replace the five destinations with the matching staged files (if your active Flash path is separate, use it). Do not touch your original ISO. Confirm Exhibition first serve, Peter outfit selection, actual Random, Training, second match. Restore saves if tests changed progression.

Asset Studio 0.41's UI prevents additions beyond 12. The normal CLI add operation also stops at 12. The explicitly unsupported `--experimental` CLI add opt-in permits offline research up to 16; 13 has been seen to hang in Exhibition, so do not deploy experimental archives to the good installation. Existing known 13+ can be inspected/removed for recovery. This is a support policy, not a discovery of a hard engine limit.
