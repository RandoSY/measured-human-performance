# Fair Fitness Testing · User and Programmer’s Guide

[Read the revised 16-page guide](FFT_User_and_Programmers_Guide_v0.5.0_R1.pdf) · [Mobile project and downloads](../../mobile/v0.5.0/)

A **cadence prompt** is the sound FFT makes to tell you when to take one step. A step is one footfall. Cadence is measured in steps per minute (SPM). Only heart rate is measured in beats per minute (BPM).

| Quantity | Example | Meaning |
|---|---|---|
| Target cadence | 90 SPM | FFT spaces cadence prompts about 0.67 seconds apart. |
| Observed cadence | 86 SPM | The phone detects 43 steps in 30 seconds. |
| Heart rate | 72 BPM | The heart-rate monitor reports 72 heartbeats per minute. |

One cycle uses four cadence prompts for four intended steps — up, up, down, down. A missed step changes the detected count. It does not erase a scheduled prompt. The silent demo simulates both.

Revision 1 corrects the terminology in the text and diagrams. Page 7 presents the original trial values with corrected units. The [archived material](https://github.com/RandoSY/measured-human-performance/tree/645c1f26d83d8572c20fb6f86534a04bac966ecc/fft/mobile/v0.5.0) retains its historical labels. This documentation revision leaves the mobile application code and APK unchanged.

To regenerate the PDF, run `python3 build_guide.py` in this directory using ReportLab 4.4.10 with the full repository checked out.
