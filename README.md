# MH-Net and RBLJAN Reproduction on ISCX-VPN and USTC-TFC2016

Independent research on adversarial robustness of encrypted traffic classification models.

Reproduction of two published encrypted-traffic classification methods on two public datasets, with accuracy and precision measured on held-out test data.

- MH-Net: "Revolutionizing Encrypted Traffic Classification with MH-Net: A Multi-View Heterogeneous Graph Model", AAAI 2025. Official code: https://github.com/ViktorAxelsen/MH-Net
- RBLJAN: "RBLJAN: Robust Byte-Label Joint Attention Network for Network Traffic Classification", IEEE Transactions on Dependable and Secure Computing, 2025. No official public code exists, so `rbljan_classifier.py` in this repository is a from-paper reimplementation.

## Results

| Method | Dataset | Level | Test size | Accuracy | Weighted precision |
|---|---|---|---|---|---|
| MH-Net | ISCX-VPN | flow | 54 flows | 0.9444 | 0.9543 |
| RBLJAN | ISCX-VPN | packet | 8,594 packets | 0.9995 | 0.9995 |
| MH-Net | USTC-TFC2016 | flow | 79 flows | 0.8861 | 0.8891 |
| RBLJAN | USTC-TFC2016 | packet | 19,600 packets | 0.9103 | 0.9109 |

Full per-class tables are in `report.md` and in the `results` folder.

## Honest caveats

- The RBLJAN scores are packet-level with a random packet split, so packets from the same sessions appear in both train and test. They are not comparable to the MH-Net flow-level scores.
- ISCX-VPN: the P2P class has zero usable samples under the authors' preprocessing, so 5 of 6 classes are evaluated.
- USTC-TFC2016: the Facetime class has no MH-Net training sample under the authors' split rule (its single flow fell in the test split), so MH-Net never predicts it. At packet level, RBLJAN scores Facetime 1.0000.
- Data preparation: the authors' preprocessing discards any file over 10,000 packets as one anomalous flow, so every pcap was cut into 9,000-packet pieces before conversion. No method code was changed for this. The two small robustness patches to pcap2npy.py (skip unparsable packets, skip already converted files) are described in the report.

## Contents

- `report.md`: the full test report
- `rbljan_classifier.py`: the RBLJAN reimplementation (PyTorch)
- `results/`: the four verified result tables

## Environment

Python 3.8, PyTorch 1.12.1, DGL 1.1.1, CUDA 11.3, Tesla T4 GPU. MH-Net was run with the authors' official code and README settings.

## Data

- ISCX VPN-nonVPN 2016 (public dataset)
- USTC-TFC2016. The converted 9,000-packet pieces and the preprocessing outputs are stored at https://www.kaggle.com/datasets/ibadrii/ustc-tfc-mhnet-working
