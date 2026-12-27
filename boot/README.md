# Secure Boot and Surface updates on Omarchy

**Advanced reference.** The files under [reference](reference/) illustrate a working installation. They assume a specific family of boot layouts. No script in the normal power or tablet setup writes to the EFI partition, installs a kernel, enrolls keys or changes boot order. Do not run the reference scripts unchanged on another computer.

## What was verified

A Surface Pro 4 ran Omarchy with Secure Boot enabled, a signed Linux Surface unified kernel image (UKI), kernel lockdown in integrity mode, enforced module signatures and a working IPTS driver. The regular Omarchy kernel remained available as a separate signed recovery path. The setup also used an encrypted Btrfs root, Snapper, mkinitcpio and Limine tools.

The distinction that mattered was **which EFI application the firmware actually loads**. In this installation the firmware launches a signed shim, which loads a locally signed UKI named `grubx64.efi` in the same directory. Limine's menu order and the firmware's boot order are separate. A successful Limine rebuild or a signed packaged kernel alone does not confirm that the selected image on disk was updated.

## Read-only checks

Run these locally as applicable. EFI and filesystem listings can contain machine identifiers. Redact those before posting output.

```sh
uname -r
omarchy kernel get
mokutil --sb-state
efibootmgr
findmnt /boot
cat /sys/kernel/security/lockdown
cat /sys/module/module/parameters/sig_enforce
modinfo -F signer ipts
```

For this setup the active kernel ended in `-surface`, the selected lockdown mode appeared in brackets as `[integrity]`, and signature enforcement reported `Y`. Check these again **after booting**. Secure Boot alone did not turn on both settings on our trial kernel. Review the [kernel parameters](https://docs.kernel.org/admin-guide/kernel-parameters.html) and [module signing guide](https://docs.kernel.org/admin-guide/module-signing.html) before adopting them. Enforcing signatures can prevent unsigned third-party drivers from loading. Verify suspend and hibernation compatibility separately.

## Porting the approach

1. Use the [Linux Surface installation guide](https://github.com/linux-surface/linux-surface/wiki/Installation-and-Setup) for current package keys and the Arch repository. Verify the signing identities independently. Use only the machine owner's boot signing material. Do not reuse another person's private keys or copy their EFI partition.
2. Preserve a tested boot path, recovery media and disk unlock method. Back up the EFI partition separately. Snapper's root snapshots do not cover this machine's EFI partition.
3. Identify your own ESP mount and bootloader. On the test machine, a separate shim directory held the signed Surface image. An existing local certificate was enrolled. A one-boot firmware selection was used before making it the default. The machine-specific enrollment and firmware installer is deliberately excluded.
4. Review the [builder](reference/omarchy-surface-boot). It verifies the upstream kernel and IPTS driver, uses the installed kernel's version and the local Limine command line, builds with mkinitcpio, signs locally, checks the embedded kernel, initramfs, SBAT and boot arguments, then replaces the destination only after verification. Adapt the layout checks to your own disk and encryption hooks. Review the [pacman hook](reference/zz-omarchy-surface.hook) for events that need a rebuild. Leave the recovery image independent.
5. Test the image and `--verify` path manually in a recovery-ready environment before considering unattended updates. On a boot failure use the previously tested firmware entry. If verification fails after a package transaction, check installed kernel modules and fix the boot image before rebooting. A successful package transaction does not guarantee its post-transaction hooks succeeded.

## Optional update design

The [update script](reference/omarchy-surface-update) uses a [separate pacman config](reference/pacman.conf) for a single signed Surface feed. Both package and database signatures are required. Only newer `linux-surface` and `iptsd` packages are considered. The script checks the proposed package names, available space, boot images and AC power, takes a root snapshot and verifies the boot image after installation. Regular system upgrades still go through `omarchy update`. Keep the base system current and review dependency changes before using targeted automation.

The [systemd service](reference/omarchy-surface-update.service) and [timer](reference/omarchy-surface-update.timer) show the AC-power condition and six-hour schedule with jitter. They do not reboot the computer. A scheduled check and signature validation completed on the test machine. Both packages were current. New-version selection was tested with temporary package databases. A complete unattended upgrade to a future kernel remains unverified.

These samples require root-owned scripts and configuration, a dedicated trusted GnuPG keyring under `/etc/omarchy-surface`, the upstream kernel certificate, locally protected signing files and a verified shim/recovery layout. The example checks for a root-owned file at `/etc/omarchy-surface/expected-esp` containing exactly the independently verified ESP source returned by `findmnt -n -o SOURCE /boot`. It fails closed if that local file is missing. The project ships no keys, boot binaries or example firmware entry numbers.
