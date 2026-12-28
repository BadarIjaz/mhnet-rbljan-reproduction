# Reproduction of Figure 5, Subgraphs (3) and (4), of the RBLJAN Paper

Robustness on USTC-TFC2016 and ISCX-VPN
Muhammad Badar Ijaz, December 2026

## 1. Task and protocol

This report examines whether subgraphs (3) USTC-TFC and (4) ISCX-VPN of
Figure 5 in the RBLJAN paper (IEEE TDSC, 2025) can be reproduced
experimentally, as part of independent research on adversarial robustness of encrypted traffic classification models. Figure 5 measures robustness: uniformly random bytes of
lengths 0, 25, 50, ..., 500 are inserted between the header and the payload
of each test packet, and accuracy is plotted against the injected length.
The packet format follows the paper: header unified to 50 bytes, payload to
1450 bytes, the adversarial packet truncated back to 1500 bytes in total.

## 2. Method

RBLJAN is my reimplementation of the paper's classifier, unchanged from the
earlier rounds. For this task I added the paper's adversarial training
(Sections III-D and III-E): an inner generator that produces candidate byte
slices, a selection step (Eq. 12, with the slice length capped at the
evaluated range of 500 instead of the full packet length), the generator
loss of Eq. 13, and the alternating training loop of Algorithm 1. During
generator training only, the inserted slice enters the classifier through a
soft byte embedding, so the generator receives gradients; the classifier
itself is always trained and evaluated on hard bytes. These are the only
adaptations, and they are documented in the code.

For comparison, the same classifier was also trained without adversarial
training (the plain model) on identical data, splits and seed. Its curve
shows what happens to the same network without the robustness training.
The paper's twelve baseline methods were not reproduced; the reproduction
covers RBLJAN's own behaviour, with the plain model as the control.

Data staging is identical to the earlier rounds. USTC-TFC2016: 368,000
packets, split 294,400 / 36,800 / 36,800. ISCX-VPN: 85,939 packets, split
68,751 / 8,594 / 8,594 (P2P has no usable packets, as in round 1). Seed 32
throughout.

## 3. Results: (3) USTC-TFC

The adversarially trained model was swept at its best checkpoint after
5 epochs of adversarial training (best checkpoint at epoch 4, validation
accuracy 0.8997). The plain model reached a test accuracy of 0.9344.

| Bytes | RBLJAN (adversarial) | RBLJAN (plain) |
|---|---|---|
| 0 | 0.9003 | 0.9344 |
| 25 | 0.8948 | 0.8322 |
| 50 | 0.8940 | 0.8267 |
| 75 | 0.8952 | 0.8183 |
| 100 | 0.8939 | 0.8147 |
| 125 | 0.8937 | 0.8110 |
| 150 | 0.8932 | 0.8034 |
| 175 | 0.8933 | 0.8061 |
| 200 | 0.8932 | 0.8080 |
| 225 | 0.8935 | 0.8037 |
| 250 | 0.8927 | 0.8019 |
| 275 | 0.8925 | 0.8004 |
| 300 | 0.8927 | 0.7921 |
| 325 | 0.8951 | 0.7963 |
| 350 | 0.8927 | 0.7937 |
| 375 | 0.8916 | 0.7958 |
| 400 | 0.8946 | 0.7882 |
| 425 | 0.8920 | 0.7930 |
| 450 | 0.8916 | 0.7911 |
| 475 | 0.8915 | 0.7854 |
| 500 | 0.8912 | 0.7819 |

The plain model starts higher but is fragile: it loses about 10 points at
only 25 injected bytes and falls to 0.7819 at 500 bytes. The adversarially
trained model stays between 0.8912 and 0.9003 across all lengths, a total
drop of about 0.009. The curves cross between 0 and 25 bytes: the
adversarial model is already ahead at the first injected length.

## 4. Results: (4) ISCX-VPN

The adversarially trained model was swept at its best checkpoint
(epoch 9, validation accuracy 0.9992). The plain model reached a test
accuracy of 0.9997.

| Bytes | RBLJAN (adversarial) | RBLJAN (plain) |
|---|---|---|
| 0 | 0.9995 | 0.9997 |
| 25 | 0.9994 | 0.9987 |
| 50 | 0.9994 | 0.9991 |
| 75 | 0.9995 | 0.9995 |
| 100 | 0.9993 | 0.9994 |
| 125 | 0.9995 | 0.9997 |
| 150 | 0.9995 | 0.9995 |
| 175 | 0.9994 | 0.9995 |
| 200 | 0.9995 | 0.9997 |
| 225 | 0.9994 | 0.9997 |
| 250 | 0.9994 | 0.9998 |
| 275 | 0.9994 | 0.9997 |
| 300 | 0.9994 | 0.9998 |
| 325 | 0.9994 | 0.9995 |
| 350 | 0.9994 | 0.9997 |
| 375 | 0.9995 | 0.9997 |
| 400 | 0.9995 | 0.9997 |
| 425 | 0.9993 | 0.9995 |
| 450 | 0.9995 | 0.9995 |
| 475 | 0.9997 | 0.9997 |
| 500 | 0.9995 | 0.9995 |

On ISCX-VPN both models sit near the ceiling, so the contrast is small:
the adversarial model is the flatter of the two (range 0.9993 to 0.9997),
while the plain model dips to 0.9987 at 25 bytes.

## 5. Notes and limitations

- The USTC adversarial model was trained for 5 epochs (best checkpoint at
  epoch 4), against 27 epochs for the plain model. Its clean accuracy
  (0.9003) is below the plain model's clean accuracy and below the level
  of the paper's curve (above 0.95), while its flatness matches the
  paper's behaviour. An earlier 2-epoch checkpoint scored 0.8671 clean, so
  the added epochs raised the level as expected; more adversarial epochs
  are expected to raise it further. That expectation is a judgement, not
  a measured result, and the training can be continued on request.
- The ISCX adversarial training run was cut off in epoch 10 by a runtime
  disconnect; the epoch 9 best checkpoint had already been saved and is
  what was swept.
- All results use a single split with seed 32, the same protocol as the
  earlier rounds.

## 6. Files

- Figure: Figure5_subgraphs_3_4.png and .pdf (the two subgraphs, both
  models on each).
- Data: the four sweep CSV files (one per model per dataset).
- Code: https://github.com/BadarIjaz/mhnet-rbljan-reproduction
  (rbljan_robust.py: adversarial training, sweep and plot modes).
- Checkpoints and raw sweep outputs: Kaggle dataset
  ibadrii/rbljan-fig5-outputs (USTC) and Google Drive backup (ISCX).
