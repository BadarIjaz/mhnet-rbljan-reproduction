# Reproducing MH-Net and RBLJAN on ISCX-VPN and USTC-TFC2016

Author: Muhammad Badar Ijaz
Prepared for: Professor Xi Xiao, Tsinghua Shenzhen International Graduate School (SIGS)
Task (2026-11-25): run the methods of MH-Net (AAAI, 2025) and RBLJAN (IEEE TDSC, 2025) on the ISCX-VPN and USTC-TFC2016 datasets, and test their accuracy and precision. Deadline: 2026-11-29.

## 1. Environment

Colab Tesla T4 GPU (all training) and Kaggle CPU sessions (USTC conversion and preprocessing). Python 3.8 Miniconda environment, PyTorch 1.12.1, DGL 1.1.1, CUDA toolkit 11.3. Two version deviations from the papers' original setup, stated honestly: DGL 1.1.1 was used instead of 1.0.0 because the 1.0.0 wheel site was unavailable, and PyTorch 1.12.1 instead of 1.10.1 because that is the minimum DGL 1.1.1 accepts.

## 2. Data preparation, and one problem found and fixed

MH-Net's preprocessing discards any .npz file over 10,000 packets as one anomalous flow. On the raw pcaps this left the data near-empty (train about 35K, test about 22K, other folders empty). The fix, applied to both datasets, was to cut every pcap into 9,000-packet pieces before conversion:

- ISCX-VPN: 31 original pcaps, 6 classes, cut into 505 pieces, converted 505/505 to .npz, then the authors' preprocess.py (transform_length 4). Every converted npz produced exactly one sample; none discarded.
- USTC-TFC2016: 20 classes, cut into 654 pieces, converted 654/654 to .npz (0 fails, exit code 0), then the authors' preprocess.py (transform_length 4). Every converted npz produced exactly one sample; none discarded. Final sample counts: train 575, test 79, total 654.

USTC per-class train / test / pieces: BitTorrent 1/1/2, Facetime 0/1/1, FTP 35/5/40, Gmail 2/1/3, MySQL 20/3/23, Outlook 1/1/2, Skype 1/1/2, SMB 93/11/104, Weibo 122/14/136, WorldOfWarcraft 14/2/16, Cridex 46/6/52, Geodo 25/3/28, Htbot 17/3/20, Miuref 8/2/10, Neris 50/6/56, Nsis-ay 35/5/40, Shifu 50/6/56, Tinba 2/1/3, Virut 44/5/49, Zeus 9/2/11. Total 575/79/654.

USTC notes: the pcaps mix raw-IP and Ethernet framing, so a small number of packets may be skipped at parse time. Facetime has only 1 piece and 0 training samples, so it is a test-only class for the flow-level method (Section 5). The converted pieces and the preprocessing outputs are stored as the Kaggle dataset ibadrii/ustc-tfc-mhnet-working.

ISCX final sample counts (train / test): Chat 12/2, Email 3/1, File 40/5, P2P 0/0, Streaming 152/18, VoIP 244/28. Total 451 train, 54 test. The split follows the authors' rule exactly (test = first int(n/10)+1 per class). Sample shape: data (N, 50, 150) int64, keys ['data', 'label'].

## 3. MH-Net on ISCX-VPN (verified)

Run: train_new.py --dataset iscx-vpn --prefix exp_train, README ISCX flags, MAX_EPOCH 20, seed 32. Config paths rewritten (57 paths) from the authors' /data1/yhd/code/code/CLE-TFE/ to the working results folder. Training finished at epoch 19 (last), train accuracy 1.000, packet accuracy 0.999, loss 43.5 down to 28.87.

Checkpoint: bit_and_normal_iscx_multimodal_Hetero_1_4_batch_exp_train.pth (781,829,017 bytes), backed up to Drive VPN-PCAPS/iscx_training_backup/, verified after remount.

Test (test_new.py, point 15), FLOW level, 54 flows: accuracy **0.9444**, weighted precision 0.9543, macro precision 0.7931.

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Chat | 0.5000 | 0.5000 | 0.5000 | 2 |
| Email | 0.5000 | 1.0000 | 0.6667 | 1 |
| File | 1.0000 | 0.6000 | 0.7500 | 5 |
| Streaming | 1.0000 | 1.0000 | 1.0000 | 18 |
| VoIP | 0.9655 | 1.0000 | 0.9825 | 28 |

Packet level (810 packets = 54 flows x 15): accuracy 0.9222, weighted precision 0.9185, macro precision 0.8914.

Honest reading: P2P has zero samples, so the evaluation covers 5 of 6 classes. The data is heavily imbalanced (VoIP 54%, Streaming 34% of samples; Email has a single test sample), so accuracy is dominated by the two large classes. Chat and Email precision (0.50 each at flow level) reflects their tiny test support, not a modelling claim.

## 4. RBLJAN on ISCX-VPN (verified)

Implementation: rbljan_classifier.py, run on the same converted npz files. Data root: up to 4 npz per class spread across the class (20 npz total), per-class cap of 20,000 packets. Empty-payload packets discarded (legitimate-traffic task rule). One fixed 80/10/10 split, seed 32. Packets per class: Chat 13,288, Email 12,651, File 20,000, P2P 0, Streaming 20,000, VoIP 20,000. Total 85,939; split 68,751 / 8,594 / 8,594. Early stopping at epoch 15 (patience 5 on validation macro F1); validation accuracy rose 0.9664 (epoch 1) to 0.9989 (epoch 10, best).

Test (8,594 packets): accuracy **0.9995**, macro precision 0.9996, weighted precision 0.9995. All five classes at 0.9985 precision or better.

Honest reading, stated plainly: this is PACKET-level classification with a random packet split, so packets from the same original sessions appear in both train and test. Packet-level scores are therefore much higher than flow-level scores and are NOT comparable to the MH-Net flow numbers above. P2P absent (0 packets); 5 of 6 classes evaluated.

## 5. MH-Net on USTC-TFC2016 (verified)

Run: Colab notebook USTC_MHNet_RBLJAN, train_new.py --dataset ustc-tfc --prefix exp_train, README flags, MAX_EPOCH 20, seed 32. A USTCTFCConfig class (20 classes) was added to the authors' config.py, pointing at the Colab working folders, and the authors' scripts were given a matching ustc-tfc dispatch branch; the preprocessing outputs restored from the Kaggle dataset (12 files) were used unchanged. Training ran on a Tesla T4; by epoch 14 train accuracy was 0.986 and packet accuracy 0.979.

Checkpoint: bit_and_normal_ustc_multimodal_Hetero_1_4_batch_exp_train.pth (781,972,633 bytes), backed up with both logs to Drive VPN-PCAPS/ustc_training_backup/, verified after flush and remount.

Test (test_new.py, point 15), FLOW level, 79 flows: accuracy **0.8861**, weighted precision 0.8891, macro precision 0.7227.

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| BitTorrent | 0.0000 | 0.0000 | 0.0000 | 1 |
| Facetime | 0.0000 | 0.0000 | 0.0000 | 1 |
| FTP | 1.0000 | 1.0000 | 1.0000 | 5 |
| Gmail | 0.3333 | 1.0000 | 0.5000 | 1 |
| MySQL | 1.0000 | 1.0000 | 1.0000 | 3 |
| Outlook | 0.0000 | 0.0000 | 0.0000 | 1 |
| Skype | 0.0000 | 0.0000 | 0.0000 | 1 |
| SMB | 1.0000 | 1.0000 | 1.0000 | 11 |
| Weibo | 1.0000 | 1.0000 | 1.0000 | 14 |
| WorldOfWarcraft | 1.0000 | 1.0000 | 1.0000 | 2 |
| Cridex | 1.0000 | 1.0000 | 1.0000 | 6 |
| Geodo | 0.7500 | 1.0000 | 0.8571 | 3 |
| Htbot | 1.0000 | 1.0000 | 1.0000 | 3 |
| Miuref | 1.0000 | 0.5000 | 0.6667 | 2 |
| Neris | 0.8000 | 0.6667 | 0.7273 | 6 |
| Nsis-ay | 1.0000 | 0.8000 | 0.8889 | 5 |
| Shifu | 1.0000 | 1.0000 | 1.0000 | 6 |
| Tinba | 1.0000 | 1.0000 | 1.0000 | 1 |
| Virut | 0.5714 | 0.8000 | 0.6667 | 5 |
| Zeus | 1.0000 | 1.0000 | 1.0000 | 2 |

Packet level (1,185 packets = 79 flows x 15): accuracy 0.8608, weighted precision 0.8468, macro precision 0.7707.

Honest reading: the well-represented classes are classified almost perfectly at flow level (FTP, SMB, Weibo, Cridex, Shifu at 1.0000 precision and recall). The macro average is pulled down by the classes with a single converted piece: BitTorrent, Outlook and Skype score 0 at flow level, and Facetime scores 0 by construction, because it had zero training samples (its one piece fell in the test split under the authors' split rule), so the model never saw that class in training. The weighted averages, which reflect the actual test distribution, are the fairer headline for this dataset.

## 6. RBLJAN on USTC-TFC2016 (verified)

Implementation: the same rbljan_classifier.py as Section 4. One data note: the loader holds a whole class in memory before applying the cap, and a first attempt against the full 654-piece tree was killed during loading for that reason, so this run used a spread sample of 2 converted pieces per class (Facetime 1 piece, its only piece), 39 pieces in total, staged from the same conversion. Per-class cap 10,000 packets. Empty-payload packets kept (malware task rule). One fixed 80/10/10 split, seed 32. Packets per class: 10,000 for 19 classes and 6,000 for Facetime, total 196,000; split 156,800 train / 19,600 validation / 19,600 test. Training ran all 30 epochs; the best validation macro F1 was 0.9128 at epoch 29, and that state was restored for the test.

Test (19,600 packets): accuracy **0.9103**, macro precision 0.9127, weighted precision 0.9109.

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| BitTorrent | 0.6911 | 0.5190 | 0.5928 | 1000 |
| Facetime | 1.0000 | 1.0000 | 1.0000 | 600 |
| FTP | 0.9737 | 0.9980 | 0.9857 | 1000 |
| Gmail | 0.7338 | 0.6920 | 0.7123 | 1000 |
| MySQL | 0.9750 | 0.9740 | 0.9745 | 1000 |
| Outlook | 0.6079 | 0.6960 | 0.6490 | 1000 |
| Skype | 0.7774 | 0.9220 | 0.8435 | 1000 |
| SMB | 0.9969 | 0.9670 | 0.9817 | 1000 |
| Weibo | 0.9816 | 0.9620 | 0.9717 | 1000 |
| WorldOfWarcraft | 0.9950 | 0.9940 | 0.9945 | 1000 |
| Cridex | 1.0000 | 0.9740 | 0.9868 | 1000 |
| Geodo | 0.9970 | 1.0000 | 0.9985 | 1000 |
| Htbot | 0.9990 | 0.9980 | 0.9985 | 1000 |
| Miuref | 0.9708 | 0.9970 | 0.9837 | 1000 |
| Neris | 0.7675 | 0.8120 | 0.7891 | 1000 |
| Nsis-ay | 0.9818 | 0.9730 | 0.9774 | 1000 |
| Shifu | 1.0000 | 0.9960 | 0.9980 | 1000 |
| Tinba | 0.9970 | 0.9980 | 0.9975 | 1000 |
| Virut | 0.8101 | 0.7720 | 0.7906 | 1000 |
| Zeus | 0.9980 | 0.9980 | 0.9980 | 1000 |

Honest reading: the malware families are classified almost perfectly (Geodo, Htbot, Shifu, Tinba and Zeus at 0.997 precision or better), and the errors concentrate in a few benign classes that resemble each other (BitTorrent recall 0.5190, Outlook precision 0.6079, Gmail precision 0.7338). Facetime scores 1.0000 here, the opposite of Section 5: at packet level its single piece still provides 6,000 packets to learn from, while the flow-level split left it with no training sample. Same caveat as Section 4: this is packet-level classification with a random packet split, so packets from the same sessions appear in both train and test, and the scores are NOT comparable to the MH-Net flow numbers.

## 7. Reproducibility

- Code and this report: https://github.com/BadarIjaz/mhnet-rbljan-reproduction
- ISCX results backup: Drive mhnet_results_backup, 12 files, 387.6 MB, verified after flush and remount (res_iscx_github, res_iscx4bit_github, res_ISCX_8bit, res_ISCX_4bit).
- USTC converted pieces: Kaggle dataset ibadrii/ustc-tfc-mhnet-working.
- USTC MH-Net checkpoint and logs: Drive VPN-PCAPS/ustc_training_backup/, verified after flush and remount.
- USTC RBLJAN results, log and model: Drive VPN-PCAPS/ustc_training_backup/ (rbljan_ustc_results.txt, rbljan_ustc.log, rbljan_ustc_model.pth), verified after flush and remount.
- RBLJAN results and log: Drive iscx_training_backup/ (rbljan_iscx_results.txt, rbljan_iscx.log).

## 8. Summary

On ISCX-VPN, MH-Net reached 0.9444 flow accuracy (54 test flows) and RBLJAN reached 0.9995 packet accuracy (8,594 test packets). On USTC-TFC2016, MH-Net reached 0.8861 flow accuracy (79 test flows) and RBLJAN reached 0.9103 packet accuracy (19,600 test packets). Two caveats stand: ISCX-VPN's P2P class had zero usable samples, so that evaluation covers 5 of 6 classes, and USTC-TFC2016's Facetime class had no MH-Net training sample under the authors' split; and the RBLJAN scores are packet-level with a random packet split, so they are not comparable to the MH-Net flow-level scores.
