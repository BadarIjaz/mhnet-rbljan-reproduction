# Reproducing MH-Net and RBLJAN on ISCX-VPN and USTC-TFC2016

Author: Muhammad Badar Ijaz
Independent research on adversarial robustness of encrypted traffic classification models.
Date: 29 November 2026

## Abstract

This report presents a reproduction of two published encrypted-traffic classification methods, MH-Net (AAAI, 2025) and RBLJAN (IEEE TDSC, 2025), on the ISCX-VPN and USTC-TFC2016 datasets, carried out as a test set on 25 November 2026 with delivery on 29 November 2026. MH-Net was run with the authors' official code; RBLJAN, for which no official public code exists, was reimplemented from the paper. On ISCX-VPN, MH-Net reached 0.9444 flow-level accuracy (54 test flows) and RBLJAN reached 0.9995 packet-level accuracy (8,594 test packets). On USTC-TFC2016, MH-Net reached 0.8861 flow-level accuracy (79 test flows) and RBLJAN reached 0.9103 packet-level accuracy (19,600 test packets). One data problem was found and fixed along the way: the authors' preprocessing discards any file over 10,000 packets as one anomalous flow, so every pcap was cut into 9,000-packet pieces before conversion. Two limitations are stated plainly: the ISCX-VPN P2P class has zero usable samples, and the USTC-TFC2016 Facetime class has no MH-Net training sample; and the RBLJAN packet-level scores, obtained with a random packet split, are not comparable to the MH-Net flow-level scores.

## 1. Introduction

### 1.1 Research scope

This independent research, started on 25 November 2026, runs the methods of two papers, MH-Net and RBLJAN, on two datasets, ISCX-VPN and USTC-TFC2016, and to test their accuracy and precision. This report documents the environment, the data preparation, the experimental setup, and the verified results of the four runs, together with the limitations that a reader should keep in mind when interpreting the numbers.

### 1.2 Methods under test

MH-Net is a multi-view heterogeneous graph model for encrypted traffic classification. It represents a flow (a sequence of packets) as graphs built from two views of the traffic, and classifies at flow level. It was run with the authors' official code, available at https://github.com/ViktorAxelsen/MH-Net.

RBLJAN is a robust byte-label joint attention network. It classifies one packet at a time from the packet's header and payload bytes, using joint byte-label attention. No official public code exists for RBLJAN, so the classifier used here (rbljan_classifier.py, included in the accompanying repository) is a reimplementation written from the paper; its settings and documented adaptations are listed in Section 4.2.

### 1.3 Datasets

ISCX-VPN is the VPN portion of the ISCX VPN-nonVPN 2016 dataset (University of New Brunswick, Canadian Institute for Cybersecurity): captured VPN traffic labelled by the service that produced it, in 6 classes (Chat, Email, File, P2P, Streaming, VoIP).

USTC-TFC2016 contains traffic from 10 benign applications (BitTorrent, Facetime, FTP, Gmail, MySQL, Outlook, Skype, SMB, Weibo, WorldOfWarcraft) and 10 malware families (Cridex, Geodo, Htbot, Miuref, Neris, Nsis-ay, Shifu, Tinba, Virut, Zeus), 20 classes in total.

## 2. Environment

All training ran on a Colab Tesla T4 GPU; Kaggle CPU sessions were used for the USTC conversion and preprocessing. The software environment was a Miniconda environment with Python 3.8, PyTorch 1.12.1, DGL 1.1.1 and CUDA toolkit 11.3. Two version deviations from the papers' original setup are stated honestly: DGL 1.1.1 was used instead of 1.0.0 because the 1.0.0 wheel site was unavailable, and PyTorch 1.12.1 instead of 1.10.1 because that is the minimum version DGL 1.1.1 accepts.

## 3. Data Preparation

### 3.1 A problem in the preprocessing, and the fix

MH-Net's preprocessing treats one converted .npz file as one flow, and discards any file whose non-empty-payload packet count exceeds 10,000 as an anomalous flow. The original session-level pcaps are far larger than that, so on the raw files almost everything was discarded and the prepared data was nearly empty. The fix, applied to both datasets, was to cut every pcap into pieces of at most 9,000 packets before conversion. No method code was changed for this; the slicing is a data preparation step and is disclosed here and in the summary.

Two small robustness patches were applied to the authors' pcap2npy.py converter: packets that fail to parse are skipped instead of crashing the conversion (the original crashed on one ISCX file), and files that are already converted are skipped, which makes long conversions resumable. In addition, the hard-coded result paths in the authors' config.py (57 paths under /data1/yhd/code/code/CLE-TFE/) were rewritten to the working folders.

### 3.2 ISCX-VPN

The 31 original pcaps in 6 classes were cut into 505 pieces, and all 505 pieces were converted to .npz (505/505). The authors' preprocess.py (transform_length 4) then produced exactly one sample per piece, none discarded. The split follows the authors' rule exactly (test = first int(n/10)+1 samples per class). Final sample counts (train / test): Chat 12/2, Email 3/1, File 40/5, P2P 0/0, Streaming 152/18, VoIP 244/28; total 451 train and 54 test. Sample shape: data (N, 50, 150) int64.

### 3.3 USTC-TFC2016

The 20 classes were cut into 654 pieces, and all 654 pieces were converted to .npz (654/654, 0 fails). Preprocessing again produced exactly one sample per piece: 575 train and 79 test samples. Per-class counts (train / test / pieces): BitTorrent 1/1/2, Facetime 0/1/1, FTP 35/5/40, Gmail 2/1/3, MySQL 20/3/23, Outlook 1/1/2, Skype 1/1/2, SMB 93/11/104, Weibo 122/14/136, WorldOfWarcraft 14/2/16, Cridex 46/6/52, Geodo 25/3/28, Htbot 17/3/20, Miuref 8/2/10, Neris 50/6/56, Nsis-ay 35/5/40, Shifu 50/6/56, Tinba 2/1/3, Virut 44/5/49, Zeus 9/2/11.

Two notes. The USTC pcaps mix raw-IP and Ethernet framing, so a small number of packets may be skipped at parse time. Facetime has only 1 piece, and that piece fell in the test split, so Facetime has 0 training samples and is a test-only class for the flow-level method (Section 5.3). The converted pieces and the preprocessing outputs are stored as the Kaggle dataset ibadrii/ustc-tfc-mhnet-working.

## 4. Experimental Setup

### 4.1 MH-Net

Both MH-Net runs used the authors' train_new.py and test_new.py with the README settings for the dataset, maximum 20 epochs and seed 32 (ISCX-VPN: --coe 0.5 --coe_graph 1.0 --seq_aug_ratio 0.6 --drop_edge_ratio 0.05 --drop_node_ratio 0.1 --K 15 --hp_ratio 0.5 --tau 0.07 --gtau 0.07; the same flags for USTC-TFC2016). The test used point 15, so packet-level scores are computed over the first 15 packets of each test flow. For USTC-TFC2016, a USTCTFCConfig class (20 classes, the same hyperparameters) was added to the authors' config.py, and the four scripts were given a matching ustc-tfc dispatch branch; the preprocessing outputs were used unchanged.

### 4.2 RBLJAN

The reimplementation follows the paper's Section IV-A settings: embedding dimension 256, header byte unit 17, payload byte unit 65, 8 convolution kernels, regularisation weight 0.1, focal loss (gamma 2, alpha = 1 - class frequency), Adam with learning rate 0.001, batch size 256, dropout 0.5, and early stopping on validation macro F1 with patience 5. Bytes are taken from the same per-packet header/payload lists that the MH-Net converter stores, truncated or padded to 50 (header) and 1,450 (payload) bytes with the special value 256. Following the paper's task rules, empty-payload packets are discarded for ISCX-VPN (a legitimate-traffic task) and kept for USTC-TFC2016 (a malware task). Two documented adaptations: one fixed stratified 80/10/10 train/validation/test split (seed 32) replaces the paper's 10-fold cross-validation, because of the time limit; and the label attention group count, which the paper leaves open, is set to 10.

## 5. Results

### 5.1 MH-Net on ISCX-VPN

Training finished at the last epoch (19 of 20 in the authors' 0-based log), with train accuracy 1.000 and packet accuracy 0.999. The checkpoint, bit_and_normal_iscx_multimodal_Hetero_1_4_batch_exp_train.pth (781,829,017 bytes), is backed up as described in Section 7. At flow level (54 test flows), accuracy is **0.9444**, weighted precision 0.9543 and macro precision 0.7931. Table 1 gives the per-class results. At packet level (810 packets), accuracy is 0.9222, weighted precision 0.9185 and macro precision 0.8914.

**Table 1: MH-Net on ISCX-VPN, flow level (54 test flows)**

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Chat | 0.5000 | 0.5000 | 0.5000 | 2 |
| Email | 0.5000 | 1.0000 | 0.6667 | 1 |
| File | 1.0000 | 0.6000 | 0.7500 | 5 |
| Streaming | 1.0000 | 1.0000 | 1.0000 | 18 |
| VoIP | 0.9655 | 1.0000 | 0.9825 | 28 |

P2P has zero samples, so this evaluation covers 5 of the 6 classes. The data is heavily imbalanced (VoIP 54% and Streaming 34% of the samples, and Email has a single test sample), so the accuracy is dominated by the two large classes, and the low Chat and Email precision reflects their tiny test support rather than a modelling claim.

### 5.2 RBLJAN on ISCX-VPN

The classifier was run on the same converted .npz files, using up to 4 .npz files per class spread across the class (20 files in total) with a per-class cap of 20,000 packets. Packets per class: Chat 13,288, Email 12,651, File 20,000, P2P 0, Streaming 20,000, VoIP 20,000; total 85,939, split 68,751 / 8,594 / 8,594. Training stopped early at epoch 15; the best validation accuracy was 0.9989 at epoch 10. On the test set (8,594 packets), accuracy is **0.9995**, macro precision 0.9996 and weighted precision 0.9995, with every evaluated class at 0.9985 precision or better (Table 2).

**Table 2: RBLJAN on ISCX-VPN, packet level (8,594 test packets)**

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Chat | 1.0000 | 1.0000 | 1.0000 | 1329 |
| Email | 1.0000 | 0.9992 | 0.9996 | 1265 |
| File | 0.9985 | 1.0000 | 0.9993 | 2000 |
| Streaming | 0.9995 | 0.9985 | 0.9990 | 2000 |
| VoIP | 1.0000 | 1.0000 | 1.0000 | 2000 |

This is packet-level classification with a random packet split, so packets from the same original sessions appear in both train and test. Packet-level scores are therefore much higher than flow-level scores and are not comparable to the MH-Net flow numbers in Section 5.1.

### 5.3 MH-Net on USTC-TFC2016

Training ran on the restored preprocessing outputs (575 train flows). By epoch 14, train accuracy was 0.986 and packet accuracy 0.979. The checkpoint, bit_and_normal_ustc_multimodal_Hetero_1_4_batch_exp_train.pth (781,972,633 bytes), is backed up as described in Section 7. At flow level (79 test flows), accuracy is **0.8861**, weighted precision 0.8891 and macro precision 0.7227. Table 3 gives the per-class results. At packet level (1,185 packets), accuracy is 0.8608, weighted precision 0.8468 and macro precision 0.7707.

**Table 3: MH-Net on USTC-TFC2016, flow level (79 test flows)**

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

The well-represented classes are classified almost perfectly at flow level (FTP, SMB, Weibo, Cridex and Shifu at 1.0000 precision and recall). The macro average is pulled down by the classes with a single converted piece: BitTorrent, Outlook and Skype score 0 at flow level, and Facetime scores 0 by construction, because it had zero training samples (Section 3.3), so the model never saw that class in training. The weighted averages, which reflect the actual test distribution, are the fairer headline for this dataset.

### 5.4 RBLJAN on USTC-TFC2016

One data note: the loader holds a whole class in memory before applying the cap, and a first attempt against the full 654-piece tree was killed during loading for that reason, so this run used a spread sample of 2 converted pieces per class (Facetime 1 piece, its only piece), 39 pieces in total, staged from the same conversion, with a per-class cap of 10,000 packets. Packets per class: 10,000 for 19 classes and 6,000 for Facetime, total 196,000, split 156,800 train / 19,600 validation / 19,600 test. Training ran all 30 epochs; the best validation macro F1 was 0.9128 at epoch 29, and that state was restored for the test. On the test set (19,600 packets), accuracy is **0.9103**, macro precision 0.9127 and weighted precision 0.9109 (Table 4).

**Table 4: RBLJAN on USTC-TFC2016, packet level (19,600 test packets)**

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

The malware families are classified almost perfectly (Geodo, Htbot, Shifu, Tinba and Zeus at 0.997 precision or better), and the errors concentrate in a few benign classes that resemble each other (BitTorrent recall 0.5190, Outlook precision 0.6079, Gmail precision 0.7338). Facetime scores 1.0000 here, the opposite of Section 5.3: at packet level its single piece still provides 6,000 packets to learn from, while the flow-level split left it with no training sample. The same comparability caveat as Section 5.2 applies: packet-level scores with a random packet split are not comparable to the MH-Net flow numbers.

### 5.5 Summary of headline results

**Table 5: Headline results of the four runs**

| Method | Dataset | Level | Test size | Accuracy | Weighted precision |
|---|---|---|---|---|---|
| MH-Net | ISCX-VPN | flow | 54 flows | 0.9444 | 0.9543 |
| RBLJAN | ISCX-VPN | packet | 8,594 packets | 0.9995 | 0.9995 |
| MH-Net | USTC-TFC2016 | flow | 79 flows | 0.8861 | 0.8891 |
| RBLJAN | USTC-TFC2016 | packet | 19,600 packets | 0.9103 | 0.9109 |

## 6. Discussion

Three points matter when reading these results. First, the two methods are evaluated at different levels: MH-Net predicts one label per flow on a split made by the authors' own rule, while RBLJAN predicts one label per packet on a random packet split, in which packets from the same sessions appear in both train and test. The RBLJAN scores are therefore expected to run higher, and the two sets of numbers should not be compared directly. Second, both datasets are imbalanced at flow level, and in USTC-TFC2016 several classes are represented by a single 9,000-packet piece; their flow-level scores say more about the available data than about the method, which is why this report gives the per-class tables and the weighted averages alongside the headline accuracy. Third, the 9,000-packet slicing described in Section 3.1 is a deviation from running the authors' pipeline on the raw files, made because the raw pipeline discards almost all of the data; it is disclosed here so that the results can be interpreted and repeated correctly.

## 7. Reproducibility

- Code and this report: https://github.com/BadarIjaz/mhnet-rbljan-reproduction
- ISCX-VPN preprocessing outputs: Google Drive folder mhnet_results_backup (12 files, 387.6 MB), verified after flush and remount.
- ISCX-VPN checkpoint, training and test logs, and the RBLJAN ISCX results and log: Google Drive folder iscx_training_backup, verified after remount.
- USTC-TFC2016 converted pieces and preprocessing outputs: Kaggle dataset ibadrii/ustc-tfc-mhnet-working.
- USTC-TFC2016 MH-Net checkpoint and logs, and the RBLJAN USTC results, log and model: Google Drive folder ustc_training_backup, verified after flush and remount.

## 8. Conclusions

Both methods were run on both datasets and their accuracy and precision were measured on held-out test data, as the task required. MH-Net reached 0.9444 flow accuracy on ISCX-VPN and 0.8861 on USTC-TFC2016; RBLJAN reached 0.9995 packet accuracy on ISCX-VPN and 0.9103 on USTC-TFC2016, with the packet-level caveat stated above. The main obstacle in the work was not the models but the data pipeline: the authors' 10,000-packet anomalous-flow rule silently discards nearly all of both datasets, and cutting the pcaps into 9,000-packet pieces was necessary to obtain a usable training set. All results, code and intermediate artifacts are preserved at the locations listed in Section 7.

## References

[1] X. Xiao, S. Wang, G. Hu, Q. Li, K. Mao, X. Luo, B. Zhang and S. Xia, "RBLJAN: Robust Byte-Label Joint Attention Network for Network Traffic Classification", IEEE Transactions on Dependable and Secure Computing, Vol. 22, No. 3, May/June 2025, pp. 2161-2178, DOI 10.1109/TDSC.2024.3478838.

[2] "Revolutionizing Encrypted Traffic Classification with MH-Net: A Multi-View Heterogeneous Graph Model", Proceedings of the AAAI Conference on Artificial Intelligence (AAAI), 2025. Official code: https://github.com/ViktorAxelsen/MH-Net

[3] ISCX VPN-nonVPN 2016 dataset, Canadian Institute for Cybersecurity, University of New Brunswick.

[4] USTC-TFC2016 dataset, University of Science and Technology of China. Converted pieces used here: https://www.kaggle.com/datasets/ibadrii/ustc-tfc-mhnet-working
