# MH-Net on USTC-TFC2016: TEST RESULTS (2026-11-29, Colab Tesla T4)

Run: Colab notebook USTC_MHNet_RBLJAN, Cell 14 TrainUstc (train_new.py --dataset ustc-tfc --prefix exp_train, README flags), Cell 15 TestUstc (test_new.py --dataset ustc-tfc --prefix exp_train). Exit code 0.
Training: 20 epochs, 575 train flows; epoch 14 train acc 0.986, packet acc 0.979 (final epochs not separately recorded).
Test set: 79 flows (one per converted piece, per ustc_preprocessing_facts.md). Facetime had ZERO training samples (its single piece fell in test), so class 1 was never predicted: precision/recall/F1 all 0.0000 by construction. Disclose in the report.

## FLOW level (79 flows)
accuracy 0.8861; macro avg P 0.7227 R 0.7383 F1 0.7153; weighted avg P 0.8891 R 0.8861 F1 0.8803

| class | precision | recall | f1 | support |
|---|---|---|---|---|
| 0 BitTorrent | 0.0000 | 0.0000 | 0.0000 | 1 |
| 1 Facetime | 0.0000 | 0.0000 | 0.0000 | 1 |
| 2 FTP | 1.0000 | 1.0000 | 1.0000 | 5 |
| 3 Gmail | 0.3333 | 1.0000 | 0.5000 | 1 |
| 4 MySQL | 1.0000 | 1.0000 | 1.0000 | 3 |
| 5 Outlook | 0.0000 | 0.0000 | 0.0000 | 1 |
| 6 Skype | 0.0000 | 0.0000 | 0.0000 | 1 |
| 7 SMB | 1.0000 | 1.0000 | 1.0000 | 11 |
| 8 Weibo | 1.0000 | 1.0000 | 1.0000 | 14 |
| 9 WorldOfWarcraft | 1.0000 | 1.0000 | 1.0000 | 2 |
| 10 Cridex | 1.0000 | 1.0000 | 1.0000 | 6 |
| 11 Geodo | 0.7500 | 1.0000 | 0.8571 | 3 |
| 12 Htbot | 1.0000 | 1.0000 | 1.0000 | 3 |
| 13 Miuref | 1.0000 | 0.5000 | 0.6667 | 2 |
| 14 Neris | 0.8000 | 0.6667 | 0.7273 | 6 |
| 15 Nsis-ay | 1.0000 | 0.8000 | 0.8889 | 5 |
| 16 Shifu | 1.0000 | 1.0000 | 1.0000 | 6 |
| 17 Tinba | 1.0000 | 1.0000 | 1.0000 | 1 |
| 18 Virut | 0.5714 | 0.8000 | 0.6667 | 5 |
| 19 Zeus | 1.0000 | 1.0000 | 1.0000 | 2 |

Supports sum to 79 and match the preprocessing test counts exactly.
Zero classes at flow level: BitTorrent (1 train sample), Facetime (0 train samples), Outlook (1 train sample), Skype (1 train sample).

## PACKET level (1185 = 79 flows x 15 packets)
accuracy 0.8608; macro avg P 0.7707 R 0.6988 F1 0.7131; weighted avg P 0.8468 R 0.8608 F1 0.8445

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| BitTorrent | 0.0000 | 0.0000 | 0.0000 | 15 |
| Facetime | 0.0000 | 0.0000 | 0.0000 | 15 |
| FTP | 0.9868 | 1.0000 | 0.9934 | 75 |
| Gmail | 0.3846 | 0.3333 | 0.3571 | 15 |
| MySQL | 0.9375 | 1.0000 | 0.9677 | 45 |
| Outlook | 0.3333 | 0.2667 | 0.2963 | 15 |
| Skype | 1.0000 | 0.1333 | 0.2353 | 15 |
| SMB | 0.7961 | 0.9939 | 0.8841 | 165 |
| Weibo | 0.8571 | 0.9429 | 0.8980 | 210 |
| WorldOfWarcraft | 1.0000 | 0.9667 | 0.9831 | 30 |
| Cridex | 0.9783 | 1.0000 | 0.9890 | 90 |
| Geodo | 1.0000 | 1.0000 | 1.0000 | 45 |
| Htbot | 0.8043 | 0.8222 | 0.8132 | 45 |
| Miuref | 1.0000 | 0.7000 | 0.8235 | 30 |
| Neris | 0.7701 | 0.7444 | 0.7571 | 90 |
| Nsis-ay | 0.9259 | 0.6667 | 0.7752 | 75 |
| Shifu | 0.9474 | 1.0000 | 0.9730 | 90 |
| Tinba | 1.0000 | 0.8000 | 0.8889 | 15 |
| Virut | 0.6923 | 0.8400 | 0.7590 | 75 |
| Zeus | 1.0000 | 0.7667 | 0.8679 | 30 |
| macro avg | 0.7707 | 0.6988 | 0.7131 | 1185 |
| weighted avg | 0.8468 | 0.8608 | 0.8445 | 1185 |

## Checkpoint
bit_and_normal_ustc_multimodal_Hetero_1_4_batch_exp_train.pth, 781,972,633 bytes, backed up with train_ustc.log (249,818 bytes) and test_ustc.log (6,986 bytes) to Drive VPN-PCAPS/ustc_training_backup/res_ustc_tfc/, VERIFIED after flush_and_unmount + remount (listing seen 2026-11-29 17:25 PKT).
