# Improvement Round: Raising MH-Net Accuracy Above 97%

Author: Muhammad Badar Ijaz
Independent research on adversarial robustness of encrypted traffic classification models.
Date: 2 December 2026

## Abstract

This addendum reports the improvement round that followed the reproduction report of 29 November 2026. This addendum examines whether accuracy can be raised above 97% and evaluates robustness. To test this, I changed one thing: the data volume per class. Both datasets were prepared again with finer slicing (3,000-packet pieces instead of 9,000), which gives the flow-level method roughly three times as many flows per class, and RBLJAN was rerun on USTC-TFC2016 with a wider sample and a higher per-class cap. The methods, the authors' settings, the split rule and the test method were not changed. MH-Net flow accuracy rose from 0.9444 to **0.9818** on ISCX-VPN (165 test flows) and from 0.8861 to **0.9706** on USTC-TFC2016 (204 test flows), so both flow-level results are now above 97%. RBLJAN on USTC-TFC2016 rose from 0.9103 to **0.9320** (36,800 test packets). RBLJAN on ISCX-VPN was not rerun; it was already at 0.9995.

## 1. Research question and plan

This round examines whether the accuracy can be raised above 97%. The three results below that line were the two MH-Net flow-level scores (0.9444 and 0.8861) and, at packet level, RBLJAN on USTC-TFC2016 (0.9103). The round 1 errors were not spread evenly: they sat in the classes with very few training flows, while the training accuracy on ISCX-VPN had already reached 1.000, which showed that the models fit the data they were given and that the amount of data per class was the limit. The plan was therefore to give both methods more samples per class, by slicing the traffic into smaller pieces, and to rerun RBLJAN on USTC-TFC2016 on more data. Everything else stayed exactly as in round 1.

## 2. What changed

### 2.1 Finer slicing: 3,000-packet pieces

MH-Net pads or truncates every flow to 50 packets, so a 9,000-packet piece and a 3,000-packet piece differ mainly in how many flows a class produces. Cutting at 3,000 packets instead of 9,000 roughly triples the flows per class. On ISCX-VPN this gave 1,628 pieces (Chat 34, Email 8, File 129, P2P 141, Streaming 507, VoIP 809), converted with no losses, and preprocessing produced 1,463 train and 165 test flows under the authors' split rule. One round 1 limitation is removed: the P2P original, which in round 1 never reached the slicing folder, is included this time, so ISCX-VPN is now a genuine 6-class evaluation. Email remains the smallest class, with only 8 pieces in the whole dataset.

On USTC-TFC2016, the 3,000-packet samples were produced by cutting the round 1 converted files at 3,000 packets each, which avoids repeating the long conversion; on a test piece, this was verified to give byte-identical samples to slicing the pcap and converting it. This gave 1,939 samples, and preprocessing produced 1,732 train and 204 test flows. Three Geodo samples were dropped by the authors' own split_flow because they contain no usable payload packets; every other sample was used. Facetime now has 1 training flow (it had none in round 1).

### 2.2 RBLJAN on USTC-TFC2016: a wider run

Round 1 used a spread sample of 2 converted pieces per class with a cap of 10,000 packets per class. This run used 8 pieces per class (144 files; small classes taken whole) with the cap raised to 20,000 packets per class, giving 368,000 packets in total, split 294,400 train / 36,800 validation / 36,800 test with the same seed and the same settings. Training stopped early at epoch 27; the best validation macro F1 was 0.9212 at epoch 26, and that state was restored for the test.

### 2.3 What did not change

The authors' MH-Net code and README settings, the seed (32), the authors' split rule (test = first int(n/10)+1 samples per class), the test method (point 15), and the RBLJAN implementation and its settings are all unchanged from round 1. Because the split rule is unchanged, the test sets grew with the data (54 to 165 flows on ISCX-VPN, 79 to 204 on USTC-TFC2016), so the round 2 scores are measured on larger test sets, not on easier ones.

## 3. Results

### 3.1 MH-Net on ISCX-VPN

Training ran the full 20 epochs; the final training accuracy was 1.000 and packet accuracy 0.999. At flow level (165 test flows), accuracy is **0.9818**, weighted precision 0.9773 and macro precision 0.7960 (Table 1). At packet level (2,472 packets), accuracy is 0.9705, weighted precision 0.9656 (Table 2). There are exactly 3 flow errors: the single Email test flow (Email has only 7 training flows and was never predicted), one File flow and one Streaming flow. P2P, evaluated for the first time, is perfect at flow level.

**Table 1: MH-Net on ISCX-VPN, flow level (165 test flows)**

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Chat | 0.8000 | 1.0000 | 0.8889 | 4 |
| Email | 0.0000 | 0.0000 | 0.0000 | 1 |
| File | 1.0000 | 0.9231 | 0.9600 | 13 |
| P2P | 1.0000 | 1.0000 | 1.0000 | 15 |
| Streaming | 1.0000 | 0.9804 | 0.9901 | 51 |
| VoIP | 0.9759 | 1.0000 | 0.9878 | 81 |

**Table 2: MH-Net on ISCX-VPN, packet level (2,472 test packets)**

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Chat | 0.7419 | 0.7667 | 0.7541 | 60 |
| Email | 0.0000 | 0.0000 | 0.0000 | 15 |
| File | 0.9714 | 0.8718 | 0.9189 | 195 |
| P2P | 0.9910 | 0.9910 | 0.9910 | 222 |
| Streaming | 0.9869 | 0.9830 | 0.9849 | 765 |
| VoIP | 0.9696 | 0.9967 | 0.9830 | 1215 |

### 3.2 MH-Net on USTC-TFC2016

Training ran the full 20 epochs; the final training accuracy was 0.997 and packet accuracy 0.988. At flow level (204 test flows), accuracy is **0.9706**, weighted precision 0.9683 and macro precision 0.8405 (Table 3). At packet level (3,056 packets), accuracy is 0.9437, weighted precision 0.9417 (Table 4). There are exactly 6 flow errors: the single test flows of BitTorrent, Facetime and Gmail, and 3 of the 17 Neris flows. Outlook and Skype, which scored 0 in round 1, are now classified correctly. Facetime has a training flow this time, but its single test flow is still missed; with 2 samples in total, that class remains a data problem rather than a modelling result.

**Table 3: MH-Net on USTC-TFC2016, flow level (204 test flows)**

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| BitTorrent | 0.0000 | 0.0000 | 0.0000 | 1 |
| Facetime | 0.0000 | 0.0000 | 0.0000 | 1 |
| FTP | 1.0000 | 1.0000 | 1.0000 | 13 |
| Gmail | 0.0000 | 0.0000 | 0.0000 | 1 |
| MySQL | 1.0000 | 1.0000 | 1.0000 | 7 |
| Outlook | 1.0000 | 1.0000 | 1.0000 | 1 |
| Skype | 1.0000 | 1.0000 | 1.0000 | 1 |
| SMB | 1.0000 | 1.0000 | 1.0000 | 32 |
| Weibo | 0.9762 | 1.0000 | 0.9880 | 41 |
| WorldOfWarcraft | 1.0000 | 1.0000 | 1.0000 | 5 |
| Cridex | 1.0000 | 1.0000 | 1.0000 | 16 |
| Geodo | 1.0000 | 1.0000 | 1.0000 | 9 |
| Htbot | 1.0000 | 1.0000 | 1.0000 | 6 |
| Miuref | 1.0000 | 1.0000 | 1.0000 | 4 |
| Neris | 1.0000 | 0.8235 | 0.9032 | 17 |
| Nsis-ay | 1.0000 | 1.0000 | 1.0000 | 12 |
| Shifu | 1.0000 | 1.0000 | 1.0000 | 17 |
| Tinba | 1.0000 | 1.0000 | 1.0000 | 1 |
| Virut | 0.8333 | 1.0000 | 0.9091 | 15 |
| Zeus | 1.0000 | 1.0000 | 1.0000 | 4 |

**Table 4: MH-Net on USTC-TFC2016, packet level (3,056 test packets)**

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| BitTorrent | 0.3750 | 0.2000 | 0.2609 | 15 |
| Facetime | 0.0000 | 0.0000 | 0.0000 | 15 |
| FTP | 1.0000 | 1.0000 | 1.0000 | 195 |
| Gmail | 0.1739 | 0.2667 | 0.2105 | 15 |
| MySQL | 1.0000 | 1.0000 | 1.0000 | 105 |
| Outlook | 0.5556 | 0.3333 | 0.4167 | 15 |
| Skype | 1.0000 | 0.4000 | 0.5714 | 15 |
| SMB | 0.9696 | 0.9958 | 0.9825 | 480 |
| Weibo | 0.9429 | 0.9935 | 0.9675 | 615 |
| WorldOfWarcraft | 1.0000 | 1.0000 | 1.0000 | 75 |
| Cridex | 1.0000 | 1.0000 | 1.0000 | 240 |
| Geodo | 1.0000 | 0.9926 | 0.9963 | 135 |
| Htbot | 0.9655 | 0.9767 | 0.9711 | 86 |
| Miuref | 0.9836 | 1.0000 | 0.9917 | 60 |
| Neris | 0.9198 | 0.7647 | 0.8351 | 255 |
| Nsis-ay | 0.9548 | 0.9389 | 0.9468 | 180 |
| Shifu | 0.9961 | 1.0000 | 0.9980 | 255 |
| Tinba | 1.0000 | 1.0000 | 1.0000 | 15 |
| Virut | 0.7707 | 0.9111 | 0.8350 | 225 |
| Zeus | 1.0000 | 0.7500 | 0.8571 | 60 |

### 3.3 RBLJAN on USTC-TFC2016

On the test set (36,800 packets), accuracy is **0.9320**, macro precision 0.9256 and weighted precision 0.9330 (Table 5). The weakest classes are the same benign group as in round 1 (BitTorrent, Outlook, Skype, Gmail), and all of them improved; the malware families remain at 0.97 or better, most of them near 1.0000. The round 1 caveat still applies: this is packet-level classification with a random packet split, so packets from the same sessions appear in train and test, and these scores are not comparable to the MH-Net flow-level scores.

**Table 5: RBLJAN on USTC-TFC2016, packet level (36,800 test packets)**

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| BitTorrent | 0.6730 | 0.5873 | 0.6273 | 1500 |
| Facetime | 1.0000 | 1.0000 | 1.0000 | 600 |
| FTP | 0.9768 | 0.9885 | 0.9826 | 2000 |
| Gmail | 0.7404 | 0.7530 | 0.7467 | 2000 |
| MySQL | 0.9896 | 0.9945 | 0.9920 | 2000 |
| Outlook | 0.6710 | 0.8227 | 0.7391 | 1500 |
| Skype | 0.7699 | 0.6942 | 0.7301 | 1200 |
| SMB | 0.9964 | 0.9775 | 0.9869 | 2000 |
| Weibo | 0.9845 | 0.9515 | 0.9677 | 2000 |
| WorldOfWarcraft | 0.9910 | 0.9935 | 0.9923 | 2000 |
| Cridex | 1.0000 | 0.9730 | 0.9863 | 2000 |
| Geodo | 1.0000 | 0.9985 | 0.9992 | 2000 |
| Htbot | 0.9995 | 0.9980 | 0.9987 | 2000 |
| Miuref | 0.9703 | 0.9980 | 0.9840 | 2000 |
| Neris | 0.8658 | 0.9035 | 0.8843 | 2000 |
| Nsis-ay | 0.9949 | 0.9720 | 0.9833 | 2000 |
| Shifu | 0.9975 | 0.9990 | 0.9983 | 2000 |
| Tinba | 0.9970 | 0.9980 | 0.9975 | 2000 |
| Virut | 0.8944 | 0.8770 | 0.8856 | 2000 |
| Zeus | 0.9995 | 0.9985 | 0.9990 | 2000 |

### 3.4 Summary: round 1 and round 2

Table 6 compares the headline results of round 1 (29 November 2026) and round 2 (2 December 2026).

**Table 6: Headline results, round 1 and round 2**

| Method | Dataset | Level | Round 1 | Round 2 |
|---|---|---|---|---|
| MH-Net | ISCX-VPN | flow | 0.9444 (54 flows) | 0.9818 (165 flows) |
| MH-Net | USTC-TFC2016 | flow | 0.8861 (79 flows) | 0.9706 (204 flows) |
| RBLJAN | ISCX-VPN | packet | 0.9995 (8,594 packets) | not rerun, already above target |
| RBLJAN | USTC-TFC2016 | packet | 0.9103 (19,600 packets) | 0.9320 (36,800 packets) |

## 4. Discussion

The improvement came from data volume, not from any change to the methods. In round 1, the flow-level test sets were small (54 and 79 flows) and several classes had between zero and three training flows; at that size, a handful of starved classes decides the headline number. With roughly three times as many flows per class, the well-represented classes are essentially perfect, and the remaining errors are exactly the classes where the source datasets contain almost no traffic: on ISCX-VPN, Email has 8 pieces in total; on USTC-TFC2016, BitTorrent, Gmail and Facetime have 5, 9 and 2 samples in total. No slicing can create data that is not in the dataset, so these classes set a floor under the macro averages, while the weighted averages and the headline accuracies reflect the test distributions as they are. One practical note: the USTC-TFC2016 training at this size needs more system memory than a standard Colab runtime provides (it was stopped by memory limits there), so it was run on a Kaggle GPU session with 30 GB of RAM; the ISCX-VPN training ran on a Colab Tesla T4 as in round 1. The environment and library versions are otherwise the same as in round 1.

## 5. Reproducibility

- Code, this addendum and all result tables: https://github.com/BadarIjaz/mhnet-rbljan-reproduction
- ISCX-VPN 3,000-packet pieces, converted files and preprocessing outputs: Google Drive folders iscx_pieces3k_backup and iscx3k_results_backup, verified after flush and remount.
- ISCX-VPN round 2 checkpoint and training log: Google Drive folder iscx3k_training_backup, verified by listing.
- USTC-TFC2016 3,000-packet samples and preprocessing outputs: Kaggle dataset ibadrii/ustc-tfc-improvement-3k, verified by reading the files back in a fresh session.
- USTC-TFC2016 round 2 checkpoint and training and test logs: Kaggle dataset ibadrii/ustc3k-training-outputs.

## 6. Conclusions

Both MH-Net flow-level accuracies are now above 97%: 0.9818 on ISCX-VPN and 0.9706 on USTC-TFC2016, measured on larger test sets than in round 1 and with no change to the methods, their settings, or the split and test rules. RBLJAN on USTC-TFC2016 improved from 0.9103 to 0.9320 with a wider training sample. The remaining errors are concentrated in classes for which the source datasets contain only a few samples, and they are listed class by class in Section 3 so that the results can be judged on the full picture.

## References

[1] X. Xiao, S. Wang, G. Hu, Q. Li, K. Mao, X. Luo, B. Zhang and S. Xia, "RBLJAN: Robust Byte-Label Joint Attention Network for Network Traffic Classification", IEEE Transactions on Dependable and Secure Computing, Vol. 22, No. 3, May/June 2025, pp. 2161-2178, DOI 10.1109/TDSC.2024.3478838.

[2] "Revolutionizing Encrypted Traffic Classification with MH-Net: A Multi-View Heterogeneous Graph Model", Proceedings of the AAAI Conference on Artificial Intelligence (AAAI), 2025. Official code: https://github.com/ViktorAxelsen/MH-Net
