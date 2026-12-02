# RBLJAN on USTC-TFC, improvement round (3,000-packet chunks, wider run)

Run: 2026-12-02, Kaggle notebook USTC_MHNet_Training_GPU (Tesla T4), Cell 4 re-run after the first attempt was interrupted at epoch 19 by a tab reload.
Implementation: rbljan_classifier.py (from-paper reimplementation, 15,441 bytes, same code as round 1 and the GitHub repo).
Data: spread sample of 8 chunks per class from the 3,000-packet chunked dataset ibadrii/ustc-tfc-improvement-3k (small classes taken whole: BitTorrent 5 chunks, Facetime 2, Outlook 5, Skype 4, Tinba 8, Gmail 8 of 9), staged to /kaggle/working/rbljan_ustc_data, 144 files.
Cap: 20,000 packets per class (round 1 used 2 pieces per class, cap 10,000).
Total packets: 368,000. Split (seed 32): train 294,400 / validation 36,800 / test 36,800.
Training: Adam lr 0.001, batch 256, max 30 epochs, early stopping on validation macro F1 (patience 5). Early stopping at epoch 27; best validation macro F1 0.9212 (epoch 26), best state restored for the test.

## Test results (36,800 packets)

Accuracy: 0.9320 (round 1: 0.9103)
Macro avg: precision 0.9256, recall 0.9239, F1 0.9240
Weighted avg: precision 0.9330, recall 0.9320, F1 0.9319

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

Weakest classes: BitTorrent (recall 0.5873, only 15,000 packets available in the whole class), Outlook (precision 0.6710), Skype, Gmail. Same weak group as round 1, all improved.

Honest framing (must stay): packet-level random split, packets from the same sessions appear in train and test, so these scores are not comparable to flow-level numbers.

Provenance: the run's own results file (rbljan_ustc3k_results.txt) was lost when the old Kaggle session ended; the complete printed output in the notebook's Cell 4 is the record, read back from the page by the browser task on 2026-12-02 06:45 PKT. Macro avg values here (0.9256 / 0.9239 / 0.9240) are the page-read values and correct the slightly different figures read from a screenshot earlier that night.
