# RBLJAN on USTC-TFC2016: TEST RESULTS (2026-11-29, Colab Tesla T4)

Run: /content/rbljan_classifier.py --dataset ustc-tfc --data-root /content/rbljan_ustc_data --max-per-class 10000 --out /content/rbljan_ustc (env python, PYTHONUNBUFFERED=1, log teed to /content/rbljan_ustc.log).
Data source: spread sample of 2 converted npz pieces per class staged to /content/rbljan_ustc_data (Facetime 1 piece, its only piece; 39 pieces total), because load_samples holds a whole class in memory before capping and the first run against the full 654-piece tree was OOM-killed during loading (0-byte log, no output). Empty-payload packets KEPT (malware task rule). Seed 32, one fixed stratified 80/10/10 split, early stopping patience 5 on val macro F1 (not triggered; all 30 epochs ran; best val macro F1 0.9128 at epoch 29, best state restored for test).

Packets per class: BitTorrent 10000, Facetime 6000, FTP 10000, Gmail 10000, MySQL 10000, Outlook 10000, Skype 10000, SMB 10000, Weibo 10000, WorldOfWarcraft 10000, Cridex 10000, Geodo 10000, Htbot 10000, Miuref 10000, Neris 10000, Nsis-ay 10000, Shifu 10000, Tinba 10000, Virut 10000, Zeus 10000. Total 196,000. Split train/val/test: 156,800 / 19,600 / 19,600.

Training curve: epoch 1 val_acc 0.7801, val_macroF1 0.7813; epoch 29 val_acc 0.9118, val_macroF1 0.9128 (best); epoch 30 val_acc 0.9076.

## TEST (19,600 packets)
accuracy 0.9103; macro avg P 0.9127 R 0.9121 F1 0.9112; weighted avg P 0.9109 R 0.9103 F1 0.9094

| class | precision | recall | f1 | support |
|---|---|---|---|---|
| 0 BitTorrent | 0.6911 | 0.5190 | 0.5928 | 1000 |
| 1 Facetime | 1.0000 | 1.0000 | 1.0000 | 600 |
| 2 FTP | 0.9737 | 0.9980 | 0.9857 | 1000 |
| 3 Gmail | 0.7338 | 0.6920 | 0.7123 | 1000 |
| 4 MySQL | 0.9750 | 0.9740 | 0.9745 | 1000 |
| 5 Outlook | 0.6079 | 0.6960 | 0.6490 | 1000 |
| 6 Skype | 0.7774 | 0.9220 | 0.8435 | 1000 |
| 7 SMB | 0.9969 | 0.9670 | 0.9817 | 1000 |
| 8 Weibo | 0.9816 | 0.9620 | 0.9717 | 1000 |
| 9 WorldOfWarcraft | 0.9950 | 0.9940 | 0.9945 | 1000 |
| 10 Cridex | 1.0000 | 0.9740 | 0.9868 | 1000 |
| 11 Geodo | 0.9970 | 1.0000 | 0.9985 | 1000 |
| 12 Htbot | 0.9990 | 0.9980 | 0.9985 | 1000 |
| 13 Miuref | 0.9708 | 0.9970 | 0.9837 | 1000 |
| 14 Neris | 0.7675 | 0.8120 | 0.7891 | 1000 |
| 15 Nsis-ay | 0.9818 | 0.9730 | 0.9774 | 1000 |
| 16 Shifu | 1.0000 | 0.9960 | 0.9980 | 1000 |
| 17 Tinba | 0.9970 | 0.9980 | 0.9975 | 1000 |
| 18 Virut | 0.8101 | 0.7720 | 0.7906 | 1000 |
| 19 Zeus | 0.9980 | 0.9980 | 0.9980 | 1000 |

Notes: Facetime is perfect here (1.0000 on 600 test packets) because packet level uses all 6,000 packets of its single piece, unlike MH-Net flow level where it had zero training samples. Weakest: BitTorrent (recall 0.5190), Outlook (precision 0.6079), Gmail (precision 0.7338). Same caveat as ISCX: packet-level, random packet split, same-session packets in train and test, NOT comparable to MH-Net flow numbers.
Outputs: /content/rbljan_ustc_results.txt (1,743 bytes) and /content/rbljan_ustc_model.pth (2,198,411 bytes) plus rbljan_ustc.log (3,516 bytes), backed up to Drive VPN-PCAPS/ustc_training_backup, VERIFIED after flush_and_unmount + remount (listing seen 2026-11-29 18:41 PKT).
