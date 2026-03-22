"""
AI Music Mood Matcher — EfficientNet-B0 Training on FER2013
===========================================================
Run this in Google Colab:
  Runtime → Change runtime type → GPU (T4 or better)

Steps:
  1. Install deps
  2. Download FER2013 from Kaggle
  3. Build dataset / dataloaders
  4. Fine-tune EfficientNet-B0
  5. Evaluate & export weights
"""

# ── 1. Install ──────────────────────────────────────────────────────────────
# !pip install -q kaggle timm

# ── 2. Kaggle credentials ───────────────────────────────────────────────────
# Upload your kaggle.json:
# from google.colab import files
# files.upload()
# !mkdir -p ~/.kaggle && cp kaggle.json ~/.kaggle/ && chmod 600 ~/.kaggle/kaggle.json
# !kaggle datasets download -d msambare/fer2013
# !unzip -q fer2013.zip -d fer2013_data

# ── 3. Imports ───────────────────────────────────────────────────────────────
import os, time, copy
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import transforms, datasets
from torchvision.models import efficientnet_b0, EfficientNet_B0_Weights

DEVICE   = torch.device("cuda" if torch.cuda.is_available() else "cpu")
EMOTIONS = ["angry", "disgust", "fear", "happy", "neutral", "sad", "surprise"]
DATA_DIR = Path("fer2013_data")   # adjust to your unzip path
SAVE_PATH = "efficientnet_fer2013.pth"

print(f"Device: {DEVICE}")

# ── 4. Dataset ───────────────────────────────────────────────────────────────
IMG_SIZE = 224
MEAN     = [0.485, 0.456, 0.406]
STD      = [0.229, 0.224, 0.225]

train_tf = transforms.Compose([
    transforms.Grayscale(num_output_channels=3),
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(15),
    transforms.ColorJitter(brightness=0.3, contrast=0.3),
    transforms.ToTensor(),
    transforms.Normalize(MEAN, STD),
])

val_tf = transforms.Compose([
    transforms.Grayscale(num_output_channels=3),
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(MEAN, STD),
])

train_ds = datasets.ImageFolder(DATA_DIR / "train", transform=train_tf)
val_ds   = datasets.ImageFolder(DATA_DIR / "test",  transform=val_tf)

train_loader = DataLoader(train_ds, batch_size=64, shuffle=True,  num_workers=2, pin_memory=True)
val_loader   = DataLoader(val_ds,   batch_size=64, shuffle=False, num_workers=2, pin_memory=True)

print(f"Train: {len(train_ds)} | Val: {len(val_ds)}")
print(f"Classes: {train_ds.class_to_idx}")

# ── 5. Model ─────────────────────────────────────────────────────────────────
def build_model(num_classes=7):
    model = efficientnet_b0(weights=EfficientNet_B0_Weights.IMAGENET1K_V1)

    # Freeze backbone, train only classifier first
    for param in model.parameters():
        param.requires_grad = False

    # Replace classifier head
    in_features = model.classifier[1].in_features
    model.classifier[1] = nn.Sequential(
        nn.Dropout(0.4),
        nn.Linear(in_features, num_classes),
    )
    return model

model = build_model().to(DEVICE)

# ── 6. Training helpers ───────────────────────────────────────────────────────
def train_epoch(model, loader, criterion, optimizer):
    model.train()
    total_loss, correct, total = 0., 0, 0
    for imgs, labels in loader:
        imgs, labels = imgs.to(DEVICE), labels.to(DEVICE)
        optimizer.zero_grad()
        out  = model(imgs)
        loss = criterion(out, labels)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * imgs.size(0)
        correct    += (out.argmax(1) == labels).sum().item()
        total      += imgs.size(0)
    return total_loss / total, correct / total

@torch.no_grad()
def eval_epoch(model, loader, criterion):
    model.eval()
    total_loss, correct, total = 0., 0, 0
    for imgs, labels in loader:
        imgs, labels = imgs.to(DEVICE), labels.to(DEVICE)
        out  = model(imgs)
        loss = criterion(out, labels)
        total_loss += loss.item() * imgs.size(0)
        correct    += (out.argmax(1) == labels).sum().item()
        total      += imgs.size(0)
    return total_loss / total, correct / total

# ── 7. Phase 1: train only classifier head (5 epochs) ────────────────────────
criterion = nn.CrossEntropyLoss(label_smoothing=0.1)
optimizer = optim.Adam(model.classifier.parameters(), lr=1e-3)
scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=5)

PHASE1_EPOCHS = 5
history = {"train_acc": [], "val_acc": [], "train_loss": [], "val_loss": []}
best_acc, best_weights = 0., None

print("=== Phase 1: Classifier warmup ===")
for epoch in range(1, PHASE1_EPOCHS + 1):
    t = time.time()
    tr_loss, tr_acc = train_epoch(model, train_loader, criterion, optimizer)
    vl_loss, vl_acc = eval_epoch(model, val_loader, criterion)
    scheduler.step()

    history["train_acc"].append(tr_acc)
    history["val_acc"].append(vl_acc)
    history["train_loss"].append(tr_loss)
    history["val_loss"].append(vl_loss)

    if vl_acc > best_acc:
        best_acc, best_weights = vl_acc, copy.deepcopy(model.state_dict())

    print(f"[{epoch:02}/{PHASE1_EPOCHS}]  loss={tr_loss:.4f}  acc={tr_acc:.3f}  "
          f"val_loss={vl_loss:.4f}  val_acc={vl_acc:.3f}  ({time.time()-t:.1f}s)")

# ── 8. Phase 2: fine-tune full network (10 epochs) ───────────────────────────
for param in model.parameters():
    param.requires_grad = True

optimizer = optim.AdamW(model.parameters(), lr=5e-5, weight_decay=1e-4)
scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=10)

PHASE2_EPOCHS = 10
print("\n=== Phase 2: Full fine-tuning ===")
for epoch in range(1, PHASE2_EPOCHS + 1):
    t = time.time()
    tr_loss, tr_acc = train_epoch(model, train_loader, criterion, optimizer)
    vl_loss, vl_acc = eval_epoch(model, val_loader, criterion)
    scheduler.step()

    history["train_acc"].append(tr_acc)
    history["val_acc"].append(vl_acc)
    history["train_loss"].append(tr_loss)
    history["val_loss"].append(vl_loss)

    if vl_acc > best_acc:
        best_acc, best_weights = vl_acc, copy.deepcopy(model.state_dict())

    print(f"[{epoch:02}/{PHASE2_EPOCHS}]  loss={tr_loss:.4f}  acc={tr_acc:.3f}  "
          f"val_loss={vl_loss:.4f}  val_acc={vl_acc:.3f}  ({time.time()-t:.1f}s)")

print(f"\nBest val accuracy: {best_acc:.4f}")

# ── 9. Save weights ───────────────────────────────────────────────────────────
model.load_state_dict(best_weights)
torch.save(best_weights, SAVE_PATH)
print(f"Saved → {SAVE_PATH}")

# Download in Colab:
# from google.colab import files
# files.download(SAVE_PATH)

# ── 10. Plot ──────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
epochs = range(1, len(history["train_acc"]) + 1)

axes[0].plot(epochs, history["train_acc"], label="Train")
axes[0].plot(epochs, history["val_acc"],   label="Val")
axes[0].set_title("Accuracy"); axes[0].legend(); axes[0].axvline(PHASE1_EPOCHS + 0.5, ls="--", color="gray", alpha=0.5)

axes[1].plot(epochs, history["train_loss"], label="Train")
axes[1].plot(epochs, history["val_loss"],   label="Val")
axes[1].set_title("Loss"); axes[1].legend(); axes[1].axvline(PHASE1_EPOCHS + 0.5, ls="--", color="gray", alpha=0.5)

plt.tight_layout()
plt.savefig("training_curves.png", dpi=150)
plt.show()

# ── 11. Per-class accuracy ────────────────────────────────────────────────────
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns

model.eval()
all_preds, all_labels = [], []
with torch.no_grad():
    for imgs, labels in val_loader:
        out = model(imgs.to(DEVICE))
        all_preds.extend(out.argmax(1).cpu().numpy())
        all_labels.extend(labels.numpy())

print("\nClassification Report:")
print(classification_report(all_labels, all_preds, target_names=EMOTIONS))

cm = confusion_matrix(all_labels, all_preds)
plt.figure(figsize=(9, 7))
sns.heatmap(cm, annot=True, fmt="d", xticklabels=EMOTIONS, yticklabels=EMOTIONS, cmap="Blues")
plt.title("Confusion Matrix — EfficientNet-B0 on FER2013")
plt.tight_layout()
plt.savefig("confusion_matrix.png", dpi=150)
plt.show()
