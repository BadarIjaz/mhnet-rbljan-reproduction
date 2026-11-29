# RBLJAN on ISCX-VPN: verified results (2026-11-29)

Run: Colab T4 GPU (device: cuda), mhnet env python, script
rbljan_classifier.py --dataset iscx-vpn --data-root /content/rbljan_iscx_data
--out /content/rbljan_iscx. Data root: up to 4 npz per class spread across
the class from Drive converted_small_backup (20 npz total), then the
script's per-class cap of 20,000 packets. Empty-payload packets discarded
(legitimate-traffic task rule). One fixed 80/10/10 split, seed 32.

Packets per class: Chat 13288, Email 12651, File 20000, P2P 0,
Streaming 20000, VoIP 20000. Total 85939.
Split train/val/test: 68751 / 8594 / 8594.

Training: early stopping at epoch 15 (patience 5 on val macro F1).
Val acc rose 0.9664 (epoch 1) to 0.9989 (epoch 10, best).

TEST (8,594 packets): accuracy **0.9995**

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Chat | 1.0000 | 1.0000 | 1.0000 | 1329 |
| Email | 1.0000 | 0.9992 | 0.9996 | 1265 |
| File | 0.9985 | 1.0000 | 0.9993 | 2000 |
| Streaming | 0.9995 | 0.9985 | 0.9990 | 2000 |
| VoIP | 1.0000 | 1.0000 | 1.0000 | 2000 |
| macro avg | 0.9996 | 0.9995 | 0.9996 | 8594 |
| weighted avg | 0.9995 | 0.9995 | 0.9995 | 8594 |

Honest framing for the report: this is PACKET-level classification with a
random packet split, so packets from the same original sessions appear in
both train and test; packet-level scores are therefore much higher than
flow-level scores and are not comparable to the MH-Net flow numbers.
P2P absent (0 packets), 5 of 6 classes evaluated.
Results + log copied by the run cell to Drive iscx_training_backup/
(rbljan_iscx_results.txt, rbljan_iscx.log).
