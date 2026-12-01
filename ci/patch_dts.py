#!/usr/bin/env python3
"""Patch the c3po-tag-8021q CR880x DTS for the user's qaqal big-partition
U-Boot. Fail closed on any unexpected layout.

1. ipq5018-cr880x.dtsi: NAND ECC 8-bit -> 4-bit (trigsoft/qaqal chain).
2. ipq5018-cr8806.dts:  qcom,smem-part -> fixed-partitions with the
   116.5 MiB rootfs layout and a lowercase `0:art` label (ath11k caldata).
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
DTSI = ROOT / "target/linux/qualcommax/dts/ipq5018-cr880x.dtsi"
DTS = ROOT / "target/linux/qualcommax/dts/ipq5018-cr8806.dts"

# --- 1. ECC ---
s = DTSI.read_text()
n8 = s.count("nand-ecc-strength = <8>;")
if n8 != 1:
    sys.exit(f"ERROR: expected one nand-ecc-strength <8> in dtsi, found {n8}")
s = s.replace("nand-ecc-strength = <8>;", "nand-ecc-strength = <4>;", 1)
DTSI.write_text(s)
print("patched ECC: 8 -> 4 bit")

# --- 2. partitions ---
s = DTS.read_text()
if 'compatible = "qcom,smem-part";' not in s:
    sys.exit("ERROR: qcom,smem-part not found in CR8806 DTS")

ART = """		partitions {
			compatible = "fixed-partitions";
			#address-cells = <1>;
			#size-cells = <1>;

			partition@0 {
				label = "0:SBL1";
				reg = <0x0 0x80000>;
				read-only;
			};

			partition@80000 {
				label = "0:MIBIB";
				reg = <0x80000 0x80000>;
				read-only;
			};

			partition@100000 {
				label = "0:BOOTCONFIG";
				reg = <0x100000 0x40000>;
				read-only;
			};

			partition@140000 {
				label = "0:BOOTCONFIG1";
				reg = <0x140000 0x40000>;
				read-only;
			};

			partition@180000 {
				label = "0:QSEE";
				reg = <0x180000 0x100000>;
				read-only;
			};

			partition@280000 {
				label = "0:QSEE_1";
				reg = <0x280000 0x100000>;
				read-only;
			};

			partition@380000 {
				label = "0:DEVCFG";
				reg = <0x380000 0x40000>;
				read-only;
			};

			partition@3c0000 {
				label = "0:DEVCFG_1";
				reg = <0x3c0000 0x40000>;
				read-only;
			};

			partition@400000 {
				label = "0:CDT";
				reg = <0x400000 0x40000>;
				read-only;
			};

			partition@440000 {
				label = "0:CDT_1";
				reg = <0x440000 0x40000>;
				read-only;
			};

			partition@480000 {
				label = "0:APPSBLENV";
				reg = <0x480000 0x80000>;
				read-only;
			};

			partition@500000 {
				label = "0:APPSBL";
				reg = <0x500000 0x140000>;
				read-only;
			};

			partition@640000 {
				label = "0:APPSBL_1";
				reg = <0x640000 0x140000>;
				read-only;
			};

			partition@780000 {
				label = "0:art";
				reg = <0x780000 0x100000>;
				read-only;

				nvmem-layout {
					compatible = "fixed-layout";
					#address-cells = <1>;
					#size-cells = <1>;

					macaddr_art_0: mac-address@0 {
						compatible = "mac-base";
						reg = <0x0 0x6>;
						#nvmem-cell-cells = <1>;
					};

					macaddr_art_6: mac-address@6 {
						compatible = "mac-base";
						reg = <0x6 0x6>;
						#nvmem-cell-cells = <1>;
					};
				};
			};

			partition@880000 {
				label = "0:TRAINING";
				reg = <0x880000 0x80000>;
				read-only;
			};

			partition@900000 {
				label = "bdata";
				reg = <0x900000 0x80000>;
			};

			partition@980000 {
				label = "crash";
				reg = <0x980000 0x80000>;
			};

			partition@a00000 {
				label = "crash_log";
				reg = <0xa00000 0x80000>;
			};

			partition@a80000 {
				label = "rootfs";
				reg = <0xa80000 0x7480000>;
			};
		};"""

# Match the whole `partitions { ... };` block under nand@0.
pat = re.compile(r"\t\tpartitions \{.*?\n\t\t\};", re.S)
new, n = pat.subn(ART, s, count=1)
if n != 1:
    sys.exit(f"ERROR: partitions block replace count = {n}")
if 'compatible = "qcom,smem-part";' in new:
    sys.exit("ERROR: smem-part still present after patch")
DTS.write_text(new)
print("patched partitions: smem-part -> fixed-partitions (116.5 MiB rootfs, 0:art)")
