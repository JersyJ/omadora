# Fedora fork: only the steps that can apply to the HP ZBook 8 G2i 14" (Intel
# Panther Lake, Intel Wi-Fi and Bluetooth, no NVIDIA), the one laptop Omadora
# supports (fedora/docs/HARDWARE.md). Left out: Apple, Acer, ASUS, Dell, HP
# OmniBook and ZBook Ultra, Lenovo, Microsoft, Samsung, Framework, Razer,
# Anduril and Elgato fixes, every ARM leaf (GB10, DGX Spark, N1x, Qualcomm,
# Raspberry Pi), NVIDIA, AMD ROCm, Broadcom, yt6801, Qualcomm (ath12k),
# MediaTek (MT7925) and Meteor Lake AX211 cards (the ZBook has a BE211), the
# IPU7 camera stack (the ZBook's camera is USB), and xbox-controllers.sh, which
# adds linux-omarchy's prebuilt xpadneo module (Fedora's kernel has none).
# low-memory.sh decides by RAM size, not model.
run_logged "$OMARCHY_INSTALL/hardware/low-memory.sh"

run_logged "$OMARCHY_INSTALL/hardware/network.sh"
run_logged "$OMARCHY_INSTALL/hardware/set-wireless-regdom.sh"
run_logged "$OMARCHY_INSTALL/hardware/fix-fkeys.sh"
run_logged "$OMARCHY_INSTALL/hardware/fix-synaptic-touchpad.sh"
run_logged "$OMARCHY_INSTALL/hardware/bluetooth-privacy.sh"
run_logged "$OMARCHY_INSTALL/hardware/bluetooth.sh"
run_logged "$OMARCHY_INSTALL/hardware/vulkan.sh"

run_logged "$OMARCHY_INSTALL/hardware/intel/video-acceleration.sh"
run_logged "$OMARCHY_INSTALL/hardware/intel/lpmd.sh"
run_logged "$OMARCHY_INSTALL/hardware/intel/thermald.sh"
run_logged "$OMARCHY_INSTALL/hardware/intel/fred.sh"
run_logged "$OMARCHY_INSTALL/hardware/intel/fix-wifi7-eht.sh"
run_logged "$OMARCHY_INSTALL/hardware/intel/sof-firmware.sh"

# Writes a boot setting and builds nothing: on GRUB the command line is in no
# boot image (omarchy-boot-cmdline).
run_logged "$OMARCHY_INSTALL/hardware/gpu-memory.sh"

run_logged "$OMARCHY_INSTALL/hardware/speaker-tuning.sh"

run_logged "$OMARCHY_INSTALL/hardware/platform-setup.sh"
