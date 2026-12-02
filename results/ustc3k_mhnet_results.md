# MH-Net on USTC-TFC, improvement round (3,000-packet chunks)

Run: 2026-12-02, Kaggle notebook USTC_MHNet_Training_GPU (Tesla T4 x2, 30 GB RAM session).
Method: authors' official code (ViktorAxelsen/MH-Net), same README flags and authors' split rule as round 1; USTCTFCConfig and dispatch patch as documented. Data: 1,939 chunks of 3,000 packets (chunked from the round-1 converted npz), preprocessed to train 1,732 / test 204 flows. 3 Geodo chunks dropped by the authors' own split_flow (no usable payload packets).
Training: 20 epochs, 2h 53m 15s (started 06:43 PKT, finished 09:36 PKT). Final epoch 19: acc 0.997, acc_packet 0.988.
Checkpoint: bit_and_normal_ustc_multimodal_Hetero_1_4_batch_exp_train.pth, 781,972,633 bytes.

## Test results, flow level (204 flows)

Accuracy: 0.9706 (round 1: 0.8861). Above the 97% target (198 of 204 correct, 6 errors).
Macro avg: precision 0.8405, recall 0.8412, F1 0.8400
Weighted avg: precision 0.9683, recall 0.9706, F1 0.9681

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

The 6 flow errors: the single test flows of BitTorrent, Facetime and Gmail (each class has only 4-8 training flows), and 3 of 17 Neris flows. Outlook and Skype, missed in round 1, are now correct.

## Test results, packet level (3,056 packets)

Accuracy: 0.9437 (round 1: 0.8608)
Macro avg: precision 0.8304, recall 0.7762, F1 0.7920
Weighted avg: precision 0.9417, recall 0.9437, F1 0.9402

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

## Backup status (2026-12-02)

PERMANENT: Kaggle dataset ibadrii/ustc3k-training-outputs ("Initial release / Successful") holds the checkpoint (781,972,633 bytes) plus train_ustc3k_kaggle.log (778,069) and test_ustc3k_kaggle.log (7,848).
NOT saved: the notebook Save Version failed twice with a Kaggle draft conflict (ConcurrencyViolation, the same "modified in another location" conflict seen at 06:54 PKT); the page was not refreshed, per orders. The dataset push makes the outputs safe regardless.
NOT done: Drive upload of the two logs (the notebook Output panel would not expand for the download step). The logs are safe in the dataset above.
