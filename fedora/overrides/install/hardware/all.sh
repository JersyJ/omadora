# Fedora fork: only the steps that can apply to the HP ZBook 8 G2i 14" (Intel
# Panther Lake, Intel Wi-Fi and Bluetooth, no NVIDIA), the one laptop Omadora
# supports (fedora/docs/HARDWARE.md). Left out: Apple, Acer, ASUS, Dell, HP
# OmniBook and ZBook Ultra, Lenovo, Microsoft, Samsung, Framework, Anduril and
# Elgato fixes, every ARM leaf (GB10, DGX Spark, N1x, Qualcomm, Raspberry Pi),
# NVIDIA, Broadcom, yt6801, Qualcomm (ath12k) and MediaTek (MT7925) cards, and
# the IPU7 camera stack (the ZBook's camera is USB).
# gpu-memory.sh would match the ZBook (Intel graphics on xe), but it writes its
# parameter through omarchy-boot-cmdline, which knows only Limine and
# systemd-boot drop-ins and would leave an unused Limine file on GRUB.
run_logged "$OMARCHY_INSTALL/hardware/network.sh"
run_logged "$OMARCHY_INSTALL/hardware/set-wireless-regdom.sh"
run_logged "$OMARCHY_INSTALL/hardware/fix-fkeys.sh"
run_logged "$OMARCHY_INSTALL/hardware/fix-synaptic-touchpad.sh"
run_logged "$OMARCHY_INSTALL/hardware/bluetooth.sh"
run_logged "$OMARCHY_INSTALL/hardware/vulkan.sh"

run_logged "$OMARCHY_INSTALL/hardware/intel/video-acceleration.sh"
run_logged "$OMARCHY_INSTALL/hardware/intel/lpmd.sh"
run_logged "$OMARCHY_INSTALL/hardware/intel/thermald.sh"
run_logged "$OMARCHY_INSTALL/hardware/intel/fred.sh"
run_logged "$OMARCHY_INSTALL/hardware/intel/fix-wifi7-eht.sh"
run_logged "$OMARCHY_INSTALL/hardware/intel/sof-firmware.sh"

run_logged "$OMARCHY_INSTALL/hardware/speaker-tuning.sh"

run_logged "$OMARCHY_INSTALL/hardware/platform-setup.sh"
