"""
RBLJAN packet-level classifier, reimplemented from the paper:
"RBLJAN: Robust Byte-Label Joint Attention Network for Network Traffic
Classification", IEEE Transactions on Dependable and Secure Computing,
Vol. 22, No. 3, May/June 2025, DOI 10.1109/TDSC.2024.3478838.
Authors: Xi Xiao, Shuo Wang, Guangwu Hu, Qing Li, Kelong Mao, Xiapu Luo,
Bin Zhang, Shutao Xia.

No official public code exists for RBLJAN, so this is a from-paper
reimplementation built for a reproduction test. Settings follow the
paper's Section IV-A: embedding dim E = 256, header byte unit 17,
payload byte unit 65, convolution kernels K = 8, lambda = 0.1, focal
loss gamma = 2 with alpha = 1 - class frequency, Adam lr 0.001,
batch 256, dropout 0.5, early stopping on validation F1 (patience 5).

Documented adaptations (also stated in the test report):
- One fixed 80/10/10 train/val/test split instead of the paper's
  10-fold cross-validation (time limit).
- Label attention group count s = 10 (the paper leaves s open).
- Byte attention scores are averaged over labels to get one attention
  weight per byte unit; label attention uses group means of the
  similarity matrix followed by two fully connected layers.
- Byte extraction is shared with the MH-Net pipeline: samples are
  built from the per-packet header/payload byte lists stored by
  pcap2npy.py in .npz files, truncated/padded to 50 (header) and
  1450 (payload) with the special value 256, so the byte vocabulary
  is 257. The paper's masking rules are applied as far as the stored
  fields allow.
- ISCX-VPN (a legitimate-traffic task in the paper's terms): packets
  with empty payload are discarded, as the paper prescribes.
  USTC-TFC (a malware task): empty-payload packets are kept.

Usage:
  python rbljan_classifier.py --dataset iscx-vpn \
      --data-root /content/datasets/iscx_vpn --out rbljan_iscx
  python rbljan_classifier.py --dataset ustc-tfc \
      --data-root /kaggle/working/datasets/ustc_tfc --out rbljan_ustc
"""

import argparse
import json
import math
import os
import random

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset

HEADER_LEN = 50
PAYLOAD_LEN = 1450
PAD_VALUE = 256
VOCAB = 257
EMB_DIM = 256
HEADER_UNIT = 17
PAYLOAD_UNIT = 65
KERNELS = 8
LAMBDA_REG = 0.1
LABEL_GROUPS = 10
DROPOUT = 0.5

CLASS_MAPS = {
    "iscx-vpn": ["Chat", "Email", "File", "P2P", "Streaming", "VoIP"],
    "ustc-tfc": [
        "BitTorrent", "Facetime", "FTP", "Gmail", "MySQL", "Outlook",
        "Skype", "SMB", "Weibo", "WorldOfWarcraft", "Cridex", "Geodo",
        "Htbot", "Miuref", "Neris", "Nsis-ay", "Shifu", "Tinba",
        "Virut", "Zeus",
    ],
}


def pad_or_truncate(seq, length):
    seq = list(seq)[:length]
    if len(seq) < length:
        seq = seq + [PAD_VALUE] * (length - len(seq))
    return seq


def load_samples(data_root, class_names, keep_empty_payload, max_per_class, seed):
    """Read pcap2npy .npz files and build packet-level samples."""
    rng = random.Random(seed)
    headers, payloads, labels = [], [], []
    per_class_counts = {}
    for label, cls in enumerate(class_names):
        folder = os.path.join(data_root, cls)
        if not os.path.isdir(folder):
            print("WARNING: missing class folder", folder)
            per_class_counts[cls] = 0
            continue
        class_packets = []
        for fname in sorted(os.listdir(folder)):
            if not fname.endswith(".npz"):
                continue
            data = np.load(os.path.join(folder, fname), allow_pickle=True)
            file_headers = data["header"]
            file_payloads = data["payload"]
            for h, p in zip(file_headers, file_payloads):
                if len(p) == 0 and not keep_empty_payload:
                    continue
                class_packets.append((h, p))
        rng.shuffle(class_packets)
        if max_per_class > 0:
            class_packets = class_packets[:max_per_class]
        for h, p in class_packets:
            headers.append(pad_or_truncate(h, HEADER_LEN))
            payloads.append(pad_or_truncate(p, PAYLOAD_LEN))
            labels.append(label)
        per_class_counts[cls] = len(class_packets)
        print(cls, "packets:", len(class_packets))
    headers = np.asarray(headers, dtype=np.int64)
    payloads = np.asarray(payloads, dtype=np.int64)
    labels = np.asarray(labels, dtype=np.int64)
    return headers, payloads, labels, per_class_counts


def stratified_split(labels, num_classes, seed):
    """One fixed 80/10/10 split, stratified by class."""
    rng = np.random.RandomState(seed)
    train_idx, val_idx, test_idx = [], [], []
    for c in range(num_classes):
        idx = np.where(labels == c)[0]
        rng.shuffle(idx)
        n = len(idx)
        n_test = max(1, int(round(n * 0.1))) if n >= 3 else 0
        n_val = max(1, int(round(n * 0.1))) if n >= 3 else 0
        test_idx.extend(idx[:n_test])
        val_idx.extend(idx[n_test:n_test + n_val])
        train_idx.extend(idx[n_test + n_val:])
    return (np.asarray(train_idx), np.asarray(val_idx),
            np.asarray(test_idx))


class PacketDataset(Dataset):
    def __init__(self, headers, payloads, labels, idx):
        self.headers = headers[idx]
        self.payloads = payloads[idx]
        self.labels = labels[idx]

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, i):
        return (torch.from_numpy(self.headers[i]),
                torch.from_numpy(self.payloads[i]),
                int(self.labels[i]))


def sinusoidal_positions(max_len, dim):
    pe = torch.zeros(max_len, dim)
    position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
    div = torch.exp(torch.arange(0, dim, 2).float()
                    * (-math.log(10000.0) / dim))
    pe[:, 0::2] = torch.sin(position * div)
    pe[:, 1::2] = torch.cos(position * div)
    return pe


class ByteLabelPart(nn.Module):
    """One joint byte-label attention part (header or payload)."""

    def __init__(self, seq_len, unit_len, num_classes):
        super().__init__()
        self.seq_len = seq_len
        self.unit_len = unit_len
        self.num_units = math.ceil(seq_len / unit_len)
        self.byte_embedding = nn.Embedding(VOCAB, EMB_DIM)
        self.label_embedding = nn.Embedding(num_classes, EMB_DIM)
        self.register_buffer("pos", sinusoidal_positions(seq_len, EMB_DIM))
        self.conv = nn.Conv2d(1, KERNELS,
                              kernel_size=(unit_len, 1),
                              stride=(unit_len, 1))
        self.bn = nn.BatchNorm2d(KERNELS)
        self.label_fc1 = nn.Linear(LABEL_GROUPS, LABEL_GROUPS)
        self.label_fc2 = nn.Linear(LABEL_GROUPS, 1)

    def forward(self, x):
        # x: (B, S) byte values
        b = x.size(0)
        byte_vec = self.byte_embedding(x) + self.pos.unsqueeze(0)
        label_vec = self.label_embedding.weight  # (T, E)
        # Cosine similarity matrix G: (B, S, T)
        byte_norm = F.normalize(byte_vec, dim=2)
        label_norm = F.normalize(label_vec, dim=1)
        g = torch.matmul(byte_norm, label_norm.t())

        # Byte attention: units of unit_len consecutive bytes.
        pad_len = self.num_units * self.unit_len - self.seq_len
        g_padded = F.pad(g, (0, 0, 0, pad_len)) if pad_len > 0 else g
        conv_in = g_padded.unsqueeze(1)                   # (B,1,S,T)
        scores = self.conv(conv_in)                       # (B,K,U,T)
        scores = F.relu(self.bn(scores))
        scores = scores.max(dim=1).values                 # (B,U,T)
        unit_score = scores.mean(dim=2)                   # (B,U)
        byte_attn = F.softmax(unit_score, dim=1)          # (B,U)
        byte_padded = F.pad(byte_vec, (0, 0, 0, pad_len)) if pad_len > 0 else byte_vec
        units = byte_padded.view(b, self.num_units, self.unit_len, EMB_DIM)
        unit_vec = units.mean(dim=2)                      # (B,U,E)
        byte_repr = torch.matmul(byte_attn.unsqueeze(1), unit_vec).squeeze(1)

        # Label attention: group means of G over LABEL_GROUPS byte groups.
        group_size = math.ceil(self.seq_len / LABEL_GROUPS)
        gpad = group_size * LABEL_GROUPS - self.seq_len
        g2 = F.pad(g, (0, 0, 0, gpad)) if gpad > 0 else g
        g2 = g2.view(b, LABEL_GROUPS, group_size, -1).mean(dim=2)  # (B,s,T)
        h = F.relu(self.label_fc1(g2.permute(0, 2, 1)))            # (B,T,s)
        label_score = self.label_fc2(h).squeeze(2)                 # (B,T)
        label_attn = F.softmax(label_score, dim=1)                 # (B,T)
        label_repr = torch.matmul(label_attn, label_vec)           # (B,E)
        return byte_repr, label_repr


class RBLJANClassifier(nn.Module):
    def __init__(self, num_classes):
        super().__init__()
        self.header_part = ByteLabelPart(HEADER_LEN, HEADER_UNIT, num_classes)
        self.payload_part = ByteLabelPart(PAYLOAD_LEN, PAYLOAD_UNIT, num_classes)
        self.dropout = nn.Dropout(DROPOUT)
        self.classifier = nn.Linear(4 * EMB_DIM, num_classes)

    def forward(self, header, payload):
        hb, hl = self.header_part(header)
        pb, pl = self.payload_part(payload)
        joint = torch.cat([hb, hl, pb, pl], dim=1)
        return self.classifier(self.dropout(joint))

    def label_regularization_logits(self):
        # Lt_hat = [Lt||Lt||Lt||Lt] for every label t, through the same
        # classification layer (no dropout), as in the paper's L_reg.
        label_vec = self.payload_part.label_embedding.weight
        lt_hat = torch.cat([label_vec] * 4, dim=1)
        return self.classifier(lt_hat)


class FocalLoss(nn.Module):
    def __init__(self, alpha, gamma=2.0):
        super().__init__()
        self.register_buffer("alpha", alpha)
        self.gamma = gamma

    def forward(self, logits, targets):
        logp = F.log_softmax(logits, dim=1)
        p = logp.exp()
        logp_t = logp.gather(1, targets.unsqueeze(1)).squeeze(1)
        p_t = p.gather(1, targets.unsqueeze(1)).squeeze(1)
        alpha_t = self.alpha.gather(0, targets)
        return (-alpha_t * (1 - p_t) ** self.gamma * logp_t).mean()


def evaluate(model, loader, device):
    from sklearn.metrics import accuracy_score, classification_report
    model.eval()
    y_true, y_pred = [], []
    with torch.no_grad():
        for header, payload, label in loader:
            logits = model(header.to(device), payload.to(device))
            y_pred.extend(logits.argmax(dim=1).cpu().numpy())
            y_true.extend(label.numpy())
    acc = accuracy_score(y_true, y_pred)
    report = classification_report(y_true, y_pred, digits=4,
                                   zero_division=0)
    return acc, report, y_true, y_pred


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", required=True,
                        choices=list(CLASS_MAPS.keys()))
    parser.add_argument("--data-root", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch", type=int, default=256)
    parser.add_argument("--lr", type=float, default=0.001)
    parser.add_argument("--max-per-class", type=int, default=20000,
                        help="packet cap per class, 0 means no cap")
    parser.add_argument("--seed", type=int, default=32)
    args = parser.parse_args()

    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("device:", device)

    class_names = CLASS_MAPS[args.dataset]
    num_classes = len(class_names)
    keep_empty = args.dataset == "ustc-tfc"
    headers, payloads, labels, counts = load_samples(
        args.data_root, class_names, keep_empty,
        args.max_per_class, args.seed)
    print("total packets:", len(labels))

    train_idx, val_idx, test_idx = stratified_split(
        labels, num_classes, args.seed)
    print("split train/val/test:", len(train_idx), len(val_idx),
          len(test_idx))

    train_ds = PacketDataset(headers, payloads, labels, train_idx)
    val_ds = PacketDataset(headers, payloads, labels, val_idx)
    test_ds = PacketDataset(headers, payloads, labels, test_idx)
    train_loader = DataLoader(train_ds, batch_size=args.batch,
                              shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=args.batch)
    test_loader = DataLoader(test_ds, batch_size=args.batch)

    freq = np.bincount(labels[train_idx], minlength=num_classes)
    freq = freq / max(1, freq.sum())
    alpha = torch.tensor(1.0 - freq, dtype=torch.float32).to(device)
    focal = FocalLoss(alpha, gamma=2.0)
    ce = nn.CrossEntropyLoss()

    model = RBLJANClassifier(num_classes).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)

    best_f1, best_state, patience = -1.0, None, 0
    for epoch in range(args.epochs):
        model.train()
        total_loss = 0.0
        for header, payload, label in train_loader:
            header, payload, label = (header.to(device),
                                      payload.to(device),
                                      label.to(device))
            logits = model(header, payload)
            loss_pac = focal(logits, label)
            reg_logits = model.label_regularization_logits()
            reg_targets = torch.arange(num_classes, device=device)
            loss_reg = ce(reg_logits, reg_targets)
            loss = loss_pac + LAMBDA_REG * loss_reg
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total_loss += loss.item() * len(label)
        val_acc, _, _, _ = evaluate(model, val_loader, device)
        model.eval()
        y_true, y_pred = [], []
        with torch.no_grad():
            for header, payload, label in val_loader:
                out = model(header.to(device), payload.to(device))
                y_pred.extend(out.argmax(dim=1).cpu().numpy())
                y_true.extend(label.numpy())
        from sklearn.metrics import f1_score
        val_f1 = f1_score(y_true, y_pred, average="macro",
                          zero_division=0)
        print("epoch {} loss {:.4f} val_acc {:.4f} val_macroF1 {:.4f}"
              .format(epoch + 1, total_loss / len(train_ds),
                      val_acc, val_f1))
        if val_f1 > best_f1:
            best_f1, patience = val_f1, 0
            best_state = {k: v.cpu().clone()
                          for k, v in model.state_dict().items()}
        else:
            patience += 1
            if patience >= 5:
                print("early stopping at epoch", epoch + 1)
                break

    if best_state is not None:
        model.load_state_dict(best_state)
    torch.save(model.state_dict(), args.out + "_model.pth")

    test_acc, test_report, _, _ = evaluate(model, test_loader, device)
    print("TEST accuracy: {:.4f}".format(test_acc))
    print(test_report)
    with open(args.out + "_results.txt", "w") as f:
        f.write("dataset: {}\n".format(args.dataset))
        f.write("per-class packet counts: {}\n".format(
            json.dumps(counts)))
        f.write("split train/val/test: {} {} {}\n".format(
            len(train_idx), len(val_idx), len(test_idx)))
        f.write("test accuracy: {:.4f}\n".format(test_acc))
        f.write(test_report)
    print("saved:", args.out + "_results.txt")


if __name__ == "__main__":
    main()
