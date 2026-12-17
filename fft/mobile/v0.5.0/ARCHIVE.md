# Reproducing the 0.5.0 snapshot

## Mobile projects

The two expanded trees in source/ come directly from the original 0.5.0 ZIPs. Each contains a README and a project-level hash manifest. Keep the originals unchanged when comparing revisions. Build in a separate copy. The Android debug variant uses a separate application ID. The iOS project needs a Mac, Xcode and a signing team for device deployment.

## Guide

The original supplied 799,507-byte PDF is under downloads/. The 774,512-byte ReportLab output and original generation script are in guide/originals/. Both render identically across 16 pages. The R1 public edition uses GitHub downloads. The original page renderings and archived PDFs predate the terminology correction. The R1 source ZIPs and matching expanded trees have updated documentation and checksums only. To regenerate it from guide/, install ReportLab 4.4.10 in a Python environment and run `python3 build_guide.py`. The script uses the bundled fonts and licenses, the original phone capture and the icon under source/FFT_iOS. Run in a disposable copy to keep the manifest unchanged. Page renderings and the contact sheet for the original edition are in evidence/guide/.

## Evidence and history

- evidence/android/ contains the Android Gradle output metadata and three JUnit XML reports. The four layout PNGs in evidence/ show the website at two viewport widths, not phone tests.
- exhibit/atlas/ preserves the FFT exhibit and gallery source, referenced styles and FFT artwork. Links outside these pages depend on the full website.
- history/cadence/ preserves both preceding cadence and heart-rate source archives and the 0.4.1 preview APK. history/baseline/ contains the earlier clean Android and iPhone inputs and reference handoff. An additional Android working-directory export was compared against the clean baseline. Its two distinct source configuration files are under alternate-gradle/. Generated caches, IDE state, machine-local settings and build intermediates are omitted.
- history/tools/ holds earlier preparation and verification scripts for provenance. They assume the original staging layout. Use the project READMEs and verify.py for checkout.
- No credentials, local signing keys, SDK installations, or participant records are part of this package. Do not confuse archive integrity with live-device validation.
