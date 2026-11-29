# MH-Net on ISCX-VPN: verified results (2026-11-29)

Run: Colab T4 GPU, mhnet env (PyTorch 1.12.1, DGL 1.1.1+cu113).
Config paths rewritten (57 paths) from /data1/yhd/code/code/CLE-TFE/ to
/content/MH-Net/results/. Training: train_new.py --dataset iscx-vpn
--prefix exp_train with the README ISCX flags, MAX_EPOCH 20, seed 32.
Training finished: epoch 19 (last), train acc 1.000, acc_packet 0.999,
loss 43.5 -> 28.87.

Checkpoint: bit_and_normal_iscx_multimodal_Hetero_1_4_batch_exp_train.pth
781,829,017 bytes, backed up to Drive VPN-PCAPS/iscx_training_backup/
(res_iscx_vpn/ + train_iscx.log + test_iscx.log), verified after remount.

Data: 505 flows (9,000-packet pieces), train 451 / test 54.
Per-class test support: Chat 2, Email 1, File 5, P2P 0, Streaming 18,
VoIP 28. P2P has zero samples, so evaluation covers 5 of 6 classes.

## Test (test_new.py --dataset iscx-vpn --prefix exp_train, point 15)

FLOW level (54 flows): accuracy **0.9444**

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Chat | 0.5000 | 0.5000 | 0.5000 | 2 |
| Email | 0.5000 | 1.0000 | 0.6667 | 1 |
| File | 1.0000 | 0.6000 | 0.7500 | 5 |
| Streaming | 1.0000 | 1.0000 | 1.0000 | 18 |
| VoIP | 0.9655 | 1.0000 | 0.9825 | 28 |
| macro avg | 0.7931 | 0.8200 | 0.7798 | 54 |
| weighted avg | 0.9543 | 0.9444 | 0.9431 | 54 |

PACKET level (810 = 54 flows x 15 packets): accuracy **0.9222**

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Chat | 0.7059 | 0.4000 | 0.5106 | 30 |
| Email | 1.0000 | 0.7333 | 0.8462 | 15 |
| File | 0.8723 | 0.5467 | 0.6721 | 75 |
| Streaming | 0.9779 | 0.9815 | 0.9797 | 270 |
| VoIP | 0.9009 | 0.9952 | 0.9457 | 420 |
| macro avg | 0.8914 | 0.7313 | 0.7909 | 810 |
| weighted avg | 0.9185 | 0.9222 | 0.9137 | 810 |
