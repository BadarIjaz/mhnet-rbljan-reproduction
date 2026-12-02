# MH-Net on ISCX-VPN, Improvement Round (3,000-packet slicing) - Results

Run: 2026-12-01, Colab Tesla T4, authors' official code (ViktorAxelsen/MH-Net), README flags,
prefix exp_train, 20 epochs. Training executed 2h 45m 54s, finished about 17:49 PKT.
Final training lines (epoch 19, per-batch snapshots): acc 1.000, acc_packet 0.999.

Data: 1,628 pieces at 3,000 packets; preprocessing train 1,463 / test 165 (authors' split rule).
Per-class test support: Chat 4, Email 1, File 13, P2P 15, Streaming 51, VoIP 81.

Checkpoint: bit_and_normal_iscx_multimodal_Hetero_1_4_batch_exp_train.pth (746 MiB, about 782 MB),
saved by train_new.py under results/official_hetro/res_iscx_vpn/. Backed up with train_iscx3k.log
(634K) to Drive VPN-PCAPS/iscx3k_training_backup; verified by Drive listing, sizes match
(flush/remount recount not done on this copy).

## Flow-level test (165 flows): accuracy 0.9818 (round 1: 0.9444) - ABOVE the 97% target

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Chat | 0.8000 | 1.0000 | 0.8889 | 4 |
| Email | 0.0000 | 0.0000 | 0.0000 | 1 |
| File | 1.0000 | 0.9231 | 0.9600 | 13 |
| P2P | 1.0000 | 1.0000 | 1.0000 | 15 |
| Streaming | 1.0000 | 0.9804 | 0.9901 | 51 |
| VoIP | 0.9759 | 1.0000 | 0.9878 | 81 |
| macro avg | 0.7960 | 0.8172 | 0.8045 | 165 |
| weighted avg | 0.9773 | 0.9818 | 0.9790 | 165 |

3 errors of 165: the single Email test flow (Email never predicted; only 7 training flows),
1 File, 1 Streaming.

## Packet-level test (2,472 packets): accuracy 0.9705 (round 1: 0.9222)

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Chat | 0.7419 | 0.7667 | 0.7541 | 60 |
| Email | 0.0000 | 0.0000 | 0.0000 | 15 |
| File | 0.9714 | 0.8718 | 0.9189 | 195 |
| P2P | 0.9910 | 0.9910 | 0.9910 | 222 |
| Streaming | 0.9869 | 0.9830 | 0.9849 | 765 |
| VoIP | 0.9696 | 0.9967 | 0.9830 | 1215 |
| macro avg | 0.7768 | 0.7682 | 0.7720 | 2472 |
| weighted avg | 0.9656 | 0.9705 | 0.9677 | 2472 |

Notes: P2P evaluated for the first time (absent in round 1) and scored perfectly at flow level.
Email remains the one starved class (8 pieces total in the source data).
